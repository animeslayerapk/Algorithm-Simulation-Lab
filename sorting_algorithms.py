"""Sorting algorithms with deterministic, inspectable teaching traces.

Every trace entry contains a snapshot, highlighted positions, a message, and
monotonic comparison/write counters so the Streamlit slider can replay it.
"""
SORTS = {
    "Bubble Sort": {
        "best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)",
        "idea": "Repeatedly compare neighboring values and swap them when they are out of order.",
    },
    "Selection Sort": {
        "best": "O(n²)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)",
        "idea": "Find the smallest remaining value and move it to the next sorted position.",
    },
    "Insertion Sort": {
        "best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)",
        "idea": "Grow a sorted prefix by inserting each next value into its correct position.",
    },
    "Merge Sort": {
        "best": "O(n log n)", "average": "O(n log n)", "worst": "O(n log n)", "space": "O(n)",
        "idea": "Divide the array into halves, sort each half, then merge the sorted halves.",
    },
    "Quick Sort": {
        "best": "O(n log n)", "average": "O(n log n)", "worst": "O(n²)", "space": "O(log n) average",
        "idea": "Partition values around a pivot, then recursively sort the values on each side.",
    },
    "Heap Sort": {
        "best": "O(n log n)", "average": "O(n log n)", "worst": "O(n log n)", "space": "O(1)",
        "idea": "Build a max heap, then repeatedly move the largest value to the end.",
    },
    "Tim Sort (educational)": {
        "best": "O(n)", "average": "O(n log n)", "worst": "O(n log n)", "space": "O(n)",
        "idea": "Sort short runs with insertion sort, then merge the runs (a simplified TimSort teaching model).",
    },
}


def make_steps(values, algorithm):
    """Return a deterministic trace of array states and operation counts."""
    if algorithm not in SORTS:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    a = list(values)
    steps = []
    comparisons = writes = 0

    def record(active=(), message=""):
        steps.append({
            "array": a.copy(),
            "active": [i for i in active if 0 <= i < len(a)],
            "message": message,
            "comparisons": comparisons,
            "writes": writes,
        })

    record(message="Initial array")
    n = len(a)

    if algorithm == "Bubble Sort":
        for end in range(n - 1, 0, -1):
            swapped = False
            for j in range(end):
                comparisons += 1
                did_swap = a[j] > a[j + 1]
                if did_swap:
                    a[j], a[j + 1] = a[j + 1], a[j]
                    writes += 2
                    swapped = True
                record([j, j + 1], f"Compare positions {j} and {j+1}" + ("; swap" if did_swap else "; keep order"))
            if not swapped:
                break

    elif algorithm == "Selection Sort":
        for i in range(n - 1):
            minimum = i
            for j in range(i + 1, n):
                comparisons += 1
                if a[j] < a[minimum]:
                    minimum = j
                record([minimum, j], f"Scan position {j}; current minimum is at {minimum}")
            if minimum != i:
                a[i], a[minimum] = a[minimum], a[i]
                writes += 2
            record([i, minimum], f"Place minimum at sorted position {i}")

    elif algorithm == "Insertion Sort":
        for i in range(1, n):
            key = a[i]
            j = i - 1
            while j >= 0:
                comparisons += 1
                if a[j] <= key:
                    break
                a[j + 1] = a[j]
                writes += 1
                record([j, j + 1], f"Shift {a[j]} one position right")
                j -= 1
            a[j + 1] = key
            writes += 1
            record([j + 1, i], f"Insert {key} at position {j + 1}")

    elif algorithm == "Merge Sort":
        def merge_sort(left, right):
            nonlocal comparisons, writes
            if right - left <= 1:
                return
            middle = (left + right) // 2
            merge_sort(left, middle)
            merge_sort(middle, right)
            left_part, right_part = a[left:middle], a[middle:right]
            i = j = 0
            merged = []
            while i < len(left_part) and j < len(right_part):
                comparisons += 1
                if left_part[i] <= right_part[j]:
                    merged.append(left_part[i]); i += 1
                else:
                    merged.append(right_part[j]); j += 1
            merged.extend(left_part[i:])
            merged.extend(right_part[j:])
            for offset, value in enumerate(merged, start=left):
                a[offset] = value
                writes += 1
            record(range(left, right), f"Merged positions {left}–{right - 1}")
        merge_sort(0, n)

    elif algorithm == "Quick Sort":
        def quick_sort(low, high):
            nonlocal comparisons, writes
            if low >= high:
                return
            pivot = a[high]
            boundary = low
            for current in range(low, high):
                comparisons += 1
                if a[current] <= pivot:
                    if boundary != current:
                        a[boundary], a[current] = a[current], a[boundary]
                        writes += 2
                    record([boundary, current, high], f"Compare with pivot {pivot}")
                    boundary += 1
                else:
                    record([current, high], f"Value compared with pivot {pivot}")
            if boundary != high:
                a[boundary], a[high] = a[high], a[boundary]
                writes += 2
            record([boundary], f"Place pivot {pivot} at position {boundary}")
            quick_sort(low, boundary - 1)
            quick_sort(boundary + 1, high)
        quick_sort(0, n - 1)

    elif algorithm == "Heap Sort":
        def sift_down(size, root):
            nonlocal comparisons, writes
            while True:
                largest = root
                left = 2 * root + 1
                right = left + 1
                if left < size:
                    comparisons += 1
                    if a[left] > a[largest]:
                        largest = left
                if right < size:
                    comparisons += 1
                    if a[right] > a[largest]:
                        largest = right
                if largest == root:
                    return
                a[root], a[largest] = a[largest], a[root]
                writes += 2
                record([root, largest], "Restore max-heap property")
                root = largest
        for root in range(n // 2 - 1, -1, -1):
            sift_down(n, root)
        for end in range(n - 1, 0, -1):
            a[0], a[end] = a[end], a[0]
            writes += 2
            record([0, end], f"Move maximum to final position {end}")
            sift_down(end, 0)

    else:  # Simplified TimSort: insertion-sorted runs followed by stable merges.
        run_size = 4
        for start in range(0, n, run_size):
            end = min(start + run_size, n)
            for i in range(start + 1, end):
                key = a[i]
                j = i - 1
                while j >= start:
                    comparisons += 1
                    if a[j] <= key:
                        break
                    a[j + 1] = a[j]
                    writes += 1
                    record([j, j + 1], f"Insert within run starting at {start}")
                    j -= 1
                a[j + 1] = key
                writes += 1
                record(range(start, end), f"Sorted short run {start}–{end - 1}")
        size = run_size
        while size < n:
            for left in range(0, n, 2 * size):
                middle = min(left + size, n)
                right = min(left + 2 * size, n)
                if middle >= right:
                    continue
                left_part, right_part = a[left:middle], a[middle:right]
                i = j = 0
                merged = []
                while i < len(left_part) and j < len(right_part):
                    comparisons += 1
                    if left_part[i] <= right_part[j]:
                        merged.append(left_part[i]); i += 1
                    else:
                        merged.append(right_part[j]); j += 1
                merged.extend(left_part[i:])
                merged.extend(right_part[j:])
                for offset, value in enumerate(merged, start=left):
                    a[offset] = value
                    writes += 1
                record(range(left, right), f"Merged runs into positions {left}–{right - 1}")
            size *= 2

    record(range(n), "Finished: array is sorted")
    return steps
