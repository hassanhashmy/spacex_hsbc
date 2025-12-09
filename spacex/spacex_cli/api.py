import logging
import time
from http import HTTPStatus
from typing import List, Dict, Any

import requests

from spacex_cli.config import API_URL, TIMEOUT, MAX_RETRIES
from spacex_cli.errors import ApiError


def fetch_api() -> List[Dict[str, Any]]:
    """
    Fetch launch data from the SpaceX API.
    - Retries once on timeout
    - Validates status code
    - Validates JSON structure
    """

    total_attempts = MAX_RETRIES + 1

    for attempt in range(1, total_attempts + 1):
        try:
            logging.debug(f"Fetching SpaceX API (attempt {attempt}/{total_attempts})")
            response = requests.get(API_URL, timeout=TIMEOUT)

            if response.status_code != HTTPStatus.OK:
                raise ApiError(f"API returned status {response.status_code}")

            data = response.json()
            if not isinstance(data, list):
                raise ApiError("API response was not a JSON list")

            return data

        except requests.exceptions.Timeout:
            is_last_attempt = (attempt == total_attempts)
            logging.warning("Timeout from API on attempt %d", attempt)

            if is_last_attempt:
                raise ApiError("Request timed out after retrying.")

            time.sleep(1)

        except requests.RequestException as exc:
            raise ApiError(f"API request failed: {exc}")

    raise ApiError("Failed to fetch SpaceX API for unknown reasons.")
