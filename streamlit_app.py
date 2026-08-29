import io
import time
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Indian Stock Scanner V4.4", page_icon="🇮🇳", layout="wide")

ROOT = Path(__file__).parent
NSE_FILE = ROOT / "nse_symbols.csv"
BSE_FILE = ROOT / "bse_symbols.csv"

# Official NSE source listed by NSE on its "Securities available for Trading" page.
NSE_OFFICIAL_URLS = [
    "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv",
    "https://archives.nseindia.com/content/equities/EQUITY_L.csv",
]
# A secondary public ticker list is used only if the exchange endpoint is unavailable.
NSE_FALLBACK_URL = "https://raw.githubusercontent.com/imanojkumar/NSE-India-All-Stocks-Tickers-Data/main/Ticker_List_NSE_India.csv"

SEED_NSE = [
    ("RELIANCE","Reliance Industries"),("TCS","Tata Consultancy Services"),("INFY","Infosys"),("HDFCBANK","HDFC Bank"),
    ("ICICIBANK","ICICI Bank"),("SBIN","State Bank of India"),("BHARTIARTL","Bharti Airtel"),("ITC","ITC"),
    ("LT","Larsen & Toubro"),("AXISBANK","Axis Bank"),("KOTAKBANK","Kotak Mahindra Bank"),("BAJFINANCE","Bajaj Finance"),
    ("BAJAJFINSV","Bajaj Finserv"),("MARUTI","Maruti Suzuki India"),("TITAN","Titan Company"),("SUNPHARMA","Sun Pharmaceutical Industries"),
    ("HINDUNILVR","Hindustan Unilever"),("ASIANPAINT","Asian Paints"),("M&M","Mahindra & Mahindra"),("TATASTEEL","Tata Steel"),
    ("TATAMOTORS","Tata Motors"),("NTPC","NTPC"),("POWERGRID","Power Grid Corporation of India"),("ONGC","Oil & Natural Gas Corporation"),
    ("COALINDIA","Coal India"),("WIPRO","Wipro"),("HCLTECH","HCL Technologies"),("TECHM","Tech Mahindra"),("ADANIENT","Adani Enterprises"),
    ("ADANIPORTS","Adani Ports and SEZ"),("ADANIGREEN","Adani Green Energy"),("ADANIPOWER","Adani Power"),("ATGL","Adani Total Gas"),
    ("BEL","Bharat Electronics"),("HAL","Hindustan Aeronautics"),("BHEL","Bharat Heavy Electricals"),("IRFC","Indian Railway Finance Corporation"),
    ("RVNL","Rail Vikas Nigam"),("IRCTC","Indian Railway Catering & Tourism"),("DLF","DLF"),("TRENT","Trent"),("ETERNAL","Eternal"),
    ("JIOFIN","Jio Financial Services"),("INDUSINDBK","IndusInd Bank"),("BANKBARODA","Bank of Baroda"),("PNB","Punjab National Bank"),
    ("CANBK","Canara Bank"),("UNIONBANK","Union Bank of India"),("IDFCFIRSTB","IDFC First Bank"),("FEDERALBNK","Federal Bank"),
    ("AUBANK","AU Small Finance Bank"),("IDBI","IDBI Bank"),("LICI","Life Insurance Corporation of India"),("SBILIFE","SBI Life Insurance"),
    ("HDFCLIFE","HDFC Life Insurance"),("ICICIPRULI","ICICI Prudential Life Insurance"),("ICICIGI","ICICI Lombard General Insurance"),
    ("HDFCAMC","HDFC Asset Management"),("MUTHOOTFIN","Muthoot Finance"),("MANAPPURAM","Manappuram Finance"),("CHOLAFIN","Cholamandalam Investment"),
    ("SHRIRAMFIN","Shriram Finance"),("BAJAJHLDNG","Bajaj Holdings & Investment"),("PFC","Power Finance Corporation"),("RECLTD","REC Limited"),
    ("IOC","Indian Oil Corporation"),("BPCL","Bharat Petroleum"),("GAIL","GAIL India"),("HINDPETRO","Hindustan Petroleum"),
    ("VEDL","Vedanta"),("HINDALCO","Hindalco Industries"),("JSWSTEEL","JSW Steel"),("JINDALSTEL","Jindal Steel & Power"),
    ("SAIL","Steel Authority of India"),("NMDC","NMDC"),("NATIONALUM","National Aluminium Company"),("GRASIM","Grasim Industries"),
    ("ULTRACEMCO","UltraTech Cement"),("AMBUJACEM","Ambuja Cements"),("ACC","ACC"),("SHREECEM","Shree Cement"),
    ("DABUR","Dabur India"),("MARICO","Marico"),("GODREJCP","Godrej Consumer Products"),("COLPAL","Colgate-Palmolive India"),
    ("BRITANNIA","Britannia Industries"),("NESTLEIND","Nestle India"),("TATACONSUM","Tata Consumer Products"),("PIDILITIND","Pidilite Industries"),
    ("DIVISLAB","Divi's Laboratories"),("DRREDDY","Dr Reddy's Laboratories"),("CIPLA","Cipla"),("LUPIN","Lupin"),
    ("AUROPHARMA","Aurobindo Pharma"),("ALKEM","Alkem Laboratories"),("TORNTPHARM","Torrent Pharmaceuticals"),("ZYDUSLIFE","Zydus Lifesciences"),
    ("BIOCON","Biocon"),("APOLLOHOSP","Apollo Hospitals Enterprise"),("MAXHEALTH","Max Healthcare Institute"),("FORTIS","Fortis Healthcare"),
    ("LTIM","LTIMindtree"),("MPHASIS","Mphasis"),("PERSISTENT","Persistent Systems"),("COFORGE","Coforge"),
    ("DIXON","Dixon Technologies"),("KPITTECH","KPIT Technologies"),("TATAELXSI","Tata Elxsi"),("CYIENT","Cyient"),
    ("SIEMENS","Siemens"),("ABB","ABB India"),("CUMMINSIND","Cummins India"),("CGPOWER","CG Power and Industrial Solutions"),
    ("POLYCAB","Polycab India"),("HAVELLS","Havells India"),("VOLTAS","Voltas"),("BLUESTARCO","Blue Star"),
    ("CROMPTON","Crompton Greaves Consumer Electricals"),("DIXON","Dixon Technologies"),("INDIGO","InterGlobe Aviation"),("EICHERMOT","Eicher Motors"),
    ("HEROMOTOCO","Hero MotoCorp"),("BAJAJ-AUTO","Bajaj Auto"),("TVSMOTOR","TVS Motor"),("MOTHERSON","Samvardhana Motherson International"),
    ("BOSCHLTD","Bosch"),("ASHOKLEY","Ashok Leyland"),("APOLLOTYRE","Apollo Tyres"),("MRF","MRF"),
    ("ZOMATO","Zomato"),("NYKAA","FSN E-Commerce Ventures"),("PAYTM","One97 Communications"),("DELHIVERY","Delhivery"),
    ("INDIAMART","IndiaMART InterMESH"),("POLICYBZR","PB Fintech"),("SWIGGY","Swiggy"),("NAUKRI","Info Edge India"),
    ("BSE","BSE"),("MCX","Multi Commodity Exchange of India"),("CDSL","Central Depository Services"),("KAYNES","Kaynes Technology India"),
    ("DIXON","Dixon Technologies"),("TITAGARH","Titagarh Rail Systems"),("MAZDOCK","Mazagon Dock Shipbuilders"),("COCHINSHIP","Cochin Shipyard"),
    ("GRSE","Garden Reach Shipbuilders & Engineers"),("BDL","Bharat Dynamics"),("ASTRAL","Astral"),("DEEPAKNTR","Deepak Nitrite"),
    ("SRF","SRF"),("PIIND","PI Industries"),("COROMANDEL","Coromandel International"),("UPL","UPL"),("ESCORTS","Escorts Kubota"),
    ("PRESTIGE","Prestige Estates Projects"),("OBEROIRLTY","Oberoi Realty"),("LODHA","Macrotech Developers"),("PHOENIXLTD","Phoenix Mills"),
    ("PAGEIND","Page Industries"),("JUBLFOOD","Jubilant FoodWorks"),("INDHOTEL","Indian Hotels Company"),("TATAPOWER","Tata Power"),
    ("TORNTPOWER","Torrent Power"),("NHPC","NHPC"),("SJVN","SJVN"),("IREDA","Indian Renewable Energy Development Agency"),
    ("HUDCO","Housing & Urban Development Corporation"),("NLCINDIA","NLC India"),("RITES","RITES"),("CONCOR","Container Corporation of India"),
    ("CESC","CESC"),("GMRINFRA","GMR Airports Infrastructure"),("MGL","Mahanagar Gas"),("IGL","Indraprastha Gas"),("PETRONET","Petronet LNG"),
    ("ATUL","Atul"),("AARTIIND","Aarti Industries"),("AARTIDRUGS","Aarti Drugs"),("DEEPAKFERT","Deepak Fertilisers and Petrochemicals"),
    ("CLEAN","Clean Science and Technology"),("FINEORG","Fine Organic Industries"),("NAVINFLUOR","Navin Fluorine International"),("SRF","SRF"),
    ("ENDURANCE","Endurance Technologies"),("MGL","Mahanagar Gas"),("KEI","KEI Industries"),("SUPREMEIND","Supreme Industries"),
    ("FINCABLES","Finolex Cables"),("THERMAX","Thermax"),("TIMKEN","Timken India"),("SKFINDIA","SKF India"),("SCHAEFFLER","Schaeffler India"),
    ("VGUARD","V-Guard Industries"),("BATAINDIA","Bata India"),("METROBRAND","Metro Brands"),("RELAXO","Relaxo Footwears"),
    ("SONACOMS","Sona BLW Precision Forgings"),("CRAFTSMAN","Craftsman Automation"),("UNO MINDA","UNO Minda"),("ZFCVINDIA","ZF Commercial Vehicle Control Systems India"),
]

