import json
import math
import csv


def get_distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def main():
    try:

        with open("base_case.json", "r") as file:
            data = json.load(file)
    except FileNotFoundError:
        print("Error: 'base_case.json' file not found!")
        return

    warehouse_map = {wh["id"]: wh["location"] for wh in data["warehouses"]}

    agent_status = {}

    for ag in data["agents"]:
        agent_status[ag["id"]] = {
            "current_pos": ag["location"],
            "total_distance": 0,
            "packages_delivered": 0,
        }

    for pkg in data["packages"]:
        wh_id = pkg["warehouse_id"]
        wh_coords = warehouse_map[wh_id]
        dest_coords = pkg["destination"]

        nearest_agent = None
        min_dist = float("inf")

        # Find the nearest agent to the warehouse
        for aid, status in agent_status.items():
            d = get_distance(status["current_pos"], wh_coords)

            if d < min_dist:
                min_dist = d
                nearest_agent = aid

        # Calculate travel distances
        dist_to_wh = get_distance(agent_status[nearest_agent]["current_pos"], wh_coords)

        dist_to_dest = get_distance(wh_coords, dest_coords)

        agent_status[nearest_agent]["total_distance"] += dist_to_wh + dist_to_dest
        agent_status[nearest_agent]["packages_delivered"] += 1

        agent_status[nearest_agent]["current_pos"] = dest_coords

    report = {}
    best_agent = None
    min_efficiency = float("inf")

    csv_data = []

    for aid, status in agent_status.items():
        count = status["packages_delivered"]

        if count == 0:
            continue

        total_dist = round(status["total_distance"], 2)

        efficiency = round(total_dist / count, 2)

        report[aid] = {
            "packages_delivered": count,
            "total_distance": total_dist,
            "efficiency": efficiency,
        }

        csv_data.append([aid, count, total_dist, efficiency])

        if efficiency < min_efficiency:
            min_efficiency = efficiency
            best_agent = aid

    report["best_agent"] = best_agent

    # Save report as JSON
    with open("report.json", "w") as out_file:
        json.dump(report, out_file, indent=4)

    # Bonus: Export agent performance data to CSV
    with open("agent_performance.csv", "w", newline="") as f:
        writer = csv.writer(f)

        # Write CSV header
        writer.writerow(
            ["Agent_ID", "Packages_Delivered", "Total_Distance", "Efficiency"]
        )

        # Write agent performance records
        writer.writerows(csv_data)

    print("Success: 'report.json' and 'agent_performance.csv' have been generated!")


if __name__ == "__main__":
    main()
