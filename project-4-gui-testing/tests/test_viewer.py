import os

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QMessageBox

from viewer import MoleculeViewer

SAMPLE_FILE = os.path.join(
    os.path.dirname(__file__), "..", "sample_data", "molecules.csv"
)
BAD_COLUMNS_FILE = os.path.join(
    os.path.dirname(__file__), "..", "sample_data", "bad_columns.csv"
)
EMPTY_FILE = os.path.join(
    os.path.dirname(__file__), "..", "sample_data", "empty.csv"
)
BAD_WEIGHT_FILE = os.path.join(
    os.path.dirname(__file__), "..", "sample_data", "bad_weight.csv"
)


@pytest.fixture
def window(qtbot):
    viewer = MoleculeViewer()
    qtbot.addWidget(viewer)
    viewer.show()
    return viewer


def test_window_opens_with_empty_table(window):
    assert window.windowTitle() == "Molecule Property Viewer"
    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"


def test_load_valid_file_shows_rows(window, qtbot, monkeypatch):
    monkeypatch.setattr(
        QFileDialog, "getOpenFileName", lambda *args, **kwargs: (SAMPLE_FILE, "")
    )

    qtbot.mouseClick(window.load_button, Qt.LeftButton)

    assert window.table.rowCount() == 3
    assert window.table.item(0, 0).text() == "Water"
    assert window.status_label.text() == "Loaded 3 molecules"


def test_load_bad_file_shows_error_dialog(window, qtbot, monkeypatch):
    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        lambda *args, **kwargs: (BAD_COLUMNS_FILE, ""),
    )
    error_messages = []
    monkeypatch.setattr(
        QMessageBox,
        "critical",
        lambda parent, title, text: error_messages.append(text),
    )

    qtbot.mouseClick(window.load_button, Qt.LeftButton)

    assert error_messages == [
        "File must have the columns: name, formula, molecular_weight"
    ]
    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"
    

def test_cancel_file_picker_changes_nothing(window, qtbot, monkeypatch):
    monkeypatch.setattr(
        QFileDialog, "getOpenFileName", lambda *args, **kwargs: ("", "")
    )

    qtbot.mouseClick(window.load_button, Qt.LeftButton)

    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"


def test_clear_button_empties_table(window, qtbot, monkeypatch):
    monkeypatch.setattr(
        QFileDialog, "getOpenFileName", lambda *args, **kwargs: (SAMPLE_FILE, "")
    )
    qtbot.mouseClick(window.load_button, Qt.LeftButton)
    assert window.table.rowCount() == 3

    qtbot.mouseClick(window.clear_button, Qt.LeftButton)

    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"
    

def test_load_empty_file_shows_error_dialog(window, qtbot, monkeypatch):
    monkeypatch.setattr(
        QFileDialog, "getOpenFileName", lambda *args, **kwargs: (EMPTY_FILE, "")
    )
    error_messages = []
    monkeypatch.setattr(
        QMessageBox,
        "critical",
        lambda parent, title, text: error_messages.append(text),
    )

    qtbot.mouseClick(window.load_button, Qt.LeftButton)

    assert error_messages == ["File has no molecules in it"]
    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"
    

def test_load_non_numeric_weight_shows_error_dialog(window, qtbot, monkeypatch):
    monkeypatch.setattr(
        QFileDialog, "getOpenFileName", lambda *args, **kwargs: (BAD_WEIGHT_FILE, "")
    )
    error_messages = []
    monkeypatch.setattr(
        QMessageBox,
        "critical",
        lambda parent, title, text: error_messages.append(text),
    )

    qtbot.mouseClick(window.load_button, Qt.LeftButton)

    assert error_messages == ["molecular_weight must be a number"]
    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"
    

def test_load_non_text_file_shows_error_dialog(
    window, qtbot, monkeypatch, tmp_path
):
    binary_file = tmp_path / "not_text.csv"
    binary_file.write_bytes(b"\xff\xfe\x00\x81\x80\x90")
    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        lambda *args, **kwargs: (str(binary_file), ""),
    )
    error_messages = []
    monkeypatch.setattr(
        QMessageBox,
        "critical",
        lambda parent, title, text: error_messages.append(text),
    )

    qtbot.mouseClick(window.load_button, Qt.LeftButton)

    assert error_messages == ["File is not a text CSV file"]
    assert window.table.rowCount() == 0
    assert window.status_label.text() == "No file loaded"