# Normalize accidental seed typo/spacing.
SEED_NSE = [(s.replace(" ",""), n) for s,n in SEED_NSE]

@st.cache_data(ttl=21600, show_spinner=False)
def _read_url_csv(url):
    try:
        import requests
        r = requests.get(url, headers={"User-Agent":"Mozilla/5.0","Accept":"text/csv,*/*","Referer":"https://www.nseindia.com/"}, timeout=15)
        r.raise_for_status()
        return pd.read_csv(io.BytesIO(r.content))
    except Exception:
        return pd.DataFrame()

def _normalize_exchange(df, exchange):
    if df is None or df.empty:
        return pd.DataFrame(columns=["symbol","name","exchange"])
    d = df.copy()
    d.columns = [str(c).strip().upper() for c in d.columns]
    sym_col = next((c for c in ["SYMBOL","SYMBOLS","INSTRUMENT CODE","INSTRUMENT_CODE","TRADING SYMBOL","TRADING_SYMBOL"] if c in d.columns), None)
    name_col = next((c for c in ["NAME OF COMPANY","NAME_OF_COMPANY","COMPANY NAME","COMPANY_NAME","NAME","SCRIP NAME","SCRIP_NAME","CUSTOM SYMBOL"] if c in d.columns), None)
    if not sym_col:
        return pd.DataFrame(columns=["symbol","name","exchange"])
    out = pd.DataFrame({"symbol": d[sym_col].astype(str).str.strip()})
    out["name"] = d[name_col].astype(str).str.strip() if name_col else out["symbol"]
    out["exchange"] = exchange
    out = out.replace({"symbol":{"nan":"","None":""}})
    out = out[out.symbol.ne("")]
    # Exclude obvious non-equity instruments.
    bad = out.symbol.str.contains(r"^(FUT|OPT|GS|SDL|BOND)", case=False, regex=True, na=False)
    out = out[~bad]
    return out.drop_duplicates("symbol")

