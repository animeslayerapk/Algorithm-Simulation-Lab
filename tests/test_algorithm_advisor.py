from algorithm_advisor import IN_PLACE_ALGORITHMS, STABLE_ALGORITHMS, input_features, recommend


def test_input_features_describe_sorted_and_reverse_arrays():
    sorted_features = input_features([1, 2, 3, 4])
    reverse_features = input_features([4, 3, 2, 1])
    assert sorted_features["ordered_pairs"] == 1.0
    assert reverse_features["reverse_pairs"] == 1.0
    assert sorted_features["length"] == 4


def test_advisor_respects_stability_and_memory_constraints():
    values = [5, 1, 4, 2, 3]
    stable = recommend(values, require_stability=True)
    low_memory = recommend(values, limit_memory=True)
    assert stable["recommendation"] in STABLE_ALGORITHMS
    assert low_memory["recommendation"] in IN_PLACE_ALGORITHMS
    assert stable["measurements"]["Sorted correctly"].all()
    assert low_memory["measurements"]["Sorted correctly"].all()



def test_advisor_respects_combined_stability_and_memory_constraints():
    values = [5, 1, 4, 2, 3, 2]
    result = recommend(values, require_stability=True, limit_memory=True)
    eligible = STABLE_ALGORITHMS & IN_PLACE_ALGORITHMS

    assert result["recommendation"] in eligible
    assert set(result["allowed_algorithms"]) == eligible
    assert result["measurements"]["Sorted correctly"].all()


def test_advisor_scores_and_measured_operation_counts_are_valid():
    result = recommend([3, -1, 3, 2])

    assert 0.0 <= result["model_score"] <= 1.0
    assert (result["measurements"]["Comparisons"] >= 0).all()
    assert (result["measurements"]["Writes / moves"] >= 0).all()
    assert result["measurements"]["Sorted correctly"].all()
