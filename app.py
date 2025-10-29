import threading, time, os
from datetime import datetime
from flask import Flask, jsonify, render_template_string
from pymongo import MongoClient
import requests
from bs4 import BeautifulSoup

# ===== Mongo Setup =====
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "yahoo_stocks"
COLL_NAME = "active_stocks"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLL_NAME]

# ===== Scraper (your original logic) =====
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}
URL = "https://finance.yahoo.com/most-active"

def fetchData():
    response = requests.get(URL, headers=HEADERS)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    container = soup.select_one("div.tableContainer")
    if not container:
        raise RuntimeError("Could not find tableContainer on the page (the markup may have changed).")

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

        res = collection.update_one({"symbol": symbol}, {"$set": document}, upsert=True)
        actionUpdate = "updated:" if res.matched_count else "inserted"
        print(f"{actionUpdate} {symbol}")
        liveSymbols.append(symbol)

def scraper_loop(interval_sec=60):
    while True:
        try:
            fetchData()
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(interval_sec)

# ===== Flask App =====
app = Flask(__name__)

HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Most Active Stocks (Yahoo) — Live Dashboard</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body { padding: 16px; }
    .badge-up { background-color: #198754; }
    .badge-down { background-color: #dc3545; }
    .mono { font-variant-numeric: tabular-nums; font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono","Courier New", monospace; }
    .small-muted { font-size: .9rem; color: #6c757d; }
    table td { vertical-align: middle; }
  </style>
</head>
<body>
  <div class="container-fluid">
    <div class="d-flex align-items-center justify-content-between mb-3">
      <h1 class="h3 m-0">Yahoo Finance — Most Active Stocks</h1>
      <div class="small-muted">
        <span id="last-updated">Last refreshed: —</span>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-striped table-hover m-0" id="stocks-table">
            <thead class="table-light">
              <tr>
                <th style="width: 70px;">Rank</th>
                <th>Symbol</th>
                <th>Name</th>
                <th class="text-end">Price</th>
                <th class="text-end">Change</th>
                <th class="text-end">% Change</th>
                <th class="text-end">Volume</th>
              </tr>
            </thead>
            <tbody id="tbody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <p class="small-muted mt-3">
      This app scrapes every 60s in the background and updates MongoDB; the UI polls <code>/api/active</code> every 15s.
    </p>
  </div>

<script>
function badgeFor(changeStr) {
  if (typeof changeStr !== "string") return "";
  if (changeStr.trim().startsWith("-")) return "badge-down";
  return "badge-up";
}
function linkToYahoo(symbol) {
  return `https://finance.yahoo.com/quote/${encodeURIComponent(symbol)}`;
}

async function refreshTable() {
  try {
    const res = await fetch("/api/active");
    const payload = await res.json();
    const rows = payload.data || [];
    const tbody = document.getElementById("tbody");
    tbody.innerHTML = "";

    rows.forEach(row => {
      const tr = document.createElement("tr");

      const tdRank = document.createElement("td");
      tdRank.textContent = row.rank ?? "";
      tdRank.className = "mono";
      tr.appendChild(tdRank);

      const tdSymbol = document.createElement("td");
      const a = document.createElement("a");
      a.href = linkToYahoo(row.symbol);
      a.target = "_blank";
      a.rel = "noopener";
      a.textContent = row.symbol ?? "";
      tdSymbol.appendChild(a);
      tr.appendChild(tdSymbol);

      const tdName = document.createElement("td");
      tdName.textContent = row.name ?? "";
      tr.appendChild(tdName);

      const tdPrice = document.createElement("td");
      tdPrice.className = "text-end mono";
      tdPrice.textContent = row.price ?? "";
      tr.appendChild(tdPrice);

      const tdChange = document.createElement("td");
      tdChange.className = "text-end";
      const badge = document.createElement("span");
      badge.className = "badge " + badgeFor(row.change ?? "");
      badge.textContent = row.change ?? "";
      tdChange.appendChild(badge);
      tr.appendChild(tdChange);

      const tdPct = document.createElement("td");
      tdPct.className = "text-end mono";
      tdPct.textContent = row.percent_change ?? "";
      tr.appendChild(tdPct);

      const tdVol = document.createElement("td");
      tdVol.className = "text-end mono";
      tdVol.textContent = (row.volume != null) ? Number(row.volume).toLocaleString() : "";
      tr.appendChild(tdVol);

      tbody.appendChild(tr);
    });

    document.getElementById("last-updated").textContent =
      "Last refreshed: " + new Date(payload.server_time).toLocaleString();
  } catch (e) {
    console.error(e);
  }
}

refreshTable();
setInterval(refreshTable, 15000);
</script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(HTML)

@app.get("/api/active")
def api_active():
    docs = list(collection.find({}, {"_id": 0}).sort([("rank", 1), ("volume", -1)]))
    if not docs or any("rank" not in d for d in docs):
        docs = sorted(docs, key=lambda d: (d.get("rank", 999999), d.get("symbol","")))
    return jsonify({"data": docs, "server_time": datetime.utcnow().isoformat() + "Z"})

if __name__ == "__main__":
    # start background scraper thread
    t = threading.Thread(target=scraper_loop, kwargs={"interval_sec": 60}, daemon=True)
    t.start()
    app.run(debug=True, host="127.0.0.1", port=5000)