@st.cache_data(ttl=21600, show_spinner=False)
def load_universe():
    frames = []
    # Local files are always loaded first.
    for path, exch in [(NSE_FILE,"NSE"),(BSE_FILE,"BSE")]:
        if path.exists():
            try:
                d = pd.read_csv(path)
                n = _normalize_exchange(d, exch)
                if not n.empty: frames.append(n)
            except Exception:
                pass

    # NSE: official live list first, public fallback second.
    nse_live = pd.DataFrame()
    for url in NSE_OFFICIAL_URLS:
        nse_live = _normalize_exchange(_read_url_csv(url), "NSE")
        if len(nse_live) >= 500:
            break
    if len(nse_live) < 500:
        nse_fallback = _normalize_exchange(_read_url_csv(NSE_FALLBACK_URL), "NSE")
        if len(nse_fallback) > len(nse_live):
            nse_live = nse_fallback
    if not nse_live.empty:
        frames.append(nse_live)

    # BSE: try the maintained bseindia package if available; local CSV remains the fallback.
    try:
        from bseindia import all_listed_securities
        b = all_listed_securities(refresh=True)
        b = _normalize_exchange(b, "BSE")
        if len(b) >= 500:
            frames.append(b)
    except Exception:
        pass

    seed = pd.DataFrame(SEED_NSE, columns=["symbol","name"])
    seed["exchange"] = "NSE"
    frames.append(seed)

    u = pd.concat(frames, ignore_index=True)
    u["symbol"] = u.symbol.astype(str).str.strip().str.upper()
    u["name"] = u.name.astype(str).str.strip()
    u = u[(u.symbol!="") & (u.symbol!="NAN")]
    u = u.drop_duplicates(["exchange","symbol"])
    u["ticker"] = np.where(u.exchange.eq("NSE"), u.symbol+".NS", u.symbol+".BO")
    return u.sort_values(["exchange","symbol"]).reset_index(drop=True)

