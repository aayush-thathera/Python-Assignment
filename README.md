# FastBox Delivery System Simulation

A Python-based logistics simulator that assigns delivery agents to packages based on nearest warehouse distance and generates operational reports.

## Project Overview

This project simulates a delivery workflow for a logistics company. It reads warehouse, agent, and package data from a JSON file, assigns the nearest agent for each package, simulates delivery travel with random delays, and generates final performance outputs.

## Features

- Nearest agent assignment using Euclidean distance
- Tie-break rule based on fewer assigned packages
- Random delivery delays for realism
- JSON report generation (`report.json`)
- Top performer CSV export (`top_performer.csv`)
- Optional ASCII route visualization in report output

## Project Structure

```text
FastBox-Delivery-System/
│
├── main.py
├── data.json
├── report.json
├── top_performer.csv
├── README.md
└── screenshots/
```

## How To Run

1. Make sure Python 3 is installed.
2. Open terminal in project directory.
3. Run:

```bash
python3 main.py
```

## Sample Output

After running the script:

- `report.json` contains package-level logs, agent performance, ASCII route strings, and top performer details.
- `top_performer.csv` contains one row with the best-performing agent.

Console output:

```text
Simulation completed successfully.
Report generated: report.json
Top performer CSV generated: top_performer.csv
```

## Bonus Tasks Attempted

- [x] Random delivery delays
- [x] Export to CSV
- [x] ASCII Route Visualization
- [ ] Dynamic Agent Joining

## Logic Assumptions

- If two agents are at equal distance from a warehouse, the agent with fewer assigned packages is selected.
- Euclidean distance is used for all movement calculations.
- Agents can deliver multiple packages in sequence.
- Efficiency score = total distance traveled / packages delivered.
- Top performer is selected based on lowest efficiency score.
