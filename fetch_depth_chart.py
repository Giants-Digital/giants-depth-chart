import json
import requests
from bs4 import BeautifulSoup

URL = "https://www.giants.com/team/depth-chart"

def main():
    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    tables = soup.find_all("table")

    if len(tables) != 3:
        raise ValueError(
            f"Expected 3 depth chart tables, found {len(tables)}"
        )

    sections = ["offense", "defense", "specialTeams"]

    depth_chart = {}

    for section, table in zip(sections, tables):

        depth_chart[section] = []

        rows = table.find_all("tr")[1:]

        for row in rows:

            cells = row.find_all(["th", "td"])

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            if not values:
                continue

            position = values[0]

            players = [
                name for name in values[1:]
                if name
            ]

            depth_chart[section].append({
                "position": position,
                "players": players
            })

    with open("depth-chart.json", "w", encoding="utf-8") as file:
        json.dump(
            depth_chart,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("Depth chart JSON created successfully!")

    for section, positions in depth_chart.items():
        print(f"{section}: {len(positions)} positions")

if __name__ == "__main__":
    main()
