# SpaceX Launch Report Tool — README

## Overview
This project implements a command-line tool that retrieves SpaceX launch data from the public API and generates summary reports for launches in 2022.  
To demonstrate both practical implementation and strong software-engineering design, the solution is presented in two approaches:

1. **A single-script implementation (`spacex.py`)**  
2. **A modular, multi-file architecture (proposed professional structure)**

Both approaches meet the assignment requirements but differ in scalability and maintainability.

---

## Approach 1 — Single-Script Implementation (`spacex.py`)

This is the primary implementation submitted for the assignment. It contains the full functionality in one self-contained script.

### Features
- Fetches and caches SpaceX launch data  
- Filters launches for the year 2022  
- Provides three report types (`report`, `payloads`, `launchpads`)  
- Supports verbose logging (`-v`)  
- Handles HTTP timeouts, retries, and malformed data gracefully  

### Internal Structure of the Script
Although the code exists in a single file, it is organized into clear logical sections:

- Configuration constants  
- Logging setup  
- Custom error classes  
- Cache utilities  
- API fetching logic  
- Data parsing and filtering  
- Report generation functions  
- Argument parsing with argparse  
- Main controller function

### Why a Single Script?
- Simple to submit and run  
- No project setup required  
- Keeps all logic visible for graders  
- Still structured using modular thinking  

---

## Approach 2 — Modular Multi-File Architecture (Proposed Design)

Before coding, the project was architected as a modular system—similar to how a production application would be built.  
This demonstrates clean separation of concerns and scalable design.

### Proposed File Structure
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


### Module Responsibilities
- **main.py** – Coordinates full execution flow and handles runtime errors  
- **cli.py** – Defines and parses CLI arguments  
- **config.py** – Holds constants like API URL, TIMEOUT, YEAR  
- **logging_utils.py** – Configures logging  
- **errors.py** – Contains custom exceptions  
- **api.py** – Performs API calls, retry logic, JSON validation  
- **cache.py** – Loads and writes cache files  
- **data_loader.py** – Decides whether to load from cache or API  
- **filters.py** – Parses and filters launch data  
- **actions.py** – Contains the report logic  

### Why Modular?
- Easier long-term maintenance  
- Better scalability  
- Testable components  
- Cleaner separation of concerns  

### Why Submit One Script?
The assignment requires only a single CLI tool.  
The functionality is consolidated into one file, but the design is informed by modular architecture.

---

## How the Tool Works

### 1. Data Loading
- Loads from cache unless `--refresh` is used  
- Fetches fresh API data if needed  

### 2. Data Filtering
- Parses `date_utc`  
- Keeps only launches from 2022  
- Safely ignores invalid data  

### 3. Report Actions
- `report` – totals, success/failure counts, success ratio  
- `payloads` – average payload count  
- `launchpads` – launch frequency by pad  

### 4. Error Handling & Debugging
- Timeout + retry  
- Clear exceptions  
- Verbose mode  

---

## Usage Examples

```bash
python spacex.py --action report
python spacex.py --action payloads
python spacex.py --action launchpads
```


---

## CLI Arguments
| Argument | Description |
|----------|-------------|
| `--action` | Required: choose report type |
| `--verbose` | Enable debug logging |
| `--refresh` | Ignore cache and re-fetch |
| `--cache PATH` | Custom cache file path |


---
