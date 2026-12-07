# Algorithm Simulation Lab

A step-by-step interactive sorting simulator inspired by the instructor-listed Algo Lab reference. It demonstrates the core mechanics of an algorithm simulation site: choose an algorithm, provide inputs, move through recorded states, inspect comparisons and moves, read complexity notes, compare algorithms, and export the trace.

## Run locally
1. Install Python 3.10+.
2. Create and activate a virtual environment: `python -m venv .venv`
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`

## Features
- Bubble Sort, Selection Sort, and Insertion Sort
- Random or custom integer input
- Interactive step slider and array-state visualization
- Comparison and write/move counters
- Best, average, worst time complexity and auxiliary space
- Same-input algorithm comparison and downloadable trace CSV

## Notes
This is an original educational implementation inspired by the interaction style of the reference website, not a copy of its source code. Operation counts are implementation-specific teaching traces.

Student: Saad | Roll number: MSDS26018

## Verification
The sorting engine is separated into `sorting_algorithms.py` so it can be tested independently from the Streamlit interface. Run `pytest -q` for automated tests covering all three algorithms, sorted/reverse/duplicate/negative/singleton/empty inputs, trace counters, and invalid algorithm names. GitHub Actions also runs syntax compilation and the test suite on pushes and pull requests.
