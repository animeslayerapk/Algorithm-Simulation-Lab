"""Data-driven sorting advisor trained on synthetic teaching traces.

The model predicts the algorithm associated with the lowest comparison + write
count for an input profile. This is an educational prototype, not a claim about
wall-clock speed on every computer.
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
        return {"length": n, "ordered_pairs": 1.0, "reverse_pairs": 0.0,
                "unique_ratio": 1.0 if n else 0.0, "adjacent_runs": 0.0,
                "range_ratio": 0.0}
    ordered = sum(values[i] <= values[i + 1] for i in range(n - 1)) / (n - 1)
    reverse = sum(values[i] >= values[i + 1] for i in range(n - 1)) / (n - 1)
    runs = 1 + sum(values[i] > values[i + 1] for i in range(n - 1))
    return {
        "length": n,
        "ordered_pairs": ordered,
        "reverse_pairs": reverse,
        "unique_ratio": len(set(values)) / n,
        "adjacent_runs": runs / n,
        "range_ratio": min(max(values) - min(values), 1000) / 1000,
    }


def _synthetic_inputs():
    """Generate deterministic training cases with varied ordering patterns."""
    for n in (5, 8, 12, 16, 20, 25):
        for seed in range(4):
            rng = random.Random(n * 100 + seed)
            base = [rng.randint(0, 99) for _ in range(n)]
            nearly = sorted(base)
            nearly[0], nearly[-1] = nearly[-1], nearly[0]
            for case in (base, sorted(base), sorted(base, reverse=True), nearly,
                         [rng.randint(0, 8) for _ in range(n)]):
                yield case


@lru_cache(maxsize=1)
def train_advisor():
    """Fit a small random forest against measured simulator operation counts."""
    feature_names = list(input_features([2, 1, 3]).keys())
    feature_rows, labels = [], []
    for values in _synthetic_inputs():
        costs = {}
        for name in SORTS:
            final = make_steps(values, name)[-1]
            costs[name] = final["comparisons"] + final["writes"]
        winner = min(SORTS, key=lambda name: (costs[name], list(SORTS).index(name)))
        feature_rows.append(input_features(values))
        labels.append(winner)
    model = RandomForestClassifier(
        n_estimators=100, max_depth=8, min_samples_leaf=2,
        class_weight="balanced", random_state=42,
    )
    model.fit(pd.DataFrame(feature_rows, columns=feature_names), labels)
    return model, feature_names


def recommend(values, require_stability=False, limit_memory=False):
    model, feature_names = train_advisor()
    features = input_features(values)
    row = pd.DataFrame([features], columns=feature_names)
    probabilities = model.predict_proba(row)[0]
    score_by_name = {name: float(score) for name, score in zip(model.classes_, probabilities)}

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

    allowed = set(SORTS)
    if require_stability:
        allowed &= STABLE_ALGORITHMS
    if limit_memory:
        allowed &= IN_PLACE_ALGORITHMS
    if not allowed:
        allowed = set(SORTS)
    # Apply constraints even if a class did not occur among the model's learned labels.
    ranked_allowed = sorted(
        ((name, score_by_name.get(name, 0.0)) for name in allowed),
        key=lambda item: (-item[1], item[0]),
    )
    if ranked_allowed[0][1] == 0.0:
        eligible_measurements = measured_df[measured_df["Algorithm"].isin(allowed)]
        measured_winner = eligible_measurements.iloc[0]["Algorithm"]
        recommended = measured_winner
        score = 0.0
    else:
        recommended, score = ranked_allowed[0]
    return {
        "recommendation": recommended,
        "model_score": score,
        "features": features,
        "ranked": ranked_allowed,
        "measurements": measured_df,
        "training_cases": sum(1 for _ in _synthetic_inputs()),
        "allowed_algorithms": sorted(allowed),
    }
