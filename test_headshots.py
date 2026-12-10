import requests
from bs4 import BeautifulSoup

URL = "https://www.giants.com/team/players-roster/andrew-thomas/"

response = requests.get(
    URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("Page status:", response.status_code)

print("\nPLAYER IMAGES FOUND:")

for img in soup.find_all("img"):
    src = (
        img.get("src")
        or img.get("data-src")
        or ""
    )

    alt = img.get("alt", "")

    if "thomas" in alt.lower() or "headshot" in src.lower():
        print("ALT:", alt)
        print("IMAGE:", src)
        print("---")
