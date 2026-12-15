import json
import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.giants.com"
DEPTH_CHART_URL = BASE_URL + "/team/depth-chart"

INJURY_URL = (
    "https://raw.githubusercontent.com/"
    "Giants-Digital/giants-injury-report/"
    "refs/heads/main/data/injury-data.json"
)

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})

headshot_cache = {}


def normalize_name(name):
    return re.sub(
        r"\s+",
        " ",
        str(name).strip().lower()
    )


def normalize_profile(url):
    if not url:
        return ""

    path = urlparse(urljoin(BASE_URL, url)).path

    return path.rstrip("/").lower()


def get_injury_headshots():
    images_by_profile = {}
    images_by_name = {}

    try:
        response = session.get(INJURY_URL, timeout=30)
        response.raise_for_status()

        data = response.json()
        weeks = data.get("weeks", {})

        if not isinstance(weeks, dict):
            return images_by_profile, images_by_name

        current = data.get("current")

        # Prioritize the current week.
        week_ids = list(weeks.keys())

        if current in week_ids:
            week_ids.remove(current)
            week_ids.insert(0, current)

        for week_id in week_ids:
            week = weeks.get(week_id, {})
            teams = week.get("teams", [])

            if isinstance(teams, dict):
                teams = [teams]

            if not isinstance(teams, list):
                continue

            for team in teams:
                if not isinstance(team, dict):
                    continue

                if team.get("club") != "New York Giants":
                    continue

                for player in team.get("players", []):
                    if not isinstance(player, dict):
                        continue

                    name = player.get("name", "")
                    image = player.get("img", "")
                    profile = player.get("href", "")

                    if not image or not image.startswith("https://"):
                        continue

                    profile_key = normalize_profile(profile)
                    name_key = normalize_name(name)

                    if profile_key:
                        images_by_profile.setdefault(
                            profile_key,
                            image
                        )

                    if name_key:
                        images_by_name.setdefault(
                            name_key,
                            image
                        )

        print(
            "Injury report headshots loaded:",
            len(images_by_name)
        )

    except (requests.RequestException, ValueError) as error:
        print("Could not load injury report images:", error)

    return images_by_profile, images_by_name


def get_roster_headshot(profile_url, player_name):
    if not profile_url:
        return ""

    if profile_url in headshot_cache:
        return headshot_cache[profile_url]

    image_url = ""

    try:
        response = session.get(profile_url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for img in soup.find_all("img"):
            alt = img.get("alt", "").lower()

            src = (
                img.get("src")
                or img.get("data-src")
                or ""
            )

            if (
                normalize_name(player_name) in alt
                and "static.clubs.nfl.com" in src
            ):
                image_url = urljoin(profile_url, src)

                image_url = re.sub(
                    r"/image/upload/.*?/giants/",
                    "/image/upload/"
                    "c_fill,g_face,h_400,w_400/"
                    "f_auto/giants/",
                    image_url
                )

                break

    except requests.RequestException as error:
        print(f"Headshot error for {player_name}: {error}")

    headshot_cache[profile_url] = image_url

    return image_url


def main():
    injury_profiles, injury_names = get_injury_headshots()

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
            cells = row.find_all(["th", "td"], recursive=False)

            if not cells:
                continue

            position = cells[0].get_text(
                " ",
                strip=True
            )

            players = []

            # Each table cell represents a depth level.
            for depth, cell in enumerate(cells[1:], start=1):

                # Capture every player link in the cell.
                links = cell.find_all("a", href=True)

                for link in links:
                    name = link.get_text(" ", strip=True)

                    if not name:
                        continue

                    profile_url = urljoin(
                        BASE_URL,
                        link["href"]
                    )

                    profile_key = normalize_profile(profile_url)
                    name_key = normalize_name(name)

                    # First try injury report headshots.
                    image = (
                        injury_profiles.get(profile_key)
                        or injury_names.get(name_key)
                    )

                    source = "INJURY REPORT"

                    # Fall back to roster headshots.
                    if not image:
                        image = get_roster_headshot(
                            profile_url,
                            name
                        )

                        source = (
                            "ROSTER"
                            if image
                            else "MISSING"
                        )

                    # Save each player individually.
                    players.append({
                        "name": name,
                        "image": image or "",
                        "profile": profile_url,
                        "depth": depth
                    })

                    print(
                        f"{position}: {name} | "
                        f"Depth {depth} | {source}"
                    )

            # Save the complete position.
            depth_chart[section].append({
                "position": position,
                "players": players
            })

    # Validate before overwriting the existing JSON.
    total_players = sum(
        len(position["players"])
        for positions in depth_chart.values()
        for position in positions
    )

    print(f"\nTotal players captured: {total_players}")

    if total_players < 40:
        raise ValueError(
            "Too few players captured. "
            "Refusing to overwrite depth-chart.json."
        )

    # Validate the RB position.
    rb_positions = [
        position
        for position in depth_chart["offense"]
        if position["position"] == "RB"
    ]

    if not rb_positions:
        raise ValueError("RB position missing from depth chart.")

    rb_players = rb_positions[0]["players"]

    print("\nRUNNING BACK DEPTH CHART:")

    for player in rb_players:
        print(
            f"Depth {player['depth']}: "
            f"{player['name']}"
        )

    # Save only after validation passes.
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
