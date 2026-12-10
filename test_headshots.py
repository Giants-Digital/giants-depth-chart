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

print("PLAYER IMAGE OPTIONS:")

for img in soup.find_all("img"):

    alt = img.get("alt", "")

    if "thomas" in alt.lower():

        print("\nALT:", alt)

        print("SRC:", img.get("src"))

        print("DATA-SRC:", img.get("data-src"))

        print("SRCSET:", img.get("srcset"))

        print("DATA-SRCSET:", img.get("data-srcset"))
