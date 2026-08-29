"""Refresh NSE/BSE universe files.

NSE: official NSE equity CSV first, then a public fallback list.
BSE: uses the bseindia package's full active security master when available.
The script never overwrites a good local file with an empty/failed result.
"""
from pathlib import Path
import io
import pandas as pd
import requests

ROOT=Path(__file__).parent
NSE_OUT=ROOT/"nse_symbols.csv"
BSE_OUT=ROOT/"bse_symbols.csv"
NSE_URLS=[
 "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv",
 "https://archives.nseindia.com/content/equities/EQUITY_L.csv",
]
NSE_FALLBACK="https://raw.githubusercontent.com/imanojkumar/NSE-India-All-Stocks-Tickers-Data/main/Ticker_List_NSE_India.csv"

def normalize(df, exchange):
    df=df.copy(); df.columns=[str(c).strip().upper() for c in df.columns]
    sym=next((c for c in ["SYMBOL","INSTRUMENT CODE","TRADING SYMBOL","TRADING_SYMBOL"] if c in df.columns),None)
    name=next((c for c in ["NAME OF COMPANY","COMPANY NAME","NAME","SCRIP NAME","CUSTOM SYMBOL"] if c in df.columns),None)
    if not sym: return pd.DataFrame()
    out=pd.DataFrame({"symbol":df[sym].astype(str).str.strip()})
    out["name"]=df[name].astype(str).str.strip() if name else out.symbol
    out["exchange"]=exchange
    out=out[(out.symbol!="")&(out.symbol.str.lower()!="nan")].drop_duplicates("symbol")
    return out

def get(url):
    r=requests.get(url,headers={"User-Agent":"Mozilla/5.0","Accept":"text/csv,*/*","Referer":"https://www.nseindia.com/"},timeout=25); r.raise_for_status(); return pd.read_csv(io.BytesIO(r.content))

def update_nse():
    best=pd.DataFrame()
    for u in NSE_URLS+[NSE_FALLBACK]:
        try:
            d=normalize(get(u),"NSE")
            if len(d)>len(best): best=d
            if len(best)>=500: break
        except Exception as e: print("NSE source failed",u,e)
    if len(best)<100: raise RuntimeError("NSE universe download failed")
    best.to_csv(NSE_OUT,index=False); print("NSE symbols:",len(best))

def update_bse():
    try:
        from bseindia import all_listed_securities
        d=normalize(all_listed_securities(refresh=True),"BSE")
        if len(d)<100: raise RuntimeError("BSE master returned too few securities")
        d.to_csv(BSE_OUT,index=False); print("BSE symbols:",len(d))
    except Exception as e:
        print("BSE update failed; existing bse_symbols.csv retained:",e)

if __name__=="__main__":
    update_nse(); update_bse()
