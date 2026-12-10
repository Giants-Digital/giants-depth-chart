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

    print(f"Page status: {response.status_code}")
    print(f"Tables found: {len(tables)}")

    for index, table in enumerate(tables):
        rows = table.find_all("tr")
        print(f"Table {index + 1}: {len(rows)} rows")

if __name__ == "__main__":
    main()
