import re
import requests
import pandas as pd
from bs4 import BeautifulSoup

URL = "https://www.screener.in/company/{}/consolidated/"   # {} is filled with the ticker


def number(text):
    cleaned = re.sub(r"[^\d.\-]", "", text)
    return float(cleaned)


def get_stock(ticker):
    # 1. Download the page and parse the HTML
    page = requests.get(URL.format(ticker), headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(page.text, "html.parser")

    stock = {"Ticker": ticker}

    # 2. Top ratios box: each <li> has a name (e.g. "ROE") and a value (e.g. "51.8 %")
    for li in soup.select("#top-ratios li"):
        name = li.select_one(".name").get_text(strip=True)
        value = li.select_one(".value").get_text()
        if "/" in value:          # skip "High / Low", it holds two numbers
            continue
        stock[name] = number(value)

    # 3. Cash flow table: find the "Free Cash Flow" row
    for row in soup.select("#cash-flow tbody tr"):
        if row.td.get_text(strip=True).startswith("Free Cash Flow"):
            cells = row.select("td")[-3:]                       # last 3 years
            fcf = [number(cell.get_text()) for cell in cells]
            stock["FCF avg (3Y)"] = sum(fcf) / len(fcf)     # average

    # 4. Growth cards under the P&L table: keep each card's 5-year value
    for card in soup.select("#profit-loss .ranges-table"):
        cells = [c.get_text(strip=True) for c in card.select("th, td")]
        value = cells[cells.index("5 Years:") + 1]
        stock[cells[0] + " 5Y"] = number(value) if any(ch.isdigit() for ch in value) else None   # some cards are blank

    return stock


if __name__ == "__main__":
    stock = get_stock("TCS")
    pd.DataFrame([stock]).to_csv("data/TCS_test.csv", index=False)
    print(stock)
