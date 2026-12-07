# Tests for fetch.py using a FAKE PubChem. No real internet needed.

import pytest
import requests
import responses

from cpipe import config, fetch

URL = (
    f"{config.PUBCHEM_BASE}/compound/cid/2244"
    "/property/IsomericSMILES,MolecularFormula,MolecularWeight/JSON"
)

# A copy of what PubChem really sent us for aspirin
GOOD_REPLY = {
    "PropertyTable": {
        "Properties": [
            {
                "CID": 2244,
                "MolecularFormula": "C9H8O4",
                "MolecularWeight": "180.16",
                "SMILES": "CC(=O)OC1=CC=CC=C1C(=O)O",
            }
        ]
    }
}


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    # Skip the sleep so retry tests run instantly
    monkeypatch.setattr(fetch.time, "sleep", lambda seconds: None)


@pytest.fixture
def temp_cache(tmp_path, monkeypatch):
    # Use a throwaway folder so tests never touch your real cache
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)


@responses.activate
def test_fetch_returns_clean_data():
    responses.add(responses.GET, URL, json=GOOD_REPLY, status=200)

    compound = fetch.fetch_compound(2244)

    assert compound["cid"] == 2244
    assert compound["formula"] == "C9H8O4"
    assert compound["weight"] == 180.16  # a number, not text


@responses.activate
def test_retry_then_success():
    responses.add(responses.GET, URL, status=503)
    responses.add(responses.GET, URL, status=503)
    responses.add(responses.GET, URL, json=GOOD_REPLY, status=200)

    compound = fetch.fetch_with_retry(2244)

    assert compound["cid"] == 2244
    assert len(responses.calls) == 3  # failed twice, worked on the third


@responses.activate
def test_gives_up_after_three_failures():
    responses.add(responses.GET, URL, status=503)

    with pytest.raises(requests.exceptions.HTTPError):
        fetch.fetch_with_retry(2244)

    assert len(responses.calls) == 3


@responses.activate
def test_no_retry_on_bad_request():
    responses.add(responses.GET, URL, status=400)

    with pytest.raises(requests.exceptions.HTTPError):
        fetch.fetch_with_retry(2244)

    assert len(responses.calls) == 1  # tried once, then gave up


@responses.activate
def test_cache_downloads_only_once(temp_cache):
    responses.add(responses.GET, URL, json=GOOD_REPLY, status=200)

    first = fetch.get_compound(2244)
    second = fetch.get_compound(2244)

    assert first == second
    assert len(responses.calls) == 1  # second call came from the cache