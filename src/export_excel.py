import pandas as pd
from src.valuation import dcf_value, label


def export(df, path, rate, terminal):
    # Reverse DCF verdict
    df["Gap"] = df["Implied"] - df["Actual"]
    df["Verdict"] = [label(gap) if pd.notna(gap) else "Not meaningful" for gap in df["Gap"]]

    # Normal DCF: value per share if the company keeps its own 5Y profit growth (max 15%)
    growth = df["Actual"].clip(upper=0.15)
    df["DCF value"] = [dcf_value(g, fcf, shares, rate, terminal)
                       for g, fcf, shares in zip(growth, df["FCF avg (3Y)"], df["Shares"])]
    df["Margin of safety"] = (df["DCF value"] - df["Current Price"]) / df["DCF value"]

    # Two sheets: a short summary and everything we scraped
    summary = df[["Ticker", "Sector", "Current Price", "DCF value", "Margin of safety",
                  "Implied", "Actual", "Gap", "Verdict"]]
    with pd.ExcelWriter(path) as writer:
        summary.to_excel(writer, sheet_name="Summary", index=False)
        df.to_excel(writer, sheet_name="Data", index=False)
