from pathlib import Path
from streamlit.testing.v1 import AppTest

def _run_app():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    return AppTest.from_file(str(app_path), default_timeout=30).run()

def test_streamlit_app_starts_without_exceptions():
    app = _run_app()
    assert not app.exception

def test_all_seven_algorithms_are_available():
    app = _run_app()
    assert not app.exception
    assert set(app.selectbox[0].options) == {
        "Bubble Sort", "Selection Sort", "Insertion Sort",
        "Merge Sort", "Quick Sort", "Heap Sort", "Tim Sort",
    }

def test_complexity_notes_follow_selected_algorithm():
    app = _run_app()
    app.selectbox[0].select("Selection Sort").run()
    assert not app.exception
    assert any("Best case:** O(n²)" in item.value for item in app.markdown)
    assert any("Find the smallest remaining value" in item.value for item in app.markdown)

    app.selectbox[0].select("Quick Sort").run()
    assert not app.exception
    assert any("Best case:** O(n log n)" in item.value for item in app.markdown)
    assert any("Partition values around a pivot" in item.value for item in app.markdown)
