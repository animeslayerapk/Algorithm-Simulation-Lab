SORTS = {
    "Bubble Sort": {"best":"O(n)","average":"O(n²)","worst":"O(n²)","space":"O(1)","idea":"Repeatedly compare neighboring values and swap them when they are out of order."},
    "Selection Sort": {"best":"O(n²)","average":"O(n²)","worst":"O(n²)","space":"O(1)","idea":"Find the smallest remaining value and move it to the next sorted position."},
    "Insertion Sort": {"best":"O(n)","average":"O(n²)","worst":"O(n²)","space":"O(1)","idea":"Grow a sorted prefix by inserting each next value into its correct position."},
}

def make_steps(values, algorithm):
    """Return a deterministic trace of array states and operation counts."""
    if algorithm not in SORTS:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    a = list(values)
    steps = [{"array": a.copy(), "active": [], "message": "Initial array", "comparisons": 0, "writes": 0}]
    comps = writes = 0
    n = len(a)
    if algorithm == "Bubble Sort":
        for end in range(n - 1, 0, -1):
            swapped = False
            for j in range(end):
                comps += 1
                did_swap = a[j] > a[j + 1]
                if did_swap:
                    a[j], a[j + 1] = a[j + 1], a[j]
                    writes += 2
                    swapped = True
                steps.append({"array": a.copy(), "active": [j, j + 1], "message": f"Compare positions {j} and {j+1}" + ("; swap" if did_swap else "; keep order"), "comparisons": comps, "writes": writes})
            if not swapped:
                break
    elif algorithm == "Selection Sort":
        for i in range(n - 1):
            m = i
            for j in range(i + 1, n):
                comps += 1
                if a[j] < a[m]:
                    m = j
                steps.append({"array": a.copy(), "active": [m, j], "message": f"Scan position {j}; current minimum is at {m}", "comparisons": comps, "writes": writes})
            if m != i:
                a[i], a[m] = a[m], a[i]
                writes += 2
            steps.append({"array": a.copy(), "active": [i, m], "message": f"Place minimum at sorted position {i}", "comparisons": comps, "writes": writes})
    else:
        for i in range(1, n):
            key = a[i]
            j = i - 1
            while j >= 0 and a[j] > key:
                comps += 1
                a[j + 1] = a[j]
                writes += 1
                steps.append({"array": a.copy(), "active": [j, j + 1], "message": f"Shift {a[j]} one position right", "comparisons": comps, "writes": writes})
                j -= 1
            if j >= 0:
                comps += 1
            a[j + 1] = key
            writes += 1
            steps.append({"array": a.copy(), "active": [j + 1, i], "message": f"Insert {key} at position {j+1}", "comparisons": comps, "writes": writes})
    steps.append({"array": a.copy(), "active": list(range(n)), "message": "Finished: array is sorted", "comparisons": comps, "writes": writes})
    return steps
