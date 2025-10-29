import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
import time

client = MongoClient('mongodb://localhost:27017/')
db = client['yahoo_stocks']
collection = db['active_stocks']

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}
url = "https://finance.yahoo.com/most-active"
def fetchData():
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    container = soup.select_one("div.tableContainer")
    table = container.find("table")
    rows = table.tbody.find_all("tr")
    print("Fetching data now...\n")

    liveSymbols = []
    for rank, tr in enumerate(rows, start=1):
        cols = tr.find_all("td")
        symbol = cols[0].get_text(strip=True)
        name = cols[1].get_text(strip=True)
        price = cols[3].get_text(strip=True)
        change = cols[4].get_text(strip=True)
        pct = cols[5].get_text(strip=True)
        voltxt = cols[6].get_text(strip=True).replace(",", "")

        if voltxt.endswith("M"):
            volume = float(voltxt[:-1]) * 1_000_000
        elif voltxt.endswith("B"):
            volume = float(voltxt[:-1]) * 1_000_000_000
        else:
            volume = float(voltxt)

        document = {
            "rank": rank,
            "symbol": symbol,
            "name": name,
            "price": price,
            "change": change,
            "percent_change": pct,
            "volume": volume
        }

        res = collection.update_one(
            {"symbol": symbol},
            {"$set": document},
            upsert=True
        )
        actionUpdate = "updated:" if res.matched_count else "inserted"
        print(f"{actionUpdate} {symbol}")
        liveSymbols.append(symbol)

if __name__ == "__main__":
    while True:
        try:
            fetchData()
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(60)
