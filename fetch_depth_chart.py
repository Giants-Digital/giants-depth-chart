import json
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.giants.com"
DEPTH_CHART_URL = BASE_URL + "/team/depth-chart"

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})

headshot_cache = {}


def get_headshot(profile_url, player_name):

    if not profile_url:
        return ""

    if profile_url in headshot_cache:
        return headshot_cache[profile_url]

    try:
        response = session.get(profile_url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        images = soup.find_all("img")

        # Look for the player's official roster image.
        for img in images:

            alt = img.get("alt", "").lower()
            src = img.get("src") or img.get("data-src") or ""

            if not src:
                continue

            if (
                player_name.lower() in alt
                and "static.clubs.nfl.com" in src
            ):
                image_url = urljoin(profile_url, src)

                headshot_cache[profile_url] = image_url

                return image_url

        print(f"No headshot found: {player_name}")

    except requests.RequestException as error:
        print(f"Error retrieving {player_name}: {error}")

    headshot_cache[profile_url] = ""

    return ""


def main():

    response = session.get(
        DEPTH_CHART_URL,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    tables = soup.find_all("table")

    if len(tables) != 3:
        raise ValueError(
            f"Expected 3 tables, found {len(tables)}"
        )

    sections = [
        "offense",
        "defense",
        "specialTeams"
    ]

    depth_chart = {}

    for section, table in zip(sections, tables):

        depth_chart[section] = []

        rows = table.find_all("tr")[1:]

        for row in rows:

            cells = row.find_all(["th", "td"])

            if not cells:
                continue

            position = cells[0].get_text(
                " ", strip=True
            )

            players = []

            for cell in cells[1:]:

                name = cell.get_text(" ", strip=True)

                if not name:
                    continue

                link = cell.find("a", href=True)

                profile_url = ""

                if link:
                    profile_url = urljoin(
                        BASE_URL,
                        link["href"]
                    )

                headshot = get_headshot(
                    profile_url,
                    name
                )

                players.append({
                    "name": name,
                    "image": headshot,
                    "profile": profile_url
                })

                print(
                    f"{position}: {name} | "
                    f"Image: {'YES' if headshot else 'NO'}"
                )

                time.sleep(0.2)

            depth_chart[section].append({
                "position": position,
                "players": players
            })

    with open(
        "depth-chart.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            depth_chart,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nDepth chart JSON updated!")

    for section, positions in depth_chart.items():
        print(
            f"{section}: {len(positions)} positions"
        )


if __name__ == "__main__":
    main()
