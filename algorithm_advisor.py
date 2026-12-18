"""Data-driven sorting algorithm advisor trained on synthetic teaching traces.

The model predicts which algorithm is likely to minimize the simulator's
comparison + write count for an input profile. It is a learning/demo model,
not a claim about wall-clock performance on every computer.
"""
from functools import lru_cache
import random

import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from sorting_algorithms import SORTS, make_steps

STABLE_ALGORITHMS = {"Bubble Sort", "Insertion Sort", "Merge Sort", "Tim Sort"}
IN_PLACE_ALGORITHMS = {"Bubble Sort", "Selection Sort", "Insertion Sort", "Quick Sort", "Heap Sort"}


def input_features(values):
    values = list(values)
    n = len(values)
    if n < 2:
        return {
            "length": n,
            "ordered_pairs": 1.0,
            "reverse_pairs": 0.0,
            "unique_ratio": 1.0 if n else 0.0,
            "adjacent_runs": 0.0,
            "range_ratio": 0.0,
        }
    ordered = sum(values[i] <= values[i + 1] for i in range(n - 1)) / (n - 1)
    reverse = sum(values[i] >= values[i + 1] for i in range(n - 1)) / (n - 1)
    runs = 1 + sum(values[i] > values[i + 1] for i in range(n - 1))
    value_range = max(values) - min(values)
    range_ratio = min(value_range, 1000) / 1000
    return {
        "length": n,
        "ordered_pairs": ordered,
        "reverse_pairs": reverse,
        "unique_ratio": len(set(values)) / n,
        "adjacent_runs": runs / n,
        "range_ratio": range_ratio,
    }


def _synthetic_inputs():
    """Generate deterministic training cases with varied ordering patterns."""
    for n in (5, 8, 12, 16, 20, 25):
        for seed in range(4):
            rng = random.Random(n * 100 + seed)
            base = [rng.randint(0, 99) for _ in range(n)]
            cases = [
                base,
                sorted(base),
                sorted(base, reverse=True),
                sorted(base[:]),
                [rng.randint(0, 8) for _ in range(n)],
            ]
            nearly = sorted(base)
            if n >= 3:
                nearly[0], nearly[-1] = nearly[-1], nearly[0]
            cases[3] = nearly
            for case in cases:
                yield case


@lru_cache(maxsize=1)
def train_advisor():
    """Fit a small random forest using measured teaching-trace operation counts."""
    feature_rows, labels = [], []
    feature_names = list(input_features([2, 1, 3]).keys())
    for values in _synthetic_inputs():
        costs = {}
        for name in SORTS:
            final = make_steps(values, name)[-1]
            costs[name] = final["comparisons"] + final["writes"]
        best_cost = min(costs.values())
        # Keep a single deterministic target for each case.
        winner = next(name for name in SORTS if costs[name] == best_cost)
        feature_rows.append(input_features(values))
        labels.append(winner)
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=8,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
    )
    model.fit(pd.DataFrame(feature_rows, columns=feature_names), labels)
    return model, feature_names


def recommend(values, require_stability=False, limit_memory=False):
    model, feature_names = train_advisor()
    features = input_features(values)
    row = pd.DataFrame([features], columns=feature_names)
    probabilities = model.predict_proba(row)[0]
    ranked = sorted(zip(model.classes_, probabilities), key=lambda item: item[1], reverse=True)
    allowed = set(SORTS)
    if require_stability:
        allowed &= STABLE_ALGORITHMS
    if limit_memory:
        allowed &= IN_PLACE_ALGORITHMS
    ranked_allowed = [(name, float(prob)) for name, prob in ranked if name in allowed]
    if not ranked_allowed:
        ranked_allowed = [(name, float(prob)) for name, prob in ranked]
    recommended, confidence = ranked_allowed[0]
    measured = []
    for name in SORTS:
        final = make_steps(values, name)[-1]
        measured.append({
            "Algorithm": name,
            "Comparisons": final["comparisons"],
            "Writes / moves": final["writes"],
            "Total teaching operations": final["comparisons"] + final["writes"],
            "Sorted correctly": final["array"] == sorted(values),
        })
    measured_df = pd.DataFrame(measured).sort_values(
        ["Total teaching operations", "Comparisons", "Algorithm"]
    ).reset_index(drop=True)
    return {
        "recommendation": recommended,
        "confidence": confidence,
        "features": features,
        "ranked": ranked_allowed,
        "measurements": measured_df,
        "training_cases": len(_synthetic_inputs()),
    }
