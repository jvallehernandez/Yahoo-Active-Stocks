# 📈 Yahoo Most Active — Flask Dashboard

A simple **Flask web app** that scrapes **Yahoo Finance "Most Active" stocks** every 60 seconds, stores the data in **MongoDB**, and displays it on a live-updating dashboard.
<p align="center">
  <img src="./visual-active-stocks.png" alt="Yahoo Most Active Dashboard Screenshot" width="800">
  <br>
  <em>Live Dashboard — Flask + MongoDB + Yahoo Finance</em>
</p>
---

## 🚀 Features
- Scrapes Yahoo Finance “Most Active” stocks automatically every 60 seconds  
- Saves results to MongoDB (symbol, name, price, change, percent, volume)  
- Displays data in a clean Bootstrap dashboard  
- Exposes a `/api/active` endpoint for JSON output  
- Refreshes automatically every 15 seconds on the client side  

---

## ⚙️ Requirements
- Python **3.9+**
- **MongoDB** (local or remote instance)

---

## 🧩 Installation

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/<your-username>/yahoo-most-active-dashboard.git
cd yahoo-most-active-dashboard
2️⃣ Create a Virtual Environment

python -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate
3️⃣ Install Dependencies

pip install -r requirements.txt
4️⃣ Start MongoDB
If you don’t have it running locally, start it via Docker:

docker run -d -p 27017:27017 --name mongo mongo:7
5️⃣ Run the Application

python app.py
Then open your browser at:
👉 http://localhost:5000

🧠 How It Works
The background thread scrapes Yahoo Finance "Most Active" every 60 seconds.

Each stock record is parsed with BeautifulSoup and saved (upserted) in MongoDB.

Flask serves:

/ — the live dashboard

/api/active — JSON API endpoint

The webpage auto-updates every 15 seconds with the latest data.

⚙️ Environment Variables
Variable	Description	Default
MONGO_URI	MongoDB connection string	mongodb://localhost:27017/
DB_NAME	Database name	yahoo_stocks
COLL_NAME	Collection name	active_stocks

You can set your own URI like this:

export MONGO_URI="mongodb://localhost:27017/"
🧰 Tech Stack
Flask 3.0 — lightweight web server

BeautifulSoup 4 — HTML parsing

Requests — HTTP requests

MongoDB + PyMongo — data storage

Bootstrap 5 — responsive UI

🐳 Optional: Run with Docker

docker build -t yahoo-dashboard .
docker run -p 5000:5000 yahoo-dashboard

⚠️ Notes
If Yahoo’s site structure changes, update the HTML selectors in fetchData().

For demo and educational use only.

Stop the app anytime with Ctrl + C.

MIT License

Copyright (c) 2025 Jose Valle

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
