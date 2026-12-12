def check_value(name, value, reference, tolerance):
    """Compare one value to its reference. Returns a result dictionary."""
    difference = abs(value - reference)
    return {
        "name": name,
        "value": value,
        "reference": reference,
        "tolerance": tolerance,
        "difference": difference,
        "passed": difference <= tolerance,
    }