UNIVERSE = load_universe()

@st.cache_data(ttl=3600, show_spinner=False)
def resolve_remote_search(q):
    """Use Yahoo's search endpoint through yfinance as a last-resort resolver."""
    try:
        s = yf.Search(q, max_results=12)
        quotes = getattr(s, "quotes", []) or []
        rows=[]
        for item in quotes:
            symbol = str(item.get("symbol", ""))
            if not (symbol.endswith(".NS") or symbol.endswith(".BO")):
                continue
            base=symbol.rsplit(".",1)[0]
            exch="NSE" if symbol.endswith(".NS") else "BSE"
            name=item.get("longname") or item.get("shortname") or base
            rows.append({"symbol":base,"name":name,"exchange":exch,"ticker":symbol})
        return pd.DataFrame(rows)
    except Exception:
        return pd.DataFrame()

def clean_history(df):
    if df is None or df.empty: return pd.DataFrame()
    x=df.copy()
    if isinstance(x.columns,pd.MultiIndex): x.columns=x.columns.get_level_values(0)
    x.columns=[str(c).title() for c in x.columns]
    needed=["Open","High","Low","Close","Volume"]
    if not all(c in x.columns for c in needed): return pd.DataFrame()
    x=x[needed].copy()
    for c in needed: x[c]=pd.to_numeric(x[c],errors="coerce")
    return x.dropna(subset=["Close"]).sort_index()

def indicators(df):
    x=df.copy()
    x["EMA9"]=x.Close.ewm(span=9,adjust=False).mean(); x["EMA21"]=x.Close.ewm(span=21,adjust=False).mean()
    x["SMA20"]=x.Close.rolling(20).mean(); x["SMA50"]=x.Close.rolling(50).mean(); x["SMA200"]=x.Close.rolling(200).mean()
    std=x.Close.rolling(20).std(); x["BB_MID"]=x.SMA20; x["BB_UPPER"]=x.SMA20+2*std; x["BB_LOWER"]=x.SMA20-2*std
    delta=x.Close.diff(); gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False).mean(); loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()
    rs=gain/loss.replace(0,np.nan); x["RSI"]=100-(100/(1+rs))
    e12=x.Close.ewm(span=12,adjust=False).mean(); e26=x.Close.ewm(span=26,adjust=False).mean(); x["MACD"]=e12-e26; x["MACD_SIGNAL"]=x.MACD.ewm(span=9,adjust=False).mean(); x["MACD_HIST"]=x.MACD-x.MACD_SIGNAL
    tr=pd.concat([x.High-x.Low,(x.High-x.Close.shift()).abs(),(x.Low-x.Close.shift()).abs()],axis=1).max(axis=1); x["ATR"]=tr.rolling(14).mean(); x["VOL20"]=x.Volume.rolling(20).mean()
    return x

def score_stock(df):
    if len(df)<60: return None
    x=indicators(df); r=x.iloc[-1]; close=float(r.Close); score=0; reasons=[]
    tests=[("EMA9",8),("EMA21",10),("SMA50",10),("SMA200",8)]
    for c,p in tests:
        if pd.notna(r[c]) and close>r[c]: score+=p; reasons.append(f"above {c}")
    if pd.notna(r.RSI):
        if 50<=r.RSI<=68: score+=10; reasons.append("healthy RSI")
        elif 45<=r.RSI<50: score+=5; reasons.append("improving RSI")
        elif r.RSI>75: score-=5; reasons.append("RSI overbought")
    if pd.notna(r.MACD) and pd.notna(r.MACD_SIGNAL) and r.MACD>r.MACD_SIGNAL: score+=10; reasons.append("MACD positive")
    vr=float(r.Volume/r.VOL20) if pd.notna(r.VOL20) and r.VOL20 else np.nan
    if pd.notna(vr):
        if vr>=1.5: score+=15; reasons.append(f"volume {vr:.1f}x")
        elif vr>=1.1: score+=8; reasons.append(f"volume {vr:.1f}x")
    ret1m=(close/x.Close.iloc[-22]-1)*100 if len(x)>=23 else np.nan; ret3m=(close/x.Close.iloc[-63]-1)*100 if len(x)>=64 else np.nan
    if pd.notna(ret1m):
        if ret1m>=8: score+=8; reasons.append("strong 1M momentum")
        elif ret1m>0: score+=4; reasons.append("positive 1M momentum")
    if pd.notna(ret3m) and ret3m>0: score+=5; reasons.append("positive 3M momentum")
    high20=x.High.rolling(20).max().iloc[-2] if len(x)>=22 else np.nan
    if pd.notna(high20) and close>=high20*0.98: score+=10; reasons.append("near 20D breakout")
    score=float(np.clip(score,0,100)); signal="STRONG BUY" if score>=75 else "BUY" if score>=60 else "WATCH" if score>=45 else "AVOID"
    atr=float(r.ATR) if pd.notna(r.ATR) else close*.03
    return dict(price=close,score=score,signal=signal,rsi=float(r.RSI) if pd.notna(r.RSI) else np.nan,volume_ratio=vr,ret1m=ret1m,ret3m=ret3m,atr=atr,stop_loss=close-1.5*atr,target1=close+2*atr,target2=close+3.5*atr,reasons=" • ".join(reasons))

@st.cache_data(ttl=900, show_spinner=False)
def download_history(tickers, period="1y"):
    tickers=list(dict.fromkeys(tickers)); result={}
    if not tickers: return result
    try:
        raw=yf.download(tickers=tickers,period=period,interval="1d",group_by="ticker",auto_adjust=False,progress=False,threads=True)
    except Exception: return result
    if len(tickers)==1:
        d=clean_history(raw)
        if not d.empty: result[tickers[0]]=d
        return result
    for t in tickers:
        try:
            d=clean_history(raw[t]);
            if not d.empty: result[t]=d
        except Exception: pass
    return result

@st.cache_data(ttl=900, show_spinner=False)
def scan_tickers(tickers):
    histories=download_history(tuple(tickers),"1y"); rows=[]
    for t,d in histories.items():
        s=score_stock(d)
        if s: rows.append({"ticker":t,**s})
    return pd.DataFrame(rows), histories

