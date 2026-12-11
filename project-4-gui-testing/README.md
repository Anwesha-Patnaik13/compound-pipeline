# Project 4: Desktop GUI Test Automation

A small Qt desktop app (Molecule Property Viewer) tested with Pytest-Qt.

## Metric

**8 GUI scenarios automated, all passing in CI.**

## The app

The Molecule Property Viewer is built with PySide6. It has a Load File button, a table, a Clear button, and a status label. It loads a CSV with the columns `name`, `formula`, `molecular_weight` and shows an error dialog if the file is not valid.

## Scenarios automated

1. Window opens with an empty table
2. Load a valid file and the rows appear
3. Load a file with the wrong columns and an error dialog appears
4. Load an empty file and an error dialog appears
5. Load a file with a non-numeric weight and an error dialog appears
6. Load a file that is not text and an error dialog appears
7. Cancel the file picker and nothing changes
8. Clear button empties the table

## How to run

From inside the `project-4-gui-testing` folder:

    pip install -r requirements.txt
    python -m pytest

In CI the tests run with `QT_QPA_PLATFORM=offscreen`, because GitHub Actions has no screen.

## Squish equivalent

[Squish](https://www.qt.io/product/quality-assurance/squish) is the commercial GUI test tool for Qt. This table shows how the approach used here maps to Squish.

| Our approach (Pytest-Qt) | Squish equivalent |
|---|---|
| `qtbot.mouseClick(button, Qt.LeftButton)` | `clickButton(...)` |
| Widgets found by `objectName` (`load_button`, `table`) | Object Map names |
| `assert` | `test.verify(...)` / `test.compare(...)` |
| `qtbot` waits and checks the widgets | `waitForObject(...)` |
| Fake file picker and error dialog (`monkeypatch`) | Squish also handles dialogs through scripting |
| Tests written in Python | Tests scripted in Python |
| `window` fixture starts a fresh app for each test | Squish starts the application under test (AUT) for each test case |