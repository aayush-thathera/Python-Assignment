import csv
import json
import math
import random
from pathlib import Path


def load_data(file_path):
    """Load input JSON data safely."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: Input file not found -> {file_path}")
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {file_path}")
    return None


def euclidean_distance(x1, y1, x2, y2):
    """Calculate Euclidean distance between two points."""
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def find_best_agent(warehouse, agents, agent_stats):
    """
    Assign nearest available agent.
    Tie-break rule: fewer assigned packages wins.
    """
    best_agent = None
    best_distance = float("inf")

    for agent in agents:
        # Skip agents that are marked unavailable
        if not agent.get("available", True):
            continue
        distance = euclidean_distance(
            agent["x"], agent["y"], warehouse["x"], warehouse["y"]
        )

        if distance < best_distance:
            best_distance = distance
            best_agent = agent
        elif distance == best_distance:
            current_count = agent_stats[agent["id"]]["packages_delivered"]
            best_count = agent_stats[best_agent["id"]]["packages_delivered"]
            if current_count < best_count:
                best_agent = agent

    return best_agent, best_distance


def simulate_deliveries(data):
    """Run package assignment and delivery simulation."""
    warehouses = {item["id"]: item for item in data["warehouses"]}
    agents = data["agents"]
    packages = data["packages"]

    # Sort packages so that high priority ones are processed first
    priority_order = {"high": 0, "medium": 1, "low": 2}
    packages_sorted = sorted(
        packages, key=lambda p: priority_order.get(p.get("priority", "medium"), 1)
    )

    agent_stats = {
        agent["id"]: {
            "agent_name": agent["name"],
            "packages_delivered": 0,
            "total_distance": 0.0,
            "total_delay_minutes": 0,
        }
        for agent in agents
    }

    package_logs = []

    for package in packages_sorted:
        warehouse = warehouses.get(package["warehouse_id"])
        if not warehouse:
            # Skip invalid package entries while keeping script stable.
            continue

        # Calculate nearest agent
        selected_agent, to_warehouse = find_best_agent(warehouse, agents, agent_stats)
        if selected_agent is None:
            # No available agent for this package
            continue

        # Simulate delivery movement
        to_destination = euclidean_distance(
            warehouse["x"],
            warehouse["y"],
            package["destination_x"],
            package["destination_y"],
        )

        # Random delay between 1–5 minutes
        random_delay = random.randint(1, 5)
        total_trip_distance = to_warehouse + to_destination

        agent_record = agent_stats[selected_agent["id"]]
        agent_record["packages_delivered"] += 1
        agent_record["total_distance"] += total_trip_distance
        agent_record["total_delay_minutes"] += random_delay

        log_entry = {
            "package_id": package["id"],
            "warehouse_id": package["warehouse_id"],
            "priority": package.get("priority"),
            "assigned_agent_id": selected_agent["id"],
            "assigned_agent_name": selected_agent["name"],
            "distance_agent_to_warehouse": round(to_warehouse, 2),
            "distance_warehouse_to_destination": round(to_destination, 2),
            "total_distance_for_package": round(total_trip_distance, 2),
            "delay_minutes": random_delay,
        }
        package_logs.append(log_entry)

        # Print ASCII route visualization in terminal
        route_text = build_ascii_route(log_entry)
        print(route_text)

    return agent_stats, package_logs


def build_ascii_route(package_log):
    """ASCII route visualization for one package."""
    return (
        f"Agent {package_log['assigned_agent_id']} "
        f"-> Warehouse {package_log['warehouse_id']} "
        f"-> Destination {package_log['package_id']}"
    )


def create_report(agent_stats, package_logs):
    """Generate performance report with efficiency and delay details."""
    agent_summary = []
    top_agent = None

    for agent_id, stats in agent_stats.items():
        delivered = stats["packages_delivered"]
        efficiency = (
            stats["total_distance"] / delivered if delivered > 0 else float("inf")
        )

        summary = {
            "agent_id": agent_id,
            "agent_name": stats["agent_name"],
            "packages_delivered": delivered,
            "total_distance": round(stats["total_distance"], 2),
            "total_delay_minutes": stats["total_delay_minutes"],
            "efficiency_score": round(efficiency, 2) if delivered > 0 else None,
        }
        agent_summary.append(summary)

        if delivered > 0:
            if top_agent is None or efficiency < top_agent["efficiency_score"]:
                top_agent = {
                    "agent_id": agent_id,
                    "agent_name": stats["agent_name"],
                    "packages_delivered": delivered,
                    "total_distance": round(stats["total_distance"], 2),
                    "total_delay_minutes": stats["total_delay_minutes"],
                    "efficiency_score": round(efficiency, 2),
                }

    total_delayed = sum(1 for p in package_logs if p["delay_minutes"] > 0)
    total_packages = len(package_logs)

    report = {
        "total_packages_delivered": total_packages,
        "total_delayed_deliveries": total_delayed,
        "packages": package_logs,
        "ascii_routes": [build_ascii_route(item) for item in package_logs],
        "agent_performance": agent_summary,
        "best_performing_agent": top_agent,
    }
    return report


def export_top_performer_csv(top_performer, output_file):
    """Export top-performing agent to CSV."""
    if not top_performer:
        return

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(top_performer.keys()))
        writer.writeheader()
        writer.writerow(top_performer)


def save_json_report(report, output_file):
    """Save report dictionary to JSON file."""
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)


def main():
    random.seed(42)  # Keeps output stable for demo and evaluation.

    base_path = Path(__file__).parent
    input_file = base_path / "data.json"
    report_file = base_path / "report.json"
    csv_file = base_path / "top_performer.csv"

    data = load_data(input_file)
    if not data:
        return

    agent_stats, package_logs = simulate_deliveries(data)
    report = create_report(agent_stats, package_logs)

    # Generate performance report
    save_json_report(report, report_file)

    # Export top performer to CSV
    export_top_performer_csv(report["best_performing_agent"], csv_file)

    print("Simulation completed successfully.")
    print(f"Report generated: {report_file.name}")
    print(f"Top performer CSV generated: {csv_file.name}")


if __name__ == "__main__":
    main()
