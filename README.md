# Vaigai Parcel Service (VPS)

A Python command-line application for **Vaigai Parcel Service (VPS)** in Tiruchirappalli to validate daily parcel bookings from messy CSV files, calculate shipping charges, find shortest van routes between towns, and generate monthly billing totals.

## Technologies Used

- Python 3.12 (standard library only: `csv`, `json`, `argparse`, `pathlib`, `sys`, `heapq`, `math`, `re`, `random`, `time`)
- `pytest` (automated testing)
- GitHub Actions (CI testing on push and pull requests)

## Project Structure

```text
.
├── algorithms.py
├── COMPLEXITY.md
├── bench.py
├── models.py
├── vps.py
├── billing.py
├── BUGS.md
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── roads.csv
│   └── bookings.csv
├── tests/
│   └── test_vps.py
└── .github/
    └── workflows/
        └── tests.yml
```

## Setup and Installation

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Running Tests and Benchmark

Run the full test suite from the repository root:

```bash
python -m pytest -v
```

Run the lookup performance benchmark:

```bash
python bench.py
```

## CLI Commands (`vps.py`)

Run all commands from the repository root:

| Command | What it does | Exit codes |
| --- | --- | --- |
| `python vps.py summary <bookings.csv>` | Loads bookings, skips blank lines, rejects invalid rows, and prints valid count, rejected count, total charge (`Rs`), and service breakdown sorted A–Z. | `0` on success; `1` if file is missing (`Error: file not found: <path>` to `stderr`). |
| `python vps.py export <bookings.csv> <output.json>` | Exports `valid_count`, `rejected`, `total_charge`, and `parcels` to JSON, creating parent folders if needed, and prints `Wrote <output.json> (<n> parcels)`. | `0` on success; `1` if bookings file is missing (`stderr`). |
| `python vps.py route <from> <to> [--roads <file>]` | Computes the shortest route using Dijkstra's algorithm (defaults to `data/roads.csv`) and prints `<from> -> ... -> <to> (<km> km)` or `No route from <from> to <to>`. | `0` on success or unreachable route; `1` if town is unknown (`Error: Unknown town: <name>`) or roads file is missing (`stderr`). |

## GitHub Actions

The workflow at `.github/workflows/tests.yml` runs `python -m pytest -v` on Python 3.12 on every `push` and `pull_request`.
