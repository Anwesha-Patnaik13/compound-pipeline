# Checks that our bad-data file really contains the problems we planned.

import pandas as pd

from cpipe import config


def test_bad_file_has_the_problems_we_want():
    df = pd.read_csv(config.BAD_CSV, dtype=str)

    assert len(df) == 5
    assert df["cid"].duplicated().any()  # a repeated CID
    assert df["name"].isna().any()  # a blank name
    assert not df["cid"].str.isdigit().all()  # a CID that isn't a number