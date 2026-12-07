import pytest
from sorting_algorithms import SORTS, make_steps

@pytest.mark.parametrize("algorithm", list(SORTS))
@pytest.mark.parametrize("values", [
    [5, 1, 4, 2, 8],
    [1, 2, 3, 4],
    [4, 3, 2, 1],
    [7, 7, 2, 2],
    [-3, 0, 5, -1],
    [9],
    [],
])
def test_every_trace_finishes_sorted(algorithm, values):
    steps = make_steps(values, algorithm)
    assert steps[0]["array"] == values
    assert steps[-1]["array"] == sorted(values)
    assert steps[-1]["message"].startswith("Finished")
    assert all(step["comparisons"] >= 0 and step["writes"] >= 0 for step in steps)

def test_trace_counters_never_decrease():
    for algorithm in SORTS:
        steps = make_steps([5, 4, 3, 2, 1], algorithm)
        assert [s["comparisons"] for s in steps] == sorted(s["comparisons"] for s in steps)
        assert [s["writes"] for s in steps] == sorted(s["writes"] for s in steps)

def test_unknown_algorithm_is_rejected():
    with pytest.raises(ValueError):
        make_steps([3, 1], "Merge Sort")
