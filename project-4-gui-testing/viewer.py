import sys

from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from molecule_loader import REQUIRED_COLUMNS, load_molecules


class MoleculeViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Molecule Property Viewer")

        self.load_button = QPushButton("Load File")
        self.load_button.setObjectName("load_button")
        self.load_button.clicked.connect(self.on_load_clicked)

        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("clear_button")
        self.clear_button.clicked.connect(self.on_clear_clicked)

        self.table = QTableWidget()
        self.table.setObjectName("table")
        self.table.setColumnCount(len(REQUIRED_COLUMNS))
        self.table.setHorizontalHeaderLabels(REQUIRED_COLUMNS)

        self.status_label = QLabel("No file loaded")
        self.status_label.setObjectName("status_label")

        layout = QVBoxLayout()
        layout.addWidget(self.load_button)
        layout.addWidget(self.table)
        layout.addWidget(self.clear_button)
        layout.addWidget(self.status_label)

        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    def on_load_clicked(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open molecules file", "", "CSV files (*.csv)"
        )
        if path == "":
            return

        try:
            rows = load_molecules(path)
        except ValueError as error:
            QMessageBox.critical(self, "Error", str(error))
            return

        self.table.setRowCount(len(rows))
        for row_number, row in enumerate(rows):
            for column_number, column in enumerate(REQUIRED_COLUMNS):
                self.table.setItem(
                    row_number, column_number, QTableWidgetItem(row[column])
                )
        self.status_label.setText(f"Loaded {len(rows)} molecules")

    def on_clear_clicked(self):
        self.table.setRowCount(0)
        self.status_label.setText("No file loaded")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MoleculeViewer()
    window.show()
    sys.exit(app.exec())