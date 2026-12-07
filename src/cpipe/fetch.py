# fetch.py - get compounds from PubChem

import json
import time

import requests

from cpipe import config

# Server problems that are worth trying again
RETRY_CODES = (429, 500, 502, 503, 504)


def fetch_compound(cid):
    # 1. Build the web address
    url = (
        f"{config.PUBCHEM_BASE}/compound/cid/{cid}"
        "/property/IsomericSMILES,MolecularFormula,MolecularWeight/JSON"
    )

    # 2. Ask PubChem
    response = requests.get(url, timeout=config.REQUEST_TIMEOUT_S)
    response.raise_for_status()  # raises an error if the status is not 200

    # 3. Dig out the data
    data = response.json()
    item = data["PropertyTable"]["Properties"][0]

    # 4. Return only what we need
    return {
        "cid": item["CID"],
        "smiles": item["SMILES"],
        "formula": item["MolecularFormula"],
        "weight": float(item["MolecularWeight"]),
    }


def fetch_with_retry(cid):
    # Try up to MAX_RETRIES times. Wait a little longer after each failure.
    for attempt in range(1, config.MAX_RETRIES + 1):
        is_last_try = attempt == config.MAX_RETRIES

        try:
            return fetch_compound(cid)

        except requests.exceptions.HTTPError as error:
            code = error.response.status_code
            if code not in RETRY_CODES or is_last_try:
                raise  # our mistake (400, 404) or out of tries: give up

        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            if is_last_try:
                raise  # out of tries: give up

        time.sleep(attempt)  # wait 1 second, then 2 seconds, then try again


def get_compound(cid):
    # Use the saved copy if we have one, otherwise download and save it.
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = config.CACHE_DIR / f"{cid}.json"

    if cache_file.exists():
        return json.loads(cache_file.read_text())

    time.sleep(0.5)  # be polite to PubChem: no more than 2 requests per second
    compound = fetch_with_retry(cid)
    cache_file.write_text(json.dumps(compound))
    return compound