def chart_for(df,title,days=180):
    x=indicators(df).tail(days)
    fig=make_subplots(rows=5,cols=1,shared_xaxes=True,vertical_spacing=.02,row_heights=[.43,.15,.14,.14,.14],subplot_titles=("Candles + Trend + Bollinger","Volume","RSI","MACD","ATR"))
    fig.add_trace(go.Candlestick(x=x.index,open=x.Open,high=x.High,low=x.Low,close=x.Close,name="Price"),row=1,col=1)
    for c in ["EMA9","EMA21","SMA50","SMA200"]: fig.add_trace(go.Scatter(x=x.index,y=x[c],name=c,mode="lines"),row=1,col=1)
    fig.add_trace(go.Scatter(x=x.index,y=x.BB_UPPER,name="BB Upper",mode="lines",line=dict(dash="dot")),row=1,col=1); fig.add_trace(go.Scatter(x=x.index,y=x.BB_LOWER,name="BB Lower",mode="lines",line=dict(dash="dot")),row=1,col=1)
    fig.add_trace(go.Bar(x=x.index,y=x.Volume,name="Volume"),row=2,col=1); fig.add_trace(go.Scatter(x=x.index,y=x.VOL20,name="Vol Avg20"),row=2,col=1)
    fig.add_trace(go.Scatter(x=x.index,y=x.RSI,name="RSI14"),row=3,col=1); [fig.add_hline(y=l,row=3,col=1,line_dash="dot") for l in [30,50,70]]
    fig.add_trace(go.Scatter(x=x.index,y=x.MACD,name="MACD"),row=4,col=1); fig.add_trace(go.Scatter(x=x.index,y=x.MACD_SIGNAL,name="Signal"),row=4,col=1); fig.add_trace(go.Bar(x=x.index,y=x.MACD_HIST,name="Histogram"),row=4,col=1)
    fig.add_trace(go.Scatter(x=x.index,y=x.ATR,name="ATR14"),row=5,col=1)
    fig.update_layout(height=1050,title=title,xaxis_rangeslider_visible=False,margin=dict(l=20,r=20,t=70,b=20),legend=dict(orientation="h"),hovermode="x unified")
    fig.update_yaxes(row=3,col=1,range=[0,100]); return fig

st.title("🇮🇳 Indian Stock Scanner V4.4")
st.caption("EOD / latest completed trading session • NSE/BSE universe loader • Technical + momentum + breakout + ATR risk • Yahoo Finance data is delayed/historical, not exchange real-time.")

with st.sidebar:
    st.header("⚙️ Scanner Settings")
    st.metric("Universe loaded", f"{len(UNIVERSE):,}")
    ex=st.multiselect("Exchange",["NSE","BSE"],default=["NSE","BSE"])
    available=UNIVERSE[UNIVERSE.exchange.isin(ex)].copy()
    max_allowed=max(10,len(available)); choices=[50,100,250,500,1000,1500,2000]
    choices=[x for x in choices if x<=max_allowed] or [max_allowed]
    default=500 if 500 in choices else choices[-1]
    scan_n=st.select_slider("Stocks to scan",options=choices,value=default)
    batch=st.select_slider("Batch size",options=[50,100,200,300],value=100)
    if st.button("🗑️ Clear cache",use_container_width=True): st.cache_data.clear(); st.rerun()
    st.info("The universe is refreshed from exchange/public symbol sources when available. Scanning thousands of Yahoo tickers may take several batches and can be rate-limited.")

st.subheader("🔎 Search & Analyze Stock")
q=st.text_input("Search NSE/BSE symbol or company name",placeholder="RELIANCE, TCS, PRICOL, BSE, HDFC BANK...")
search_results=pd.DataFrame()
if q.strip():
    qq=q.strip()
    mask=UNIVERSE.symbol.str.contains(qq,case=False,na=False)|UNIVERSE.name.str.contains(qq,case=False,na=False)
    search_results=UNIVERSE[mask].head(30)
    if search_results.empty:
        search_results=resolve_remote_search(qq)
    if search_results.empty:
        st.warning("No stock found. Try the exact NSE/BSE symbol, e.g. RELIANCE or PRICOL.")
    else:
        labels=[f"{r.symbol} • {r.exchange} • {r.name}" for _,r in search_results.iterrows()]
        pick=st.selectbox("Select matching stock",labels)
        picked=search_results.iloc[labels.index(pick)]
        if st.button("📈 Analyze selected stock",use_container_width=True):
            with st.spinner(f"Downloading {picked.symbol} history..."):
                h=download_history((picked.ticker,),"1y").get(picked.ticker)
            if h is None or h.empty: st.error("Yahoo Finance did not return usable history for this ticker.")
            else:
                s=score_stock(h)
                if s:
                    st.success(f"{picked.symbol} • {picked.exchange} • {s['signal']} • score {s['score']:.0f}/100")
                    st.write(f"**Why:** {s['reasons'] or 'No strong technical condition triggered.'}")
                    st.plotly_chart(chart_for(h,f"{picked.symbol} • Intensive Technical Chart"),use_container_width=True)

