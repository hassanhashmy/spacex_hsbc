import json
import logging
import os
from typing import List, Dict, Any, Optional


def ensure_parent_dir_exists(path: str) -> None:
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

    ensure_parent_dir_exists(path)
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file)
    except OSError as exc:
        logging.warning(f"Could not write cache to {path}: {exc}")
    except Exception as exc:
        logging.warning(f"Could not serialize data to JSON: {exc}")
