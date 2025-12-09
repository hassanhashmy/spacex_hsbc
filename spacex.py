import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime
from typing import List, Dict, Any, Optional

import requests

# ----------------------------------------------------------------------
# Configuration Constants
# ----------------------------------------------------------------------

API_URL = "https://api.spacexdata.com/v4/launches"
DEFAULT_CACHE = "launches.json"
YEAR = 2022
TIMEOUT = 15
MAX_RETRIES = 1

# ----------------------------------------------------------------------
# Custom Exceptions
# ----------------------------------------------------------------------

class ApiError(Exception):
    """Raised when the SpaceX API cannot be fetched or returns invalid data."""
    pass


# ----------------------------------------------------------------------
# Logging
# ----------------------------------------------------------------------

def setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="[%(levelname)s] %(message)s"
    )

# ----------------------------------------------------------------------
# Caching Utilities
# ----------------------------------------------------------------------

def ensure_dir(path: str) -> None:
    """Ensure parent directory exists."""

    absolute_path = os.path.abspath(path)
    parent_directory = os.path.dirname(absolute_path)

    if parent_directory and not os.path.exists(parent_directory):
        os.makedirs(parent_directory, exist_ok=True)


def load_cache(path: str) -> Optional[List[Dict[str, Any]]]:
    """Load cached JSON list or return None."""

    cached_data = None

    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as cache_file:
                loaded_data = json.load(cache_file)

            if isinstance(loaded_data, list):
                cached_data = loaded_data
            else:
                logging.warning(f"Cache file {path} contains invalid data type: expected list")

        except OSError as exc:
            logging.warning(f"Could not read cache file {path}: {exc}")
        except json.JSONDecodeError as exc:
            logging.warning(f"Cache file {path} contains invalid JSON: {exc}")

    return cached_data


def save_cache(path: str, data: List[Dict[str, Any]]) -> None:
    """Save JSON list to cache file."""

    ensure_dir(path)
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file)
    except OSError as exc:
        logging.warning(f"Could not write cache to {path}: {exc}")
    except Exception as exc:
        logging.warning(f"Could not serialize data to JSON: {exc}")


# ----------------------------------------------------------------------
# API Fetching
# ----------------------------------------------------------------------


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

            if response.status_code != 200:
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


def get_launch_data(cache_path: str, refresh: bool) -> List[Dict[str, Any]]:
    """Return launch list, using cache unless refresh is true."""

    launch_data = None

    if not refresh:
        cached_launch_data = load_cache(cache_path)
        if cached_launch_data is not None:
            logging.debug("Loaded launch data from cache.")
            launch_data = cached_launch_data

    if launch_data is None:
        launch_data = fetch_api()
        save_cache(cache_path, launch_data)

    return launch_data


# ----------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------


def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse ISO 8601 date string to datetime object."""

    parsed_date = None

    if date_str:
        try:
            normalized_date_str = date_str.replace("Z", "+00:00")
            parsed_date = datetime.fromisoformat(normalized_date_str)
        except ValueError as exc:
            logging.warning(f"Could not parse date string '{date_str}': {exc}")

    return parsed_date


def launches_2022(launch_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return launches occurring in the specified YEAR."""

    filtered_launches = []

    for launch_item in launch_data:
        launch_date = parse_date(launch_item.get("date_utc"))
        if launch_date and launch_date.year == YEAR:
            filtered_launches.append(launch_item)

    logging.debug(f"Filtered {len(filtered_launches)} launches in {YEAR}")

    return filtered_launches


# ----------------------------------------------------------------------
# Actions
# ----------------------------------------------------------------------

def action_report(launches: List[Dict[str, Any]]) -> None:
    """Display launch statistics including total, successes, failures, and success ratio."""

    total_launches = len(launches)
    successful_launches = sum(1 for launch in launches if launch.get("success") is True)
    failed_launches = sum(1 for launch in launches if launch.get("success") is False)
    launches_with_known_outcome = successful_launches + failed_launches

    success_ratio_percentage = 0
    if launches_with_known_outcome > 0:
        success_ratio_percentage = (successful_launches / launches_with_known_outcome) * 100

    print(
        f"Total: {total_launches} | Successful: {successful_launches} | Failed: {failed_launches} | Success ratio: {success_ratio_percentage:.0f}%")


def action_payloads(launches: List[Dict[str, Any]]) -> None:
    """Display average number of payloads per launch."""

    average_payloads = 0.0

    if launches:
        total_payloads = 0

        for launch in launches:
            launch_payloads = launch.get("payloads") or []
            total_payloads += len(launch_payloads)

        average_payloads = total_payloads / len(launches)

    print(f"Average payloads per launch: {average_payloads:.2f}")


def action_launchpads(launches: List[Dict[str, Any]]) -> None:
    """Display launch counts grouped by launchpad, sorted by frequency."""

    launchpad_counts: Dict[str, int] = {}

    for launch in launches:
        launchpad_id = launch.get("launchpad") or "unknown"
        launchpad_counts[launchpad_id] = launchpad_counts.get(launchpad_id, 0) + 1

    sorted_launchpads = sorted(launchpad_counts.items(), key=lambda item: -item[1])

    for launchpad_id, launch_count in sorted_launchpads:
        print(f"{launchpad_id} — {launch_count}")


# ----------------------------------------------------------------------
# CLI Parsing
# ----------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    """Parse and return command-line arguments for the SpaceX Launch Report Tool."""

    argument_parser = argparse.ArgumentParser(description="SpaceX Launch Report Tool")

    argument_parser.add_argument(
        "--action",
        required=True,
        choices=["report", "payloads", "launchpads"],
        help="Which report to generate"
    )

    argument_parser.add_argument(
        "--cache",
        default=DEFAULT_CACHE,
        help=f"Cache file path (default: {DEFAULT_CACHE})"
    )

    argument_parser.add_argument(
        "--refresh",
        action="store_true",
        help="Ignore cache and fetch new data"
    )

    argument_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )

    parsed_arguments = argument_parser.parse_args()

    return parsed_arguments


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
def main() -> int:
    try:
        args = parse_args()
        setup_logging(args.verbose)

        all_launch_data = get_launch_data(args.cache, args.refresh)
        filtered_launches = launches_2022(all_launch_data)

        if args.action == "report":
            action_report(filtered_launches)
        elif args.action == "payloads":
            action_payloads(filtered_launches)
        elif args.action == "launchpads":
            action_launchpads(filtered_launches)

        return 0
    except ApiError as e:
        logging.error(str(e))
        return 1
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