if "scan_df" not in st.session_state: st.session_state.scan_df=pd.DataFrame()
if "histories" not in st.session_state: st.session_state.histories={}

c1,c2,c3=st.columns([1,1,2])
with c1: run=st.button("🔄 RUN EOD SCAN",type="primary",use_container_width=True)
with c2: latest=st.button("📅 Latest completed session",use_container_width=True)
with c3: st.caption("Search works independently of the ranked scan. Use it to analyze a stock even if it was not included in the latest scan.")

if latest: st.info("The scanner uses the latest completed daily bar available from Yahoo Finance.")

if run:
    subset=available.head(int(scan_n)).copy(); all_rows=[]; all_hist={}; batches=[subset.iloc[i:i+batch] for i in range(0,len(subset),batch)]
    prog=st.progress(0)
    status=st.empty()
    for i,b in enumerate(batches):
        status.write(f"Scanning batch {i+1}/{len(batches)} • {len(b)} stocks")
        dfres,hist=scan_tickers(b.ticker.tolist())
        if not dfres.empty: all_rows.append(dfres); all_hist.update(hist)
        prog.progress((i+1)/len(batches)); time.sleep(.1)
    status.empty(); prog.empty()
    if all_rows:
        result=pd.concat(all_rows,ignore_index=True); meta=subset.set_index("ticker")[["symbol","exchange","name"]]; result=result.join(meta,on="ticker"); result=result.sort_values(["score","volume_ratio"],ascending=False).reset_index(drop=True)
        st.session_state.scan_df=result; st.session_state.histories=all_hist
        st.success(f"Scan completed: {len(result):,} stocks returned usable Yahoo history out of {len(subset):,} selected.")
    else: st.error("No usable market data returned. Yahoo may be rate-limiting requests; reduce batch size and retry.")

result=st.session_state.scan_df
if not result.empty:
    a,b,c,d=st.columns(4); a.metric("Usable stocks",len(result)); b.metric("Strong Buy",int((result.signal=="STRONG BUY").sum())); c.metric("BUY",int((result.signal=="BUY").sum())); d.metric("Top score",f"{result.score.max():.0f}/100")
    st.subheader("🔥 Ranked Opportunity Dashboard")
    display=result[["symbol","exchange","price","score","signal","rsi","volume_ratio","ret1m","ret3m","stop_loss","target1","target2","reasons"]].copy(); display.columns=["Stock","Exch","Price","Score","Signal","RSI","Vol ×","1M %","3M %","Stop Loss","Target 1","Target 2","Why"]
    for col in ["Price","Stop Loss","Target 1","Target 2"]: display[col]=display[col].round(2)
    for col in ["RSI","Vol ×","1M %","3M %"]: display[col]=display[col].round(2)
    st.dataframe(display.head(200),use_container_width=True,hide_index=True)
    st.subheader("📌 Stock Analysis")
    opts=[f"{r.symbol} • {r.exchange}" for _,r in result.iterrows()]; sel=st.selectbox("Select scanned stock",opts)
    idx=opts.index(sel); row=result.iloc[idx]; hist=st.session_state.histories.get(row.ticker)
    if hist is not None and not hist.empty:
        m1,m2,m3,m4=st.columns(4); m1.metric("Signal",row.signal); m2.metric("Score",f"{row.score:.0f}/100"); m3.metric("RSI",f"{row.rsi:.1f}"); m4.metric("Volume",f"{row.volume_ratio:.2f}×")
        st.write(f"**Why:** {row.reasons}")
        r1,r2,r3,r4=st.columns(4); r1.metric("Price",f"₹{row.price:,.2f}"); r2.metric("Stop Loss",f"₹{row.stop_loss:,.2f}"); r3.metric("Target 1",f"₹{row.target1:,.2f}"); r4.metric("Target 2",f"₹{row.target2:,.2f}")
        days=st.select_slider("Chart period",options=[60,120,180,252],value=180); st.plotly_chart(chart_for(hist,f"{row.symbol} • {row.exchange} • Intensive Technical Chart",days),use_container_width=True)

st.divider(); st.caption("⚠️ Screening/analysis only, not investment advice. Verify current prices, liquidity, corporate actions and exchange status before trading.")
