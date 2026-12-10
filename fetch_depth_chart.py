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

    sections = ["OFFENSE", "DEFENSE", "SPECIAL TEAMS"]

    for section, table in zip(sections, tables):
        print(f"\n===== {section} =====")

        rows = table.find_all("tr")

        for row in rows:
            cells = row.find_all(["th", "td"])

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            if values:
                print(" | ".join(values))

if __name__ == "__main__":
    main()
