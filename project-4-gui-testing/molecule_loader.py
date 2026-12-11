import csv

REQUIRED_COLUMNS = ["name", "formula", "molecular_weight"]


def load_molecules(path):
    """Read a molecules CSV and return a list of rows.

    Raises ValueError with a clear message if the file is not valid.
    """
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != REQUIRED_COLUMNS:
                raise ValueError(
                    "File must have the columns: name, formula, molecular_weight"
                )
            rows = list(reader)
    except UnicodeDecodeError:
        raise ValueError("File is not a text CSV file")

    if len(rows) == 0:
        raise ValueError("File has no molecules in it")

    for row in rows:
        try:
            float(row["molecular_weight"])
        except (TypeError, ValueError):
            raise ValueError("molecular_weight must be a number")

    return rows