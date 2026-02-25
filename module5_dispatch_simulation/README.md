# Emergency Ambulance Dispatch Simulation System

## Project Description
This project simulates an emergency ambulance dispatch system. It generates synthetic emergency call records, applies severity-based dispatch rules to assign resources, and produces a final report of dispatch assignments with estimated response times.

### Dispatch Rules
| Severity | Assigned To         | Response Time (min) |
|----------|---------------------|---------------------|
| High     | Nearest Hospital    | 3–8                 |
| Medium   | Available Ambulance | 8–15                |
| Low      | Waiting Queue       | 15–30               |

## Folder Structure
```
module5_dispatch_simulation/
│
├── dataset/
│   └── dispatch_data.csv          # Generated emergency records (200 rows)
│
├── src/
│   ├── generate_emergency_data.py # Step 1 — Data generator
│   ├── dispatch_logic.py          # Step 2 — Dispatch rules & response-time logic
│   └── simulate_dispatch.py       # Step 3 — Simulation runner
│
├── output/
│   └── dispatch_results.csv       # Final dispatch results
│
└── README.md
```

## How to Run

### Prerequisites
- Python 3.9+
- pandas

Install pandas if you don't already have it:
```bash
pip install pandas
```

### Step-by-step Execution
Run the following commands from the **project root** (`module5_dispatch_simulation/`):

**1. Generate the emergency dataset**
```bash
python src/generate_emergency_data.py
```
This creates `dataset/dispatch_data.csv` with 200 random emergency records.

**2. Run the dispatch simulation**
```bash
python src/simulate_dispatch.py
```
This reads the dataset, applies dispatch logic, and saves results to `output/dispatch_results.csv`.

## Required Python Libraries
- **pandas** — data manipulation and CSV I/O
- **csv** — CSV writing (standard library)
- **random** — random number generation (standard library)
- **os** — file-path handling (standard library)
