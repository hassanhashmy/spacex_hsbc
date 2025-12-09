import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

from spacex_cli.config import YEAR


def parse_iso_datetime(date_str: Optional[str]) -> Optional[datetime]:
    """Parse ISO 8601 date string to datetime object."""

    parsed_date = None

    if date_str:
        try:
            normalized_date_str = date_str.replace("Z", "+00:00")
            parsed_date = datetime.fromisoformat(normalized_date_str)
        except ValueError as exc:
            logging.warning(f"Could not parse date string '{date_str}': {exc}")

    return parsed_date


def filter_launches_for_year(launch_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return launches occurring in the specified YEAR."""

    filtered_launches = []

    for launch_item in launch_data:
        launch_date = parse_iso_datetime(launch_item.get("date_utc"))
        if launch_date and launch_date.year == YEAR:
            filtered_launches.append(launch_item)

    logging.debug(f"Filtered {len(filtered_launches)} launches in {YEAR}")

    return filtered_launches
