import time
import pandas as pd
from src.scraper import get_stock
from src.valuation import implied_growth
from src.export_excel import export

R, TG = 0.12, 0.04          # discount rate and terminal growth (our assumptions)
SCRAPE = True               # False = reuse data/fundamentals.csv instead of scraping again

# 1. Scrape the 10 stocks in tickers.csv
if SCRAPE:
    tickers, rows = pd.read_csv("data/tickers.csv"), []
    for ticker, sector in zip(tickers["ticker"], tickers["sector"]):
        try:
            rows.append({**get_stock(ticker), "Sector": sector})
        except Exception as error:
            print("FAIL", ticker, error)
        time.sleep(2)                                          # be polite to the site
    pd.DataFrame(rows).to_csv("data/fundamentals.csv", index=False)

# 2. Reverse DCF: the growth each current price implies
df = pd.read_csv("data/fundamentals.csv")
df["Shares"] = df["Market Cap"] / df["Current Price"]
df["Actual"] = df["Compounded Profit Growth 5Y"] / 100          # growth the company delivered
df["Implied"] = [implied_growth(price, fcf, shares, R, TG) if fcf > 0 else None
                 for price, fcf, shares in zip(df["Current Price"], df["FCF avg (3Y)"], df["Shares"])]
df.loc[(df["Implied"] > 0.59) | (df["Implied"] < -0.19), "Implied"] = None     # search hit its limit

# 3. Rank by gap and export to Excel
df = df.sort_values("Implied", ascending=False, key=lambda s: s - df["Actual"]).reset_index(drop=True)
export(df, "output/valuation.xlsx", R, TG)
print(df[["Ticker", "Implied", "Actual"]].round(3).to_string(index=False))
