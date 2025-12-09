# SpaceX Launches CLI Tool

A command-line tool that fetches SpaceX launch data from the public SpaceX API, caches it locally, filters launches for the year **2022**, and produces useful reports.

The project is implemented in **Python 3** with a focus on clean structure, readability, and robust error handling.

---

## Features

- Fetch SpaceX launch data from the public API
- Automatic caching to avoid unnecessary API calls
- Retry mechanism on timeout
- Filtering of launches for the year 2022
- Three report types:
  - `report` – summary of total, successful, and failed launches + success ratio
  - `payloads` – average number of payloads per launch
  - `launchpads` – launch count per launchpad
- Verbose logging (`-v`) for debugging
- Custom `ApiError` exception for clear API failures

---

## Project Structure


```text
spacex/
│
├── spacex.py                # Entry point: run with `python spacex.py ...`
│
└── spacex_cli/
    ├── __init__.py
    ├── main.py              # Orchestrates CLI flow and top-level error handling
    ├── cli.py               # Argument parsing using argparse
    ├── config.py            # Configuration constants (API URL, YEAR, TIMEOUT, etc.)
    ├── logging_utils.py     # Logging configuration (verbose vs normal)
    ├── errors.py            # Custom ApiError exception
    ├── api.py               # API call logic + retry and validation
    ├── cache.py             # Cache load/save helpers and directory handling
    ├── data_loader.py       # get_launch_data: decides between cache vs API
    ├── filters.py           # Date parsing and filtering launches by year
    └── actions.py           # Report actions: report, payloads, launchpads
```

## Requirements

- Python **3.8 or higher**
- Install dependencies using pip

```bash
pip install -r requirements.txt
```

## Usage

Run the CLI via the top-level `spacex.py` file:

```bash
python spacex.py --action report
```

## Available Actions

```bash
python spacex.py --action report
python spacex.py --action payloads
python spacex.py --action launchpads
```
