import logging
from typing import List, Dict, Any

from spacex_cli.api import fetch_api
from spacex_cli.cache import load_cache, save_cache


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
