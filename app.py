import json
import os
import sqlite3
import io
from datetime import datetime, date
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
from plotly.subplots import make_subplots

st.set_page_config(page_title="TradeNova", page_icon="📈", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{color-scheme:light;--bg:#f5f7fb;--line:#e5eaf1;--ink:#172536;--muted:#718096;--green:#159b72;--red:#d94b5b}select,option{color-scheme:light!important}
html,body,.stApp,[class*="css"],button,input,textarea,select{font-family:Inter,sans-serif!important}
html,body,.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--bg)!important;color:var(--ink)!important}
.stApp{background:var(--bg)!important;color:var(--ink)!important}header[data-testid="stHeader"]{background:rgba(245,247,251,.96)!important}
footer,.stAppDeployButton{display:none!important}.block-container{max-width:1580px;padding:1.35rem 2rem 3rem}
h1,h2,h3,h4,[data-testid="stMarkdownContainer"] p{color:var(--ink)}h2{font-size:1.3rem!important;font-weight:700!important;letter-spacing:-.03em}
p,label,.stCaption,[data-testid="stWidgetLabel"]{color:var(--muted)!important}hr{border-color:var(--line)!important}
.hero{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:22px 26px;margin:0 0 18px;background:#fff!important;border:1px solid var(--line);border-radius:15px;box-shadow:0 5px 18px rgba(25,45,75,.045);animation:tn-rise .75s cubic-bezier(.2,.7,.2,1) both}
.hero .brand-lockup{display:flex;align-items:center;gap:13px}.hero .brand-mark{display:grid;place-items:center;width:46px;height:46px;border-radius:13px;color:#fff;font-size:1.25rem;font-weight:800;background:linear-gradient(135deg,#16a779,#087b58);box-shadow:0 5px 13px rgba(21,155,114,.2)}
.hero .brand-copy{text-align:left}.hero .logo{margin:0;color:#172536!important;font-size:1.65rem;font-weight:800;letter-spacing:-1.2px;line-height:1.1}.hero .logo span{color:#159b72!important}.hero .tagline{margin:5px 0 0;color:#718096!important;font-size:.78rem}
.hero .hero-meta{text-align:right;color:#718096!important;font-size:.73rem}.hero .hero-meta strong{display:block;color:#26384c!important;font-size:.76rem;margin-bottom:4px}.hero .live-dot{display:inline-block;width:7px;height:7px;margin-right:7px;border-radius:50%;background:#159b72;box-shadow:0 0 0 4px rgba(21,155,114,.12);animation:tn-pulse 1.8s infinite}
.pulse{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 18px}.card,div[data-testid="stMetric"]{min-width:0;background:#fff!important;color:var(--ink)!important;border:1px solid var(--line);border-radius:12px;padding:14px 16px;box-shadow:0 2px 8px rgba(25,45,75,.025);animation:tn-rise .65s ease both}
.card:nth-child(2){animation-delay:.07s}.card:nth-child(3){animation-delay:.13s}.card:nth-child(4){animation-delay:.19s}.card:hover{border-color:#b9dacc;transform:translateY(-2px);transition:transform .2s,border-color .2s}
.card .n{color:#7b899a!important;font-size:.66rem;letter-spacing:.1em;font-weight:700;text-transform:uppercase}.card .p{margin-top:7px;color:#172536!important;font-size:1.24rem;font-weight:750;letter-spacing:-.03em}
.up{color:var(--green)!important;font-weight:700;font-size:.82rem}.down{color:var(--red)!important;font-weight:700;font-size:.82rem}
div[data-testid="stMetric"]{padding:13px 16px}div[data-testid="stMetricLabel"],div[data-testid="stMetricLabel"] *{color:#748397!important;font-size:.75rem}div[data-testid="stMetricValue"],div[data-testid="stMetricValue"] *{color:#172536!important;font-weight:750}
section[data-testid="stSidebar"],section[data-testid="stSidebar"]>div{background:#fff!important;color:#172536!important;border-right:1px solid var(--line)}section[data-testid="stSidebar"] h2,section[data-testid="stSidebar"] h3{color:#172536!important}section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] label{color:#637287!important}
.stTabs [data-baseweb="tab-list"]{gap:3px;padding:5px;background:#fff!important;border:1px solid var(--line);border-radius:11px;flex-wrap:nowrap;overflow-x:auto}.stTabs [data-baseweb="tab"]{min-height:38px;padding:7px 11px;border-radius:7px;color:#637287!important;font-size:.76rem;font-weight:600;white-space:nowrap}.stTabs [data-baseweb="tab"] p{color:inherit!important}.stTabs [aria-selected="true"]{background:#e8f7f1!important;color:#087b58!important}.stTabs [aria-selected="true"] p{color:#087b58!important;font-weight:750}.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
div[data-baseweb="input"],div[data-baseweb="select"]>div,div[data-baseweb="textarea"],div[data-baseweb="base-input"]{background:#fff!important;border:1px solid #dce3eb!important;border-radius:8px!important;color:#172536!important;box-shadow:none!important}
div[data-baseweb="input"] input,div[data-baseweb="base-input"] input,div[data-baseweb="textarea"] textarea,input,textarea{background:#fff!important;color:#172536!important;-webkit-text-fill-color:#172536!important}
div[data-baseweb="select"] *,[data-baseweb="popover"],[role="listbox"],[role="option"]{color:#172536!important}div[data-baseweb="select"]>div{background:#fff!important}
input::placeholder,textarea::placeholder{color:#91a0b2!important;-webkit-text-fill-color:#91a0b2!important}
.stButton>button,.stLinkButton>a{min-height:38px;border-radius:8px;font-weight:650;border:1px solid #dce3eb!important;background:#fff!important;color:#26384c!important}.stButton>button:hover,.stLinkButton>a:hover{border-color:#159b72!important;color:#087b58!important}.stButton>button[kind="primary"]{background:#159b72!important;color:#fff!important;border:1px solid #159b72!important}
details[data-testid="stExpander"]{border:1px solid var(--line);border-radius:10px;background:#fff!important;color:#172536!important}details[data-testid="stExpander"] summary,details[data-testid="stExpander"] summary p{font-weight:650;color:#26384c!important}
div[data-testid="stDataFrame"],div[data-testid="stTable"]{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff!important}div[data-testid="stPlotlyChart"]{padding:7px;border:1px solid var(--line);border-radius:11px;background:#fff!important}
.mcp-panel{background:#fff!important;border:1px solid var(--line);border-radius:12px;padding:15px 17px;margin:8px 0 12px}.mcp-panel-title{font-size:.92rem;font-weight:700;color:#172536!important;margin-bottom:4px}.mcp-help{font-size:.76rem;color:#718096!important}
@keyframes tn-rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}@keyframes tn-pulse{0%,100%{box-shadow:0 0 0 4px rgba(21,155,114,.12)}50%{box-shadow:0 0 0 7px rgba(21,155,114,.04)}}
@media(max-width:1100px){.pulse{grid-template-columns:repeat(2,minmax(0,1fr))}.block-container{padding-left:1.1rem;padding-right:1.1rem}}@media(max-width:650px){.hero{align-items:flex-start;padding:16px}.hero .hero-meta{display:none}.hero .logo{font-size:1.35rem}.hero .tagline{font-size:.7rem}.pulse{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.card{padding:11px}.card .p{font-size:1rem}}@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}

/* Force light appearance in every Streamlit surface and portal menu */
[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stMainBlockContainer"],
[data-testid="stSidebar"],[data-testid="stSidebar"]>div,
[data-testid="stVerticalBlock"],[data-testid="stHorizontalBlock"]{background-color:#f5f7fb!important;color:#172536!important}
[data-testid="stSidebar"],[data-testid="stSidebar"]>div{background:#fff!important}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"],[role="listbox"],
[role="option"],[data-baseweb="select"] ul{background:#fff!important;color:#172536!important}
[role="option"]:hover,[role="option"][aria-selected="true"]{background:#e8f7f1!important;color:#087b58!important}
[data-baseweb="select"] svg{fill:#526477!important}
[data-testid="stTextArea"] textarea,[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,[data-testid="stDateInput"] input{
 background:#fff!important;color:#172536!important;-webkit-text-fill-color:#172536!important
}
[data-testid="stSlider"] [role="slider"]{background:#159b72!important}
[data-testid="stExpander"],[data-testid="stExpander"] details,
[data-testid="stAlert"],[data-testid="stForm"]{background:#fff!important;color:#172536!important}
[data-testid="stExpander"] *,[data-testid="stAlert"] *{color:inherit}
[data-testid="stDataFrame"],[data-testid="stTable"]{background:#fff!important;color:#172536!important}
[data-testid="stMarkdownContainer"] pre,[data-testid="stCode"] pre{
 background:#f7f9fc!important;color:#26384c!important;border:1px solid #e5eaf1!important
}
[data-testid="stMarkdownContainer"] code{background:#eef3f7!important;color:#245b4c!important}
[data-testid="stPlotlyChart"]{background:#fff!important}
.tn-intro{position:fixed;inset:0;z-index:999999;background:linear-gradient(135deg,#f9fffc 0%,#edf8f3 48%,#fff 100%);
 display:flex;align-items:center;justify-content:center;flex-direction:column;gap:15px;
 animation:tn-intro-out .75s ease 2.25s forwards;pointer-events:none}
.tn-intro-orbit{width:90px;height:90px;border-radius:27px;display:grid;place-items:center;position:relative;
 background:linear-gradient(145deg,#17b985,#087a58);box-shadow:0 16px 45px rgba(21,155,114,.22);
 animation:tn-logo-pop .85s cubic-bezier(.2,.85,.25,1.25) both}
.tn-intro-orbit:before{content:"";position:absolute;inset:-11px;border:2px solid rgba(21,155,114,.25);
 border-radius:33px;animation:tn-orbit 1.5s ease-in-out infinite}
.tn-intro-mark{font:800 43px/1 Inter, sans-serif;color:#fff;letter-spacing:-5px;transform:translateY(-1px)}
.tn-intro-word{font:800 31px/1 Inter,sans-serif;letter-spacing:-1.5px;color:#172536;
 animation:tn-word-reveal .7s ease .35s both}
.tn-intro-word span{color:#159b72}
.tn-intro-sub{font:600 10px/1.4 Inter,sans-serif;letter-spacing:3px;color:#718096;
 animation:tn-word-reveal .7s ease .55s both}
.tn-intro-track{width:150px;height:3px;border-radius:9px;background:#dceee6;overflow:hidden;margin-top:5px}
.tn-intro-track:after{content:"";display:block;width:45%;height:100%;border-radius:9px;background:#159b72;
 animation:tn-load 1.45s ease-in-out both}
@keyframes tn-logo-pop{0%{opacity:0;transform:scale(.55) rotate(-18deg)}65%{opacity:1;transform:scale(1.08) rotate(4deg)}100%{transform:scale(1) rotate(0)}}
@keyframes tn-orbit{0%,100%{transform:scale(.96);opacity:.45}50%{transform:scale(1.08);opacity:1}}
@keyframes tn-word-reveal{from{opacity:0;transform:translateY(12px);letter-spacing:2px}to{opacity:1;transform:translateY(0);letter-spacing:-1.5px}}
@keyframes tn-load{from{transform:translateX(-110%)}to{transform:translateX(340%)}}
@keyframes tn-intro-out{to{opacity:0;visibility:hidden}}

</style>""", unsafe_allow_html=True)
if not st.session_state.get("_tradenova_intro_seen", False):
    st.markdown(
        '<div class="tn-intro">'
        '<div class="tn-intro-orbit"><div class="tn-intro-mark">T↗</div></div>'
        '<div class="tn-intro-word">Trade<span>Nova</span></div>'
        '<div class="tn-intro-sub">INVEST · TRADE · GROW</div>'
        '<div class="tn-intro-track"></div>'
        '</div>',
        unsafe_allow_html=True
    )
    st.session_state["_tradenova_intro_seen"] = True

st.markdown(
    '<div class="hero">'
    '<div class="brand-lockup"><div class="brand-mark">T↗</div>'
    '<div class="brand-copy"><div class="logo">Trade<span>Nova</span></div>'
    '<p class="tagline">Invest smarter · Track markets · Research with clarity</p></div></div>'
    '<div class="hero-meta"><strong><span class="live-dot"></span>MARKET WORKSPACE</strong>'
    'A clearer view of the markets</div></div>',
    unsafe_allow_html=True
)

STORE = "tracker_data.json"


def secret(k):
    try:
        return str(st.secrets[k])
    except Exception:
        return os.getenv(k, "")


FINNHUB = secret("FINNHUB_API_KEY")  # optional: free real-time US quotes
GIST_ID, GH_TOKEN = secret("GIST_ID"), secret("GITHUB_TOKEN")
GIST_FILE = "tracker_data.json"
GH_HEADERS = {"Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/vnd.github+json"}
DEFAULT_DATA = {"watchlist": ["RELIANCE.NS", "TCS.NS", "BTC-USD", "EURUSD=X"], "alerts": []}

FOREX = ("EURUSD=X,GBPUSD=X,USDJPY=X,USDINR=X,AUDUSD=X,NZDUSD=X,USDCAD=X,USDCHF=X,EURGBP=X,EURJPY=X,"
         "GBPJPY=X,EURINR=X,GBPINR=X,JPYINR=X,AUDINR=X,CADINR=X,USDCNY=X,USDSGD=X,USDHKD=X,USDAED=X,"
         "USDSAR=X,USDZAR=X,USDTRY=X,USDMXN=X,USDBRL=X,USDRUB=X,USDKRW=X,USDTHB=X,USDMYR=X,USDIDR=X,"
         "USDPKR=X,USDBDT=X,USDLKR=X,USDNPR=X,EURCHF=X,EURAUD=X,EURCAD=X,GBPAUD=X,AUDJPY=X,CHFJPY=X")
CRYPTO = ("BTC-USD,ETH-USD,BNB-USD,XRP-USD,SOL-USD,ADA-USD,DOGE-USD,TRX-USD,DOT-USD,LTC-USD,AVAX-USD,"
          "LINK-USD,SHIB-USD,BCH-USD,XLM-USD,ATOM-USD,UNI7083-USD,ETC-USD,NEAR-USD,APT21794-USD,"
          "BTC-INR,ETH-INR,USDT-USD,USDC-USD,TON11419-USD")

PRESETS = {
    "US large caps": "AAPL,MSFT,NVDA,GOOGL,AMZN,META,TSLA,AVGO,NFLX,AMD,JPM,V,WMT,XOM,LLY",
    "India (NSE)": "RELIANCE.NS,TCS.NS,INFY.NS,HDFCBANK.NS,ICICIBANK.NS,SBIN.NS,ITC.NS,LT.NS,BHARTIARTL.NS,TATAMOTORS.NS",
    "Forex (40 pairs)": FOREX,
    "Crypto (25 coins)": CRYPTO,
    "Custom": "",
}


def light_dataframe(*args, **kwargs):
    """Render dataframes compatibly across Streamlit versions."""
    # Do not pass the optional `theme` parameter: older Streamlit Cloud
    # versions reject it. The light appearance is handled by the app CSS.
    kwargs.pop("theme", None)
    return st.dataframe(*args, **kwargs)


# ---------- Saved data (watchlist + alerts) ----------
def load():
    try:
        if GIST_ID and GH_TOKEN:
            r = requests.get(f"https://api.github.com/gists/{GIST_ID}", headers=GH_HEADERS, timeout=8).json()
            return {**DEFAULT_DATA, **json.loads(r["files"][GIST_FILE]["content"])}
        if os.path.exists(STORE):
            return {**DEFAULT_DATA, **json.load(open(STORE))}
    except Exception:
        pass
    return dict(DEFAULT_DATA)


def save():
    d = st.session_state.data
    try:
        if GIST_ID and GH_TOKEN:
            requests.patch(f"https://api.github.com/gists/{GIST_ID}", headers=GH_HEADERS, timeout=8,
                           json={"files": {GIST_FILE: {"content": json.dumps(d)}}})
        else:
            json.dump(d, open(STORE, "w"))
    except Exception:
        pass


data = st.session_state.setdefault("data", load())

# ---------- Sidebar ----------
st.sidebar.header("Settings")
_presets = list(PRESETS)
_saved = data.get("preset") if data.get("preset") in _presets else _presets[0]
preset = st.sidebar.selectbox("Stock universe", _presets, index=_presets.index(_saved))
raw = st.sidebar.text_area("Tickers (comma separated)", data.get("custom", "") if preset == "Custom" else PRESETS[preset],
                           help="Indian stocks need .NS, e.g. TCS.NS")
if preset != data.get("preset") or (preset == "Custom" and raw != data.get("custom", "")):
    data["preset"] = preset
    if preset == "Custom":
        data["custom"] = raw
    save()
universe = [t.strip().upper() for t in raw.split(",") if t.strip()]

wl_raw = st.sidebar.text_area("⭐ My watchlist", ", ".join(data["watchlist"]))
wl = [t.strip().upper() for t in wl_raw.split(",") if t.strip()]
if wl != data["watchlist"]:
    data["watchlist"] = wl
    save()

refresh = st.sidebar.selectbox("Live refresh", ["5s", "10s", "30s", "60s", "Off"], index=1)
run_every = None if refresh == "Off" else refresh
period = st.sidebar.selectbox("Performance period", ["5d", "1mo", "3mo", "6mo", "1y", "5y"], index=2)
top_n = st.sidebar.slider("Show top N", 3, 20, 10)
if GIST_ID and GH_TOKEN:
    st.sidebar.success("💾 Saving permanently")
else:
    st.sidebar.warning("⚠️ Temporary saving: data resets when the app restarts. Add GIST_ID and GITHUB_TOKEN in Secrets.")
st.sidebar.caption("Real-time US quotes: set FINNHUB_API_KEY (free at finnhub.io). Otherwise Yahoo data may lag.")


# ---------- Data helpers ----------
def quote(t):
    try:
        if FINNHUB:
            r = requests.get("https://finnhub.io/api/v1/quote", params={"symbol": t, "token": FINNHUB}, timeout=5).json()
            if r.get("c"):
                return dict(Price=r["c"], Prev=r["pc"], High=r["h"], Low=r["l"])
        f = yf.Ticker(t).fast_info

        def g(k):
            try:
                return f[k]
            except Exception:
                return None

        price = g("last_price")
        return dict(Price=price, Prev=g("previous_close") or price,
                    High=g("day_high") or price, Low=g("day_low") or price)
    except Exception:
        return None


@st.cache_data(ttl=5)
def quotes(tickers):
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(quote, tickers))
    return {t: r for t, r in zip(tickers, res) if r}


@st.cache_data(ttl=300)
def get_closes(tickers, period):
    df = yf.download(list(tickers), period=period, auto_adjust=True, progress=False)["Close"]
    return df.to_frame(tickers[0]) if isinstance(df, pd.Series) else df


@st.cache_data(ttl=300)
def get_history(t, period="1y"):
    return yf.Ticker(t).history(period=period, auto_adjust=True)


@st.cache_data(ttl=3600)
def get_info(t):
    return yf.Ticker(t).info


@st.cache_data(ttl=300)
def get_news(t):
    return yf.Ticker(t).news or []


def add_indicators(df):
    df = df.copy()
    df["SMA20"] = df["Close"].rolling(20).mean()
    df["SMA50"] = df["Close"].rolling(50).mean()
    d = df["Close"].diff()
    gain = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    loss = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    df["RSI"] = 100 - 100 / (1 + gain / loss)
    df["MACD"] = df["Close"].ewm(span=12, adjust=False).mean() - df["Close"].ewm(span=26, adjust=False).mean()
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    return df


@st.cache_data(ttl=3600)
def snapshot(tickers):
    def one(t):
        try:
            h = get_history(t, "6mo")
            d = add_indicators(h)
            return dict(
                Ticker=t,
                Price=round(h.Close.iloc[-1], 2),
                PE=get_info(t).get("trailingPE"),
                RSI=round(d.RSI.iloc[-1], 1),
                Return3m=round((h.Close.iloc[-1] / h.Close.iloc[-63] - 1) * 100, 1),
                AboveSMA50=bool(d.Close.iloc[-1] > d.SMA50.iloc[-1]),
            )
        except Exception:
            return None

    with ThreadPoolExecutor(8) as ex:
        return pd.DataFrame([r for r in ex.map(one, tickers) if r])


INDICES = {"NIFTY 50": "^NSEI", "SENSEX": "^BSESN", "S&P 500": "^GSPC", "NASDAQ": "^IXIC",
           "GOLD": "GC=F", "USD/INR": "INR=X", "BITCOIN": "BTC-USD", "EUR/USD": "EURUSD=X"}


@st.fragment(run_every=run_every)
def pulse():
    q = quotes(tuple(INDICES.values()))
    html = '<div class="pulse">'
    for name, sym in INDICES.items():
        r = q.get(sym)
        if not r or not r["Price"]:
            continue
        chg = (r["Price"] / r["Prev"] - 1) * 100
        cls, arrow = ("up", "▲") if chg >= 0 else ("down", "▼")
        html += (f'<div class="card"><div class="n">{name}</div><div class="p">{r["Price"]:,.2f}</div>'
                 f'<div class="{cls}">{arrow} {abs(chg):.2f}%</div></div>')
    st.markdown(html + "</div>", unsafe_allow_html=True)


st.markdown('<div style="margin:2px 0 9px;color:#91a5ba;font-size:.68rem;font-weight:700;letter-spacing:.15em">GLOBAL MARKET SNAPSHOT</div>', unsafe_allow_html=True)
pulse()

try:
    from streamlit_searchbox import st_searchbox
except ImportError:
    st_searchbox = None


@st.cache_data(ttl=300)
def search_symbols(q):
    """Yahoo Finance name search -> [(label, symbol)]."""
    try:
        r = requests.get("https://query2.finance.yahoo.com/v1/finance/search",
                         params={"q": q, "quotesCount": 8, "newsCount": 0},
                         headers={"User-Agent": "Mozilla/5.0"}, timeout=6).json()
        return [(f"{x.get('shortname') or x.get('longname') or x['symbol']} · {x['symbol']} · {x.get('exchDisp', '')}",
                 x["symbol"]) for x in r.get("quotes", []) if x.get("symbol")]
    except Exception:
        return []


def suggest(term):
    return search_symbols(term.strip()) if term and term.strip() else []


with st.expander("➕ Add a stock by name", expanded=False):
    if st_searchbox:
        picked = st_searchbox(suggest, key="stock_search", placeholder="Type a company name, e.g. Piramal, Tata, Bitcoin")
    else:
        _q = st.text_input("Type a company name and press Enter", key="stock_q")
        _res = suggest(_q)
        picked = dict(_res)[st.selectbox("Suggestions", [l for l, _ in _res])] if _res else None
    if picked:
        if picked in data["watchlist"]:
            st.caption(f"{picked} is already in your watchlist.")
        elif st.button(f"Add {picked} to my watchlist", type="primary"):
            data["watchlist"].append(picked)
            save()
            st.rerun()

tabs = st.tabs(["⚡ Live", "🏆 Top", "🔎 Screener", "📊 Technical", "💰 Fundamentals", "📰 News", "🐋 Big Money", "📉 Pro Charts", "🔗 TradingCharts", "💸 Money Flow", "🇮🇳 NSE MCP", "🚀 Top 20 Screen", "🏛️ IPO Intelligence"])

# ---------- Live watchlist + alerts ----------
with tabs[0]:
    with st.expander("🔔 Price alerts"):
        c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
        at = c1.text_input("Ticker").upper()
        ad = c2.selectbox("When price is", ["above", "below"])
        ap = c3.number_input("Price", min_value=0.0, step=1.0)
        if c4.button("Add") and at and ap:
            data["alerts"].append({"t": at, "dir": ad, "price": ap})
            save()
        for i, a in enumerate(data["alerts"]):
            x, y = st.columns([6, 1])
            x.write(f"{a['t']} {a['dir']} {float(a['price']):,.2f}")
            if y.button("✖", key=f"del{i}"):
                data["alerts"].pop(i)
                save()
                st.rerun()

    @st.fragment(run_every=run_every)
    def live():
        need = list(dict.fromkeys(data["watchlist"] + [a["t"] for a in data["alerts"]]))
        q = quotes(tuple(need))
        rows = []
        for t in data["watchlist"]:
            if t in q:
                r = q[t]
                chg = (r["Price"] / r["Prev"] - 1) * 100
                rows.append({"Ticker": t, "Price": round(r["Price"], 2), "Change %": round(chg, 2),
                             "Day high": round(r["High"], 2), "Day low": round(r["Low"], 2)})
        if rows:
            df = pd.DataFrame(rows).set_index("Ticker")
            light_dataframe(df.style.format({"Price": "{:,.2f}", "Day high": "{:,.2f}", "Day low": "{:,.2f}", "Change %": "{:+.2f}%"}).map(
                             lambda v: "color:#159b72" if v > 0 else "color:#d94b5b", subset=["Change %"]),
                         use_container_width=True)
        for a in data["alerts"]:
            p = q.get(a["t"], {}).get("Price")
            if p and ((a["dir"] == "above" and p >= a["price"]) or (a["dir"] == "below" and p <= a["price"])):
                st.error(f"🔔 {a['t']} is {a['dir']} {float(a['price']):,.2f} (now {p:,.2f})")
        st.caption(f"Updated {pd.Timestamp.now():%H:%M:%S}" + (" · real-time via Finnhub" if FINNHUB else ""))

    live()

# ---------- Top performers ----------
with tabs[1]:
    if len(universe) < 2:
        st.info("Add at least 2 tickers in the sidebar.")
    else:
        closes = get_closes(tuple(universe), period).dropna(how="all")
        ret = ((closes.iloc[-1] / closes.bfill().iloc[0] - 1) * 100).dropna().sort_values(ascending=False)
        top = ret.head(top_n)
        fig = go.Figure(go.Bar(x=top.index, y=top.values, marker_color="#00C986"))
        fig.update_layout(title=f"Top {len(top)} performers ({period})", yaxis_title="% return", height=400)
        st.plotly_chart(fig, use_container_width=True)
        light_dataframe(pd.DataFrame({"Return %": ret.round(2), "Last price": closes.iloc[-1].round(2)}).dropna(),
                     use_container_width=True)

# ---------- Screener ----------
with tabs[2]:
    st.caption("Filters apply to the stock universe in the sidebar (first 40 tickers).")
    c1, c2, c3 = st.columns(3)
    max_pe = c1.slider("Max P/E", 5, 100, 40)
    rsi_rng = c2.slider("RSI range", 0, 100, (0, 70))
    min_ret = c3.slider("Min 3-month return %", -50, 100, 0)
    above = st.checkbox("Price above 50-day average", value=True)
    if st.button("Run screener"):
        snap = snapshot(tuple(universe[:40]))
        f = snap[(snap.PE.fillna(1e9) <= max_pe) & snap.RSI.between(*rsi_rng) & (snap.Return3m >= min_ret)]
        if above:
            f = f[f.AboveSMA50]
        light_dataframe(f.sort_values("Return3m", ascending=False).set_index("Ticker"), use_container_width=True)

# ---------- Technical ----------
with tabs[3]:
    t = st.selectbox("Stock", data["watchlist"] + universe, key="tech")
    hist = get_history(t)
    if hist.empty:
        st.warning("No data found.")
    else:
        d = add_indicators(hist)
        fig = make_subplots(rows=3, cols=1, shared_xaxes=True, row_heights=[0.55, 0.2, 0.25], vertical_spacing=0.03)
        fig.add_trace(go.Candlestick(x=d.index, open=d.Open, high=d.High, low=d.Low, close=d.Close, name="Price"), 1, 1)
        fig.add_trace(go.Scatter(x=d.index, y=d.SMA20, name="SMA20"), 1, 1)
        fig.add_trace(go.Scatter(x=d.index, y=d.SMA50, name="SMA50"), 1, 1)
        fig.add_trace(go.Scatter(x=d.index, y=d.RSI, name="RSI"), 2, 1)
        fig.add_hline(y=70, line_dash="dot", row=2, col=1)
        fig.add_hline(y=30, line_dash="dot", row=2, col=1)
        fig.add_trace(go.Scatter(x=d.index, y=d.MACD, name="MACD"), 3, 1)
        fig.add_trace(go.Scatter(x=d.index, y=d.Signal, name="Signal"), 3, 1)
        fig.update_layout(height=750, xaxis_rangeslider_visible=False)
        st.plotly_chart(fig, use_container_width=True)
        last = d.iloc[-1]
        c1, c2, c3 = st.columns(3)
        c1.metric("RSI (14)", f"{last.RSI:.1f}", "Overbought" if last.RSI > 70 else "Oversold" if last.RSI < 30 else "Neutral")
        c2.metric("Trend (SMA20 vs 50)", "Bullish" if last.SMA20 > last.SMA50 else "Bearish")
        c3.metric("MACD", "Bullish" if last.MACD > last.Signal else "Bearish")

# ---------- Fundamentals ----------
with tabs[4]:
    t = st.selectbox("Stock", data["watchlist"] + universe, key="fund")
    info = get_info(t)
    fields = {"Name": "shortName", "Sector": "sector", "Market cap": "marketCap", "P/E (trailing)": "trailingPE",
              "P/E (forward)": "forwardPE", "P/B": "priceToBook", "EPS": "trailingEps", "Dividend yield": "dividendYield",
              "ROE": "returnOnEquity", "Profit margin": "profitMargins", "Revenue growth": "revenueGrowth",
              "Debt/Equity": "debtToEquity", "52w high": "fiftyTwoWeekHigh", "52w low": "fiftyTwoWeekLow"}
    st.table(pd.DataFrame([(k, str(info.get(v, "N/A"))) for k, v in fields.items()], columns=["Metric", "Value"]).set_index("Metric"))
    if info.get("longBusinessSummary"):
        st.caption(info["longBusinessSummary"])

# ---------- News ----------
with tabs[5]:
    t = st.selectbox("Stock", data["watchlist"] + universe, key="news")
    items = get_news(t)
    if not items:
        st.info("No news found.")
    for n in items[:10]:
        c = n.get("content", n)
        url = (c.get("canonicalUrl") or {}).get("url") or c.get("link", "")
        src = (c.get("provider") or {}).get("displayName") or c.get("publisher", "")
        st.markdown(f"**[{c.get('title', 'Untitled')}]({url})**  \n{src}")

# ---------- Big money ----------
@st.cache_data(ttl=60)
def volume_surge(tickers):
    df = yf.download(list(tickers), period="3mo", auto_adjust=True, progress=False)
    vol, close = df["Volume"], df["Close"]
    if isinstance(vol, pd.Series):
        vol, close = vol.to_frame(tickers[0]), close.to_frame(tickers[0])
    rows = []
    for t in vol.columns:
        v, c = vol[t].dropna(), close[t].dropna()
        if len(v) < 22 or len(c) < 2:
            continue
        rel = v.iloc[-1] / v.iloc[-21:-1].mean()
        chg = (c.iloc[-1] / c.iloc[-2] - 1) * 100
        sig = "-"
        if rel >= 1.5 and chg > 0:
            sig = "🟢 Possible buying"
        elif rel >= 1.5 and chg < 0:
            sig = "🔴 Possible selling"
        rows.append({"Ticker": t, "Volume vs 20-day avg (x)": round(rel, 2),
                     "Price change %": round(chg, 2), "Price": round(c.iloc[-1], 2), "Signal": sig})
    return pd.DataFrame(rows)


with tabs[6]:
    st.subheader("1. Unusual volume (updates every minute)")
    st.caption("Big institutions leave footprints as heavy volume. 1.5x or more on a rising price can mean buying. "
               "This is a proxy, not confirmed institutional orders. Intraday volume is partial, so ratios grow during the day.")

    @st.fragment(run_every="60s")
    def surge():
        sv = volume_surge(tuple((data["watchlist"] + universe)[:40]))
        if sv.empty:
            st.info("No data yet.")
        else:
            light_dataframe(sv.sort_values("Volume vs 20-day avg (x)", ascending=False).set_index("Ticker"),
                         use_container_width=True)
        st.caption(f"Updated {pd.Timestamp.now():%H:%M:%S}")

    surge()

    st.subheader("2. Who owns it (latest filings)")
    t = st.selectbox("Stock", data["watchlist"] + universe, key="big")
    tk = yf.Ticker(t)
    for title, attr in [("Major holders", "major_holders"),
                        ("Top institutional holders", "institutional_holders"),
                        ("Insider transactions", "insider_transactions")]:
        st.markdown(f"**{title}**")
        try:
            x = getattr(tk, attr)
        except Exception:
            x = None
        if x is not None and len(x):
            light_dataframe(x, use_container_width=True)
        else:
            st.caption("Not available for this stock.")

    st.subheader("3. Daily big-money reports (India)")
    st.caption("Official NSE data: bulk/block deals and FII/DII net buying are published after market close.")
    c1, c2 = st.columns(2)
    c1.link_button("NSE bulk & block deals", "https://www.nseindia.com/report-detail/display-bulk-and-block-deals")
    c2.link_button("NSE FII / DII activity", "https://www.nseindia.com/reports/fii-dii")

# ---------- Pro charts ----------
PERIOD = {"1m": "1d", "5m": "5d", "15m": "1mo", "1h": "3mo", "1d": "1y", "1wk": "5y"}


@st.cache_data(ttl=5)
def chart_data(t, interval):
    return yf.Ticker(t).history(period=PERIOD[interval], interval=interval, auto_adjust=False)


def pro_chart(t, interval, height):
    d = chart_data(t, interval)
    if d.empty:
        return None
    d = add_indicators(d)
    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.02, row_heights=[0.5, 0.14, 0.17, 0.19])
    fig.add_trace(go.Candlestick(x=d.index, open=d.Open, high=d.High, low=d.Low, close=d.Close, name=t,
                                 increasing_line_color="#00C986", decreasing_line_color="#E5484D"), 1, 1)
    fig.add_trace(go.Scatter(x=d.index, y=d.SMA20, name="SMA20", line=dict(width=1)), 1, 1)
    fig.add_trace(go.Scatter(x=d.index, y=d.SMA50, name="SMA50", line=dict(width=1)), 1, 1)
    if d["Volume"].sum() > 0:
        cols = ["#00C986" if c >= o else "#E5484D" for o, c in zip(d.Open, d.Close)]
        fig.add_trace(go.Bar(x=d.index, y=d.Volume, marker_color=cols, name="Volume"), 2, 1)
    fig.add_trace(go.Scatter(x=d.index, y=d.RSI, name="RSI", line=dict(width=1)), 3, 1)
    fig.add_hline(y=70, line_dash="dot", row=3, col=1)
    fig.add_hline(y=30, line_dash="dot", row=3, col=1)
    fig.add_trace(go.Bar(x=d.index, y=d.MACD - d.Signal, name="Hist", marker_color="#64748b"), 4, 1)
    fig.add_trace(go.Scatter(x=d.index, y=d.MACD, name="MACD", line=dict(width=1)), 4, 1)
    fig.add_trace(go.Scatter(x=d.index, y=d.Signal, name="Signal", line=dict(width=1)), 4, 1)
    fig.update_layout(template="plotly_white", height=height, xaxis_rangeslider_visible=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified",
                      margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=1.04))
    return fig


with tabs[7]:
    opts = list(dict.fromkeys(data["watchlist"] + universe + list(INDICES.values())))
    k1, k2, k3, k4 = st.columns([3, 1, 1, 1])
    pick = k1.selectbox("Symbol (stocks, forex, crypto)", opts, key="pc")
    typed = k1.text_input("Or type any symbol", placeholder="e.g. SBIN.NS, GBPUSD=X, SOL-USD").strip().upper()
    sym = typed or pick
    interval = k2.selectbox("Interval", list(PERIOD), index=4)
    height = k3.slider("Height", 500, 1100, 850, 50)
    live = k4.toggle("Live", value=True)

    @st.fragment(run_every="5s" if live else None)
    def show_chart():
        q = quotes((sym,)).get(sym)
        if q and q["Price"]:
            chg = (q["Price"] / q["Prev"] - 1) * 100
            st.metric(sym, f"{q['Price']:,.2f}", f"{chg:+.2f}%")
        fig = pro_chart(sym, interval, height)
        if fig is None:
            st.warning("No data for this symbol or interval. Indian stocks need .NS, forex needs =X, crypto needs -USD.")
        else:
            st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Updated {pd.Timestamp.now():%H:%M:%S}")

    show_chart()

with tabs[8]:
    st.link_button("🔗 Open TradingCharts (tradingcharts.co)", "https://tradingcharts.co", use_container_width=True)
    st.caption("The box below tries to show the site inside this page. If it stays blank, the site does not allow "
               "embedding, so use the button above.")
    components.iframe("https://tradingcharts.co", height=800, scrolling=True)

st.caption("Not financial advice. Free data can be delayed or inaccurate.")


# ---------- Money Flow analyser ----------
def money(x, inr):
    s = "-" if x < 0 else ""
    x = abs(x)
    if inr:
        return f"{s}₹{x / 1e7:,.2f} Cr" if x >= 1e7 else f"{s}₹{x / 1e5:,.2f} L" if x >= 1e5 else f"{s}₹{x:,.0f}"
    return f"{s}{x / 1e9:,.2f}B" if x >= 1e9 else f"{s}{x / 1e6:,.2f}M" if x >= 1e6 else f"{s}{x:,.0f}"


@st.cache_data(ttl=30)
def intraday(tk):
    for per, itv in (("1d", "1m"), ("5d", "5m")):
        try:
            d = yf.download(tk, period=per, interval=itv, auto_adjust=True, progress=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d.dropna()
            if len(d) >= 20:
                return d
        except Exception:
            pass
    return pd.DataFrame()


def flow_stats(d):
    tp = (d.High + d.Low + d.Close) / 3
    raw = tp * d.Volume
    sign = tp.diff().apply(lambda v: 1 if v > 0 else (-1 if v < 0 else 0))
    flow = raw * sign
    m_in, m_out = float(raw[sign > 0].sum()), float(raw[sign < 0].sum())
    rng = d.High - d.Low
    mfm = ((2 * d.Close - d.Low - d.High) / rng.where(rng != 0)).fillna(0)
    n = min(20, len(d))
    vsum = float(d.Volume.tail(n).sum())
    cmf = float((mfm * d.Volume).tail(n).sum() / vsum) if vsum else 0.0
    pos, neg = raw.where(sign > 0, 0).rolling(14).sum(), raw.where(sign < 0, 0).rolling(14).sum()
    mfi = float(100 - 100 / (1 + pos.iloc[-1] / neg.iloc[-1])) if neg.iloc[-1] else 100.0
    buy = m_in / (m_in + m_out) * 100 if (m_in + m_out) else 50.0
    if buy >= 60 and cmf > 0.05:
        verdict = "🟢 Buyers in control"
    elif buy <= 40 and cmf < -0.05:
        verdict = "🔴 Sellers in control"
    else:
        verdict = "⚪ Balanced"
    return dict(flow=flow, m_in=m_in, m_out=m_out, buy=buy, cmf=cmf, mfi=mfi, verdict=verdict)


with tabs[9]:
    st.subheader("Real-time money flow")
    st.caption("Estimated from live price and volume: each candle counts as money coming IN if the price rose and OUT if it fell. "
               "It shows the direction of money, not who is trading. Actual FII/DII and bulk deals are in the Big Money tab, published after market close.")
    mf_t = st.selectbox("Stock", data["watchlist"] + universe, key="mf")

    @st.fragment(run_every="30s")
    def money_flow(tk):
        d = intraday(tk)
        if d.empty or float(d.Volume.sum()) == 0:
            st.info("No intraday volume data for this instrument right now (common for forex, or when the market is closed).")
            return
        s = flow_stats(d)
        inr = tk.endswith((".NS", ".BO"))
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Money in", money(s["m_in"], inr))
        k2.metric("Money out", money(s["m_out"], inr))
        k3.metric("Net flow", money(s["m_in"] - s["m_out"], inr))
        k4.metric("Buy pressure", f"{s['buy']:.0f}%")
        st.markdown(f"### {s['verdict']}")
        st.caption(f"Chaikin Money Flow {s['cmf']:+.2f} (above 0 = accumulation) · Money Flow Index {s['mfi']:.0f} "
                   "(above 80 overbought, below 20 oversold)")
        fig = go.Figure(go.Scatter(x=d.index, y=s["flow"].cumsum(), fill="tozeroy", line_color="#00C986", name="Net flow"))
        fig.update_layout(template="plotly_white", height=300, margin=dict(l=0, r=0, t=10, b=0),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", title="Cumulative net money flow")
        st.plotly_chart(fig, use_container_width=True)
        big = d[d.Volume > 3 * d.Volume.median()].tail(5)
        if len(big):
            st.markdown("**Heavy-volume bursts (3x normal)**")
            light_dataframe(pd.DataFrame({"Time": big.index.strftime("%d %b %H:%M"), "Price": big.Close.round(2).values,
                                       "Volume": big.Volume.astype(int).values,
                                       "Move": ["🟢 Up" if c >= o else "🔴 Down" for o, c in zip(big.Open, big.Close)]}),
                         use_container_width=True, hide_index=True)
        st.caption(f"Updated {pd.Timestamp.now():%H:%M:%S}")

    money_flow(mf_t)

    st.subheader("Watchlist scan")
    rows = []
    for tk in data["watchlist"][:15]:
        d = intraday(tk)
        if d.empty or float(d.Volume.sum()) == 0:
            continue
        s = flow_stats(d)
        rows.append({"Ticker": tk, "Buy pressure %": round(s["buy"]), "CMF": round(s["cmf"], 2), "MFI": round(s["mfi"]),
                     "Net flow": money(s["m_in"] - s["m_out"], tk.endswith((".NS", ".BO"))), "Signal": s["verdict"]})
    if rows:
        light_dataframe(pd.DataFrame(rows).set_index("Ticker"), use_container_width=True)
    else:
        st.caption("No watchlist stocks with volume data right now.")


# ---------- NSE MCP (official NSE data servers) ----------
NSE_SERVERS = {"Bhavcopy (end-of-day prices)": "https://mcp.nseindia.in/bhavcopy/cm/mcp",
               "Market data": "https://mcp.nseindia.in/cmmkt/mcp"}
NSE_TOKEN, ANTHROPIC_KEY = secret("NSE_MCP_TOKEN"), secret("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = secret("ANTHROPIC_MODEL") or "claude-sonnet-5-5"


def mcp_call(url, tool=None, args=None):
    """List tools (tool=None) or call one tool on an MCP server. Works with old and new `mcp` versions."""
    import asyncio
    from contextlib import AsyncExitStack
    from mcp import ClientSession
    headers = {"Authorization": f"Bearer {NSE_TOKEN}"} if NSE_TOKEN else None

    async def run():
        async with AsyncExitStack() as stack:
            try:  # older mcp versions
                from mcp.client.streamable_http import streamablehttp_client
                conn = await stack.enter_async_context(streamablehttp_client(url, headers=headers))
            except ImportError:  # newer mcp versions renamed it
                from mcp.client.streamable_http import streamable_http_client
                if headers:
                    import httpx
                    http = await stack.enter_async_context(httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=30))
                    conn = await stack.enter_async_context(streamable_http_client(url, http_client=http))
                else:
                    conn = await stack.enter_async_context(streamable_http_client(url))
            s = await stack.enter_async_context(ClientSession(conn[0], conn[1]))
            await s.initialize()
            if tool is None:
                return (await s.list_tools()).tools
            res = await s.call_tool(tool, args or {})
            return "\n".join(c.text for c in res.content if getattr(c, "text", None))
    return asyncio.run(run())


def render_mcp_result(payload):
    """Render NSE responses as readable tables and compact metadata."""
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except (TypeError, json.JSONDecodeError):
            st.info(payload)
            return

    def show_table(rows, title=None):
        if not rows:
            return
        frame = pd.json_normalize(rows, sep=" · ")
        if title:
            st.markdown(f"**{title}**")
        formats = {}
        for col in frame.columns:
            if pd.api.types.is_float_dtype(frame[col]):
                formats[col] = lambda v: f"{v:,.2f}" if pd.notna(v) else "—"
            elif pd.api.types.is_integer_dtype(frame[col]):
                formats[col] = lambda v: f"{v:,}" if pd.notna(v) else "—"
        light_dataframe(frame.style.format(formats) if formats else frame,
                     use_container_width=True, hide_index=True)

    if isinstance(payload, list):
        if payload and all(isinstance(x, dict) for x in payload):
            show_table(payload, "Market data")
        else:
            st.write(payload)
        return
    if isinstance(payload, dict):
        tables, scalars, nested = [], [], []
        for key, value in payload.items():
            if isinstance(value, list) and value and all(isinstance(x, dict) for x in value):
                tables.append((key, value))
            elif isinstance(value, (str, int, float, bool)) or value is None:
                scalars.append((key.replace("_", " ").title(), f"{value:,.2f}" if isinstance(value, float) else value))
            elif isinstance(value, (dict, list)):
                nested.append((key, value))
        if scalars:
            light_dataframe(pd.DataFrame(scalars, columns=["Details", "Value"]),
                         use_container_width=True, hide_index=True)
        for key, rows in tables:
            show_table(rows, key.replace("_", " ").title())
        for key, value in nested:
            with st.expander(key.replace("_", " ").title()):
                if isinstance(value, list) and value and all(isinstance(x, dict) for x in value):
                    show_table(value)
                elif isinstance(value, dict):
                    light_dataframe(pd.DataFrame(
                        [{"Field": k.replace("_", " ").title(),
                          "Value": (f"{v:,.2f}" if isinstance(v, float) else v) if not isinstance(v, (dict, list)) else "Structured details available"}
                         for k, v in value.items()]), use_container_width=True, hide_index=True)
                else:
                    st.write(value)
        if not scalars and not tables and not nested:
            st.caption("The NSE tool returned an empty response.")
        return
    st.write(payload)


@st.cache_data(ttl=600)
def mcp_tools(url):
    return [(x.name, x.description or "", getattr(x, "inputSchema", None) or getattr(x, "input_schema", None) or {})
            for x in mcp_call(url)]


def ask_nse(question):
    """Natural-language question: Claude picks NSE tools, we call them, Claude explains."""
    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
    tools, route = [], {}
    for url in NSE_SERVERS.values():
        try:
            found = mcp_tools(url)
        except Exception:
            continue
        for name, desc, schema in found:
            key = (("bhav" if "bhavcopy" in url else "mkt") + "__" + name)[:64]
            route[key] = (url, name)
            tools.append({"name": key, "description": (desc or name)[:600], "input_schema": schema})
    if not tools:
        return "Could not reach the NSE MCP servers right now."
    system = ("You answer questions about Indian stocks using the NSE tools provided. Always quote the data date. "
              "Data is end-of-day unless a tool says otherwise. Never promise returns or give buy/sell orders; "
              "this is educational information. Keep answers short and clear.")
    msgs = [{"role": "user", "content": question}]
    for _ in range(8):
        r = client.messages.create(model=ANTHROPIC_MODEL, max_tokens=1500, system=system, tools=tools, messages=msgs)
        msgs.append({"role": "assistant", "content": r.content})
        calls = [b for b in r.content if b.type == "tool_use"]
        if not calls:
            return "".join(b.text for b in r.content if b.type == "text")
        results = []
        for b in calls:
            url, name = route[b.name]
            try:
                out = mcp_call(url, name, b.input)
            except Exception as e:
                out = f"Error: {e}"
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": str(out)[:8000]})
        msgs.append({"role": "user", "content": results})
    return "That needed too many steps. Please ask a narrower question."


EXAMPLE = {"date": pd.Timestamp.now().strftime("%Y-%m-%d"), "toDate": pd.Timestamp.now().strftime("%Y-%m-%d"),
           "fromDate": (pd.Timestamp.now() - pd.Timedelta(days=365)).strftime("%Y-%m-%d"),
           "symbol": "TCS", "symbols": ["TCS", "INFY"], "indexName": "Nifty 50",
           "indexNames": ["Nifty 50", "Nifty Midcap 100"], "n": 10, "limit": 10, "topN": 10, "sortBy": "volume",
           "days": 30, "months": 6}


def example_args(schema):
    """Working sample inputs for an MCP tool, based on its schema."""
    props = schema.get("properties", {}) if isinstance(schema, dict) else {}
    out = {}
    for k, v in props.items():
        typ = v.get("type")
        if k in EXAMPLE:
            out[k] = EXAMPLE[k]
        elif "default" in v:
            out[k] = v["default"]
        elif v.get("enum"):
            out[k] = v["enum"][0]
        elif typ in ("integer", "number"):
            out[k] = v.get("minimum", 10)
        elif typ == "array":
            out[k] = []
        elif typ == "boolean":
            out[k] = False
        else:
            out[k] = ""
    return out


with tabs[10]:
    st.subheader("Ask NSE data")
    if ANTHROPIC_KEY:
        q = st.text_input("Ask anything about NSE stocks", key="nse_q",
                          placeholder="e.g. Compare TCS and INFY over 6 months, or how volatile is TATASTEEL?")
        if st.button("Ask", type="primary", key="nse_ask") and q.strip():
            with st.spinner("Asking NSE tools..."):
                try:
                    st.markdown(ask_nse(q.strip()))
                except Exception as e:
                    st.error(f"Could not answer: {e}")
    else:
        st.info("To ask questions in plain English, add ANTHROPIC_API_KEY in Secrets (this uses paid API credits). "
                "The free tool explorer below works without it.")
    st.markdown("---")
    st.subheader("NSE tool explorer (free)")
    srv = st.selectbox("Server", list(NSE_SERVERS), key="nse_srv")
    try:
        tl = mcp_tools(NSE_SERVERS[srv])
    except Exception as e:
        tl = []
        st.error(f"Could not connect to this NSE server: {e}")
    if tl:
        names = [n for n, _, _ in tl]
        tool = st.selectbox("Tool", names, key="nse_tool")
        _, desc, schema = tl[names.index(tool)]
        st.caption(desc.split("SEBI Disclaimer")[0][:500])
        props = (schema or {}).get("properties", {}) if isinstance(schema, dict) else {}
        example = example_args(schema)
        if props:
            with st.expander("What each input means"):
                for k, v in props.items():
                    st.markdown(f"**{k}**: {v.get('description', v.get('type', ''))}")
        st.markdown('<div class="mcp-panel"><div class="mcp-panel-title">Tool parameters</div>'
                    '<div class="mcp-help">Complete the fields below. TradeNova prepares the request automatically.</div></div>',
                    unsafe_allow_html=True)
        args = {}
        with st.form(key=f"nse_form_{srv}_{tool}"):
            if props:
                cols = st.columns(2)
                for idx, (key, spec) in enumerate(props.items()):
                    spec = spec if isinstance(spec, dict) else {}
                    kind = spec.get("type", "string")
                    default = example.get(key, spec.get("default"))
                    label = key.replace("_", " ").title()
                    help_text = spec.get("description", "")
                    col = cols[idx % 2]
                    if spec.get("enum"):
                        choices = spec["enum"]
                        selected = default if default in choices else choices[0]
                        args[key] = col.selectbox(label, choices, index=choices.index(selected), help=help_text,
                                                  key=f"nse_field_{srv}_{tool}_{key}")
                    elif kind == "boolean":
                        args[key] = col.checkbox(label, value=bool(default), help=help_text,
                                                 key=f"nse_field_{srv}_{tool}_{key}")
                    elif kind == "integer":
                        try: value = int(default) if default is not None else 0
                        except (TypeError, ValueError): value = 0
                        args[key] = col.number_input(label, value=value, step=1, format="%d", help=help_text,
                                                     key=f"nse_field_{srv}_{tool}_{key}")
                    elif kind == "number":
                        try: value = float(default) if default is not None else 0.0
                        except (TypeError, ValueError): value = 0.0
                        args[key] = col.number_input(label, value=value, help=help_text,
                                                     key=f"nse_field_{srv}_{tool}_{key}")
                    elif kind == "array":
                        value = ", ".join(map(str, default)) if isinstance(default, list) else str(default or "")
                        raw = col.text_input(label, value=value, help=help_text or "Separate values with commas.",
                                             key=f"nse_field_{srv}_{tool}_{key}")
                        args[key] = [item.strip() for item in raw.split(",") if item.strip()]
                    elif kind == "object":
                        value = json.dumps(default or {}, ensure_ascii=False)
                        raw = col.text_area(label, value=value, height=90, help=help_text,
                                            key=f"nse_field_{srv}_{tool}_{key}")
                        try: args[key] = json.loads(raw or "{}")
                        except json.JSONDecodeError: args[key] = None
                    else:
                        args[key] = col.text_input(label, value="" if default is None else str(default),
                                                   help=help_text, key=f"nse_field_{srv}_{tool}_{key}")
            submitted = st.form_submit_button("Run NSE tool", type="primary")
        if submitted:
            try:
                out = mcp_call(NSE_SERVERS[srv], tool, args)
                st.markdown("#### NSE results")
                st.caption("Structured market data · formatted for readability")
                render_mcp_result(out)
            except Exception as e:
                st.error(f"Tool failed: {e}")


# ---------- Technical screener ----------
SCREEN = ("RELIANCE TCS HDFCBANK ICICIBANK INFY BHARTIARTL ITC SBIN LT HINDUNILVR KOTAKBANK AXISBANK BAJFINANCE MARUTI "
          "SUNPHARMA TITAN ASIANPAINT ULTRACEMCO NTPC POWERGRID ONGC TATAMOTORS TATASTEEL JSWSTEEL HINDALCO ADANIENT "
          "ADANIPORTS COALINDIA M&M BAJAJFINSV WIPRO HCLTECH TECHM NESTLEIND DRREDDY CIPLA DIVISLAB APOLLOHOSP EICHERMOT "
          "HEROMOTOCO BAJAJ-AUTO GRASIM BRITANNIA INDUSINDBK SBILIFE HDFCLIFE TRENT HAL BEL DLF LODHA PIDILITIND SIEMENS "
          "ABB CGPOWER POLYCAB HAVELLS INDIGO IRCTC JIOFIN VBL MUTHOOTFIN CHOLAFIN SHRIRAMFIN PFC RECLTD BHEL SAIL NMDC "
          "VEDL GAIL IOC BPCL TATAPOWER TORNTPHARM LUPIN AUROPHARMA ALKEM MAXHEALTH PERSISTENT COFORGE MPHASIS DIXON "
          "KPITTECH PIRAMALPHARMA BANKBARODA PNB CANBK FEDERALBNK IDFCFIRSTB AUBANK GODREJCP DABUR MARICO TVSMOTOR "
          "ASHOKLEY BOSCHLTD MOTHERSON SRF UPL AMBUJACEM SHREECEM JINDALSTEL APLAPOLLO").split()


def score_stock(c):
    """Trend/momentum score 0-100 from daily closes (pandas Series, >= 200 rows)."""
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).rolling(14).mean() / (-d.clip(upper=0)).rolling(14).mean())
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    hist = macd - macd.ewm(span=9, adjust=False).mean()
    last = float(c.iloc[-1])
    pts = (15 * (last > s50.iloc[-1]) + 15 * (s50.iloc[-1] > s200.iloc[-1]) + 10 * (last > s200.iloc[-1])
           + 10 * (s200.iloc[-1] > s200.iloc[-21]) + 15 * (50 <= rsi.iloc[-1] <= 70) + 10 * (hist.iloc[-1] > 0)
           + 10 * (last >= 0.9 * c.tail(252).max()))
    return dict(pts=float(pts), Price=round(last, 2), r6=float(last / c.iloc[-127] - 1) * 100 if len(c) > 127 else 0.0,
                RSI=round(float(rsi.iloc[-1]), 1), vs200=round(float(last / s200.iloc[-1] - 1) * 100, 1),
                Vol=round(float(c.pct_change().std() * (252 ** 0.5) * 100), 1),
                FromHigh=round(float(last / c.tail(252).max() - 1) * 100, 1))


@st.cache_data(ttl=3600)
def screen_data():
    d = yf.download([s + ".NS" for s in SCREEN], period="1y", auto_adjust=True, progress=False)
    close, rows = d["Close"], []
    for tk in close.columns:
        c = close[tk].dropna()
        if len(c) >= 200:
            try:
                rows.append({"Ticker": tk.replace(".NS", ""), **score_stock(c)})
            except Exception:
                pass
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["Score"] = (df["pts"] + df["r6"].rank(pct=True) * 15).round(0)
    df["20% target"] = (df["Price"] * 1.2).round(2)
    return df.rename(columns={"r6": "6m return %", "vs200": "vs 200-DMA %", "Vol": "Volatility %",
                              "FromHigh": "From 52w high %"}).drop(columns="pts")


with tabs[11]:
    st.subheader("Top 20 technical candidates")
    st.caption("Ranks about 100 large and mid-cap NSE stocks by trend and momentum: price above 50 and 200-day averages, "
               "rising 200-DMA, RSI 50-70, MACD positive, strong 6-month return and near the 52-week high. "
               "Prices are end-of-day and refresh hourly.")
    with st.spinner("Scanning stocks..."):
        sc = screen_data()
    if sc.empty:
        st.info("Could not load price data right now. Try again in a minute.")
    else:
        top = sc.sort_values("Score", ascending=False).head(20)
        light_dataframe(top[["Ticker", "Score", "Price", "20% target", "6m return %", "RSI", "vs 200-DMA %",
                          "From 52w high %", "Volatility %"]].set_index("Ticker"), use_container_width=True)
        st.warning("This is a ranking of strong charts, NOT a prediction. Nobody can know which stocks will rise 20%. "
                   "A 20% gain in 6 months is a high bar, and high-momentum stocks can fall just as fast. "
                   "Use a stop-loss, spread across stocks, and consider advice from a SEBI-registered advisor. Educational use only.")



# =============================================================================
# TRAdenova IPO INTELLIGENCE — additive section; existing stock/NSE MCP sections
# above are intentionally left unchanged.
# =============================================================================
with tabs[12]:
    st.markdown("""<div style="background:linear-gradient(105deg,#ffffff,#f2fbf7);border:1px solid #dcebe4;border-radius:16px;padding:20px 22px;margin:4px 0 16px">
    <div style="font-size:11px;font-weight:800;letter-spacing:2px;color:#159b72">TRADENOVA · PRIMARY MARKETS</div>
    <div style="font-size:27px;font-weight:800;color:#172536;margin-top:5px">IPO Intelligence</div>
    <div style="font-size:13px;color:#718096;margin-top:5px">Research workspace · exchange-reported data · transparent scoring · source attribution</div>
    </div>""", unsafe_allow_html=True)

    IPO_DB = os.getenv("TRADENOVA_IPO_DB", "tradenova_ipo.sqlite3")
    IPO_MASTER_FIELDS = ["name", "symbol", "board", "status", "open_date", "close_date", "listing_date",
        "price_low", "price_high", "lot_size", "issue_size_cr", "fresh_issue_cr", "ofs_cr", "exchange",
        "sector", "logo_url", "registrar", "drhp_url", "rhp_url", "company_url", "source", "reporting_date", "data_status"]

    def ipo_conn():
        con=sqlite3.connect(IPO_DB, timeout=15)
        con.row_factory=sqlite3.Row
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("""CREATE TABLE IF NOT EXISTS ipo_master (
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, symbol TEXT UNIQUE NOT NULL,
          board TEXT, status TEXT, open_date TEXT, close_date TEXT, listing_date TEXT,
          price_low REAL, price_high REAL, lot_size INTEGER, issue_size_cr REAL, fresh_issue_cr REAL,
          ofs_cr REAL, exchange TEXT, sector TEXT, logo_url TEXT, registrar TEXT, drhp_url TEXT,
          rhp_url TEXT, company_url TEXT, source TEXT, reporting_date TEXT, data_status TEXT,
          updated_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS ipo_observations (
          id INTEGER PRIMARY KEY AUTOINCREMENT, ipo_id INTEGER NOT NULL, kind TEXT NOT NULL,
          reporting_date TEXT, category TEXT, payload_json TEXT NOT NULL, source TEXT,
          data_status TEXT, updated_at TEXT NOT NULL,
          FOREIGN KEY(ipo_id) REFERENCES ipo_master(id))""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_ipo_obs ON ipo_observations(ipo_id,kind,reporting_date)")
        con.commit()
        return con

    def ipo_rows(con):
        return [dict(x) for x in con.execute("SELECT * FROM ipo_master ORDER BY COALESCE(open_date,'9999-99-99') DESC, name")]

    def ipo_obs(con, iid, kind):
        rs=con.execute("SELECT * FROM ipo_observations WHERE ipo_id=? AND kind=? ORDER BY COALESCE(reporting_date,''),id",(iid,kind)).fetchall()
        out=[]
        for r in rs:
            z=dict(r); z["payload"]=json.loads(z.pop("payload_json")); out.append(z)
        return out

    def ipo_add_obs(con, iid, kind, payload, reporting_date="", category="", source="", status="Unavailable"):
        payload_text=json.dumps(payload,default=str,sort_keys=True)
        duplicate=con.execute("SELECT 1 FROM ipo_observations WHERE ipo_id=? AND kind=? AND reporting_date=? AND category=? AND payload_json=? LIMIT 1",
            (int(iid),kind,str(reporting_date or ""),str(category or ""),payload_text)).fetchone()
        if duplicate:
            return False
        con.execute("INSERT INTO ipo_observations(ipo_id,kind,reporting_date,category,payload_json,source,data_status,updated_at) VALUES(?,?,?,?,?,?,?,?)",
            (int(iid),kind,str(reporting_date or ""),str(category or ""),payload_text,str(source or ""),str(status or "Unavailable"),datetime.now().isoformat(timespec="seconds")))
        con.commit()
        return True

    def ipo_num(v):
        try:
            if v is None or str(v).strip() in ("", "—", "-", "NA", "N/A"): return None
            return float(str(v).replace(",", "").replace("₹", "").replace("%", "").strip())
        except (TypeError,ValueError): return None

    def ipo_fmt(v, prefix="", suffix=""):
        n=ipo_num(v)
        return "Unavailable" if n is None else f"{prefix}{n:,.2f}{suffix}"

    def ipo_date(v):
        try: return pd.to_datetime(v).date().isoformat() if v else ""
        except Exception: return str(v or "")

    def _ipo_walk_records(obj):
        """Yield dictionary records from nested exchange JSON without assuming one schema."""
        if isinstance(obj, list):
            for item in obj:
                yield from _ipo_walk_records(item)
        elif isinstance(obj, dict):
            # A record generally has a company/name/symbol field.
            keys={str(k).lower().replace("_", "").replace(" ", ""):v for k,v in obj.items()}
            if any(k in keys for k in ("companyname", "company", "issuername", "name", "symbol", "scripname")):
                yield obj
            else:
                for value in obj.values():
                    if isinstance(value, (dict, list)):
                        yield from _ipo_walk_records(value)

    def _ipo_pick(row, *aliases):
        normalized={str(k).lower().replace("_", "").replace(" ", "").replace("-", ""):v for k,v in row.items()}
        for alias in aliases:
            key=alias.lower().replace("_", "").replace(" ", "").replace("-", "")
            if key in normalized and normalized[key] not in (None, "", "-", "NA", "N/A"):
                return normalized[key]
        return None

    def ipo_fetch_exchange_records():
        """Fetch public IPO issue metadata from NSE/BSE public website endpoints.
        These are public website feeds, not licensed institutional APIs; responses
        can be blocked or changed. Only records with a company and identifiable
        issue dates are imported; unavailable fields stay null.
        """
        session=requests.Session()
        session.headers.update({"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
            "Accept":"application/json, text/plain, */*","Accept-Language":"en-US,en;q=0.9"})
        records=[]; errors=[]
        nse_page="https://www.nseindia.com/market-data/all-upcoming-issues-ipo"
        try:
            session.get(nse_page,timeout=12)
            endpoints=[("https://www.nseindia.com/api/ipo-current-issue","Open"),
                       ("https://www.nseindia.com/api/all-upcoming-issues?category=ipo","Upcoming"),
                       ("https://www.nseindia.com/api/public-past-issues","Recently Closed")]
            for url, fallback_status in endpoints:
                try:
                    response=session.get(url,headers={"Referer":nse_page},timeout=18)
                    response.raise_for_status()
                    payload=response.json()
                    for row in _ipo_walk_records(payload): records.append((row,"NSE",fallback_status,nse_page))
                except Exception as exc:
                    errors.append(f"NSE {fallback_status}: {type(exc).__name__}")
        except Exception as exc:
            errors.append(f"NSE session: {type(exc).__name__}")
        # BSE public issue feed is an independent fallback / additional coverage.
        try:
            bse_url="https://api.bseindia.com/BseIndiaAPI/api/GetPublicIssue_par_updated/w?flag=1&status=&exchange=&ir_flag=IPO"
            br=session.get(bse_url,headers={"Referer":"https://www.bseindia.com/","Origin":"https://www.bseindia.com"},timeout=18)
            br.raise_for_status()
            for row in _ipo_walk_records(br.json()): records.append((row,"BSE","Upcoming","https://www.bseindia.com/markets/PublicIssues/IPOIssues_new.aspx?id=1&Type=p"))
        except Exception as exc:
            errors.append(f"BSE: {type(exc).__name__}")

        today=date.today(); normalized=[]; seen=set()
        for row, exchange, fallback_status, source_url in records:
            name=_ipo_pick(row,"companyName","company","issuerName","name","scripName","issueName","securityName")
            symbol=_ipo_pick(row,"symbol","scripCode","issueCode","securityCode","companySymbol")
            op=ipo_date(_ipo_pick(row,"issueStartDate","biddingStartDate","startDate","openDate","issueOpenDate","issueStartDt"))
            cl=ipo_date(_ipo_pick(row,"issueEndDate","biddingEndDate","endDate","closeDate","issueCloseDate","issueEndDt"))
            if not name or not (op or cl):
                continue
            name=str(name).strip()
            if not symbol: symbol="IPO-"+"".join(ch for ch in name.upper() if ch.isalnum())[:40]
            symbol=str(symbol).strip().upper().replace(" ","-")[:48]
            if symbol in seen: continue
            seen.add(symbol)
            status=fallback_status
            try:
                if op and cl:
                    od=pd.to_datetime(op).date(); cd=pd.to_datetime(cl).date()
                    status="Upcoming" if today<od else ("Open" if od<=today<=cd else "Recently Closed")
            except Exception: pass
            listing=ipo_date(_ipo_pick(row,"listingDate","listingDt","listing_date"))
            if listing and listing<=today.isoformat(): status="Listed"
            sec=str(_ipo_pick(row,"securityType","issueType","category","platform") or "").lower()
            board="SME" if "sme" in sec or "sme" in name.lower() else "Mainboard"
            normalized.append({"name":name,"symbol":symbol,"board":board,"status":status,"open_date":op,"close_date":cl,"listing_date":listing,
                "price_low":ipo_num(_ipo_pick(row,"minPrice","priceLow","issuePriceFrom","floorPrice","minBidPrice")),
                "price_high":ipo_num(_ipo_pick(row,"maxPrice","priceHigh","issuePriceTo","capPrice","maxBidPrice")),
                "lot_size":ipo_num(_ipo_pick(row,"lotSize","bidLotSize","marketLot","minBidQuantity")),
                "issue_size_cr":ipo_num(_ipo_pick(row,"issueSizeCr","totalIssueSizeCr")),
                "exchange":exchange,"source":source_url,"reporting_date":today.isoformat(),"data_status":"Delayed"})
        return normalized, errors

    def ipo_source_badge(status):
        palette={"Live":("#e7f8ef","#087b58"),"Delayed":("#fff6df","#946200"),"Final":("#eaf1ff","#315caa"),"Estimated":("#fff0e7","#a64b16"),"Unavailable":("#f0f2f5","#637287"),"Sample":("#fff0f0","#b42318")}
        bg,fg=palette.get(str(status),palette["Unavailable"])
        st.markdown(f'<span style="display:inline-block;background:{bg};color:{fg};padding:4px 9px;border-radius:99px;font-size:11px;font-weight:750">{status}</span>',unsafe_allow_html=True)

    def ipo_link(label,url):
        if url and str(url).startswith(("https://","http://")): st.markdown(f"[{label}]({url})")
        else: st.caption(f"{label}: unavailable")

    con=ipo_conn()
    all_ipos=ipo_rows(con)
    ipo_pages=st.tabs(["Overview","Subscription","Anchor book","GMP","Fundamentals & peers","Management & risks","Scoring & report","Data admin"])

    # Overview / discovery
    with ipo_pages[0]:
        q1,q2,q3=st.columns([2,1,1])
        search_ipo=q1.text_input("Search company or symbol",key="ipo_search")
        board_filter=q2.selectbox("Board",["All","Mainboard","SME"],key="ipo_board_filter")
        status_filter=q3.selectbox("Status",["All","Upcoming","Open","Recently Closed","Listed"],key="ipo_status_filter")
        filtered=all_ipos
        if search_ipo: filtered=[x for x in filtered if search_ipo.lower() in (x.get("name","")+" "+x.get("symbol","")).lower()]
        if board_filter!="All": filtered=[x for x in filtered if x.get("board")==board_filter]
        if status_filter!="All": filtered=[x for x in filtered if x.get("status")==status_filter]
        counts={k:sum(1 for x in all_ipos if x.get("status")==k) for k in ["Upcoming","Open","Recently Closed","Listed"]}
        mc=st.columns(4)
        for c,k in zip(mc,counts): c.metric(k,counts[k])
        sync_col, sync_note = st.columns([1,3])
        with sync_col:
            sync_ipo=st.button("↻ Fetch latest exchange IPOs",key="ipo_exchange_sync",use_container_width=True)
        with sync_note:
            st.caption("Fetches public NSE/BSE issue metadata on demand. Public website feeds may be delayed or temporarily block automated requests.")
        if sync_ipo:
            with st.spinner("Checking public NSE and BSE issue feeds…"):
                fetched, fetch_errors=ipo_fetch_exchange_records()
                added=0; updated=0
                for item in fetched:
                    existing=con.execute("SELECT id FROM ipo_master WHERE symbol=?",(item["symbol"],)).fetchone()
                    if existing:
                        con.execute("""UPDATE ipo_master SET name=?,board=?,status=?,open_date=?,close_date=?,listing_date=?,price_low=?,price_high=?,lot_size=?,issue_size_cr=?,exchange=?,source=?,reporting_date=?,data_status=?,updated_at=? WHERE symbol=?""",
                            (item["name"],item["board"],item["status"],item["open_date"],item["close_date"],item["listing_date"],item["price_low"],item["price_high"],item["lot_size"],item["issue_size_cr"],item["exchange"],item["source"],item["reporting_date"],item["data_status"],datetime.now().isoformat(timespec="seconds"),item["symbol"]))
                        updated+=1
                    else:
                        con.execute("""INSERT INTO ipo_master(name,symbol,board,status,open_date,close_date,listing_date,price_low,price_high,lot_size,issue_size_cr,exchange,source,reporting_date,data_status,updated_at)
                            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (item["name"],item["symbol"],item["board"],item["status"],item["open_date"],item["close_date"],item["listing_date"],item["price_low"],item["price_high"],item["lot_size"],item["issue_size_cr"],item["exchange"],item["source"],item["reporting_date"],item["data_status"],datetime.now().isoformat(timespec="seconds")))
                        added+=1
                con.commit()
                if fetched:
                    st.success(f"Exchange sync completed: {added} new IPOs added, {updated} records updated. Missing fields remain unavailable.")
                else:
                    st.warning("No IPO records could be fetched from public exchange feeds this time. The exchanges may have blocked the request or changed their public feed. No sample records were added.")
                if fetch_errors: st.caption("Source diagnostics: "+" · ".join(fetch_errors))
                st.rerun()
        all_ipos=ipo_rows(con)
        filtered=all_ipos
        if search_ipo: filtered=[x for x in filtered if search_ipo.lower() in (x.get("name","")+" "+x.get("symbol","")).lower()]
        if board_filter!="All": filtered=[x for x in filtered if x.get("board")==board_filter]
        if status_filter!="All": filtered=[x for x in filtered if x.get("status")==status_filter]
        counts={k:sum(1 for x in all_ipos if x.get("status")==k) for k in ["Upcoming","Open","Recently Closed","Listed"]}
        if not filtered:
            st.markdown('<div style="background:#fff;border:1px solid #dfe8e3;border-left:4px solid #159b72;border-radius:12px;padding:17px 19px;color:#25364a"><div style="font-weight:750;color:#172536;margin-bottom:5px">No verified IPO records loaded</div><div style="font-size:13px;color:#718096">Use “Fetch latest exchange IPOs” to check public NSE/BSE issue feeds, or import an exchange/issuer-sourced CSV in Data admin. No sample IPOs are inserted.</div></div>',unsafe_allow_html=True)
        else:
            display=[]
            for x in filtered:
                lot=ipo_num(x.get("price_high")); qty=ipo_num(x.get("lot_size"))
                display.append({"Company":x["name"],"Symbol":x["symbol"],"Board":x.get("board"),"Status":x.get("status"),
                    "Open":x.get("open_date"),"Close":x.get("close_date"),"Price band":(f"₹{ipo_num(x.get('price_low')):,.2f}–₹{lot:,.2f}" if ipo_num(x.get('price_low')) is not None and lot is not None else "Unavailable"),
                    "Lot":x.get("lot_size") or "—","Min. investment":(f"₹{lot*qty:,.2f}" if lot is not None and qty is not None else "Unavailable"),
                    "Issue size (₹ cr)":ipo_fmt(x.get("issue_size_cr")),"Fresh issue (₹ cr)":ipo_fmt(x.get("fresh_issue_cr")),"OFS (₹ cr)":ipo_fmt(x.get("ofs_cr")),
                    "Listing":x.get("listing_date") or "—","Exchange":x.get("exchange") or "—"})
            light_dataframe(pd.DataFrame(display),use_container_width=True,hide_index=True)
            choices={f"{x['name']} · {x['symbol']}":x["id"] for x in filtered}
            selected_label=st.selectbox("Open IPO research dossier",list(choices),key="ipo_selected")
            selected_id=choices[selected_label]
            selected=next(x for x in all_ipos if x["id"]==selected_id)
            logo_col, name_col = st.columns([1, 8])
            with logo_col:
                if selected.get("logo_url", "").startswith(("https://", "http://")):
                    try: st.image(selected["logo_url"], width=64)
                    except Exception: pass
            with name_col: st.markdown(f"### {selected['name']}")
            st.caption(f"{selected.get('board') or 'Board unavailable'} · {selected.get('sector') or 'Sector unavailable'} · {selected.get('exchange') or 'Exchange unavailable'}")
            k=st.columns(4)
            k[0].metric("Price band",f"₹{ipo_num(selected.get('price_low')):,.2f}–₹{ipo_num(selected.get('price_high')):,.2f}" if ipo_num(selected.get('price_low')) is not None and ipo_num(selected.get('price_high')) is not None else "—")
            k[1].metric("Lot size",selected.get("lot_size") or "—")
            k[2].metric("Issue size",f"₹{ipo_num(selected.get('issue_size_cr')):,.2f} cr" if ipo_num(selected.get('issue_size_cr')) is not None else "—")
            k[3].metric("Minimum investment",f"₹{ipo_num(selected.get('price_high'))*ipo_num(selected.get('lot_size')):,.2f}" if ipo_num(selected.get('price_high')) is not None and ipo_num(selected.get('lot_size')) is not None else "—")
            src1,src2,src3=st.columns(3)
            with src1: ipo_link("DRHP",selected.get("drhp_url"))
            with src2: ipo_link("RHP / Prospectus",selected.get("rhp_url"))
            with src3: ipo_link("Company website",selected.get("company_url"))
            st.caption(f"Source: {selected.get('source') or 'Not recorded'} · Reporting date: {selected.get('reporting_date') or 'Unavailable'} · Status: {selected.get('data_status') or 'Unavailable'} · Updated: {selected.get('updated_at')}")
        st.markdown("**IPO calendar & performance tracker**")
        if all_ipos:
            cal=pd.DataFrame([{ "Company":x["name"],"Open date":x.get("open_date"),"Close date":x.get("close_date"),"Listing date":x.get("listing_date"),"Status":x.get("status"),"Issue size ₹ cr":x.get("issue_size_cr")} for x in all_ipos])
            light_dataframe(cal,use_container_width=True,hide_index=True)
            performance=[]
            for x in all_ipos:
                for z in ipo_obs(con,x["id"],"performance"):
                    performance.append({"Company":x["name"],**z["payload"],"Reporting date":z.get("reporting_date"),"Source":z.get("source"),"Status":z.get("data_status")})
            if performance:
                st.markdown("**Listing performance tracker**")
                light_dataframe(pd.DataFrame(performance),use_container_width=True,hide_index=True)

    # Subscription analytics
    with ipo_pages[1]:
        if not all_ipos: st.info("Add IPOs in Data admin before loading subscription data.")
        else:
            sub_label=st.selectbox("IPO",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_sub_select")
            sub_ipo=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==sub_label)
            subs=ipo_obs(con,sub_ipo["id"],"subscription")
            if subs:
                sr=[]
                for z in subs:
                    a=z["payload"]; sr.append({"Date":z.get("reporting_date"),"Category":z.get("category") or a.get("category"),"Shares offered":a.get("shares_offered"),"Shares applied":a.get("shares_applied"),"Subscription (x)":ipo_num(a.get("subscription_multiple")),"Demand %":ipo_num(a.get("demand_pct")),"Source":z.get("source"),"Status":z.get("data_status"),"Updated":z.get("updated_at")})
                sdf=pd.DataFrame(sr)
                light_dataframe(sdf,use_container_width=True,hide_index=True)
                if "Subscription (x)" in sdf and sdf["Subscription (x)"].notna().any():
                    chart=sdf.dropna(subset=["Subscription (x)"])
                    fig=go.Figure()
                    for cat,g in chart.groupby("Category",dropna=False): fig.add_trace(go.Scatter(x=g["Date"],y=g["Subscription (x)"],mode="lines+markers",name=str(cat)))
                    fig.update_layout(title="Subscription build-up by investor category",xaxis_title="Reporting date",yaxis_title="Times subscribed",height=360,template="plotly_white",margin=dict(l=20,r=20,t=55,b=20),legend_title="Category")
                    st.plotly_chart(fig,use_container_width=True)
                st.caption("sNII and bNII can be loaded as separate category rows. Exchange updates may be delayed; the status and timestamp above are retained per observation.")
            else: st.info("No subscription observations are stored for this IPO. Import exchange-reported category/day data in Data admin.")

    # Anchor book
    with ipo_pages[2]:
        if all_ipos:
            a_label=st.selectbox("IPO",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_anchor_select")
            a_ipo=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==a_label)
            anchors=ipo_obs(con,a_ipo["id"],"anchor")
            if anchors:
                ar=[]
                for z in anchors:
                    a=z["payload"]; ar.append({"Investor":a.get("investor_name"),"Type":a.get("investor_type"),"Allocation ₹ cr":a.get("allocation_cr"),"Shares":a.get("shares"),"Price ₹":a.get("allocation_price"),"Lock-in expiry":a.get("lockin_expiry"),"Source":z.get("source"),"Status":z.get("data_status")})
                light_dataframe(pd.DataFrame(ar),use_container_width=True,hide_index=True)
                total=sum(ipo_num(z["payload"].get("allocation_cr")) or 0 for z in anchors)
                st.metric("Recorded anchor allocation",f"₹{total:,.2f} cr",help="Sum of recorded rows only; not an independently verified total unless the source is complete.")
                st.caption("Anchor participation is not a guarantee of listing performance. Review investor identity, allocation size and lock-in terms in the RHP/anchor allocation notice.")
            else: st.info("Anchor allocation data unavailable for this IPO. Import official allocation rows to populate this section.")
        else: st.info("No IPO records available.")

    # GMP
    with ipo_pages[3]:
        if all_ipos:
            g_label=st.selectbox("IPO",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_gmp_select")
            g_ipo=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==g_label)
            gmps=ipo_obs(con,g_ipo["id"],"gmp")
            if gmps:
                gmps=sorted(gmps,key=lambda z:z.get("reporting_date") or "")
                gr=[]
                for z in gmps:
                    a=z["payload"]; gr.append({"Date":z.get("reporting_date"),"GMP ₹":ipo_num(a.get("gmp")),"Source":z.get("source"),"Status":z.get("data_status"),"Updated":z.get("updated_at")})
                gd=pd.DataFrame(gr); latest=next((z for z in reversed(gmps) if ipo_num(z["payload"].get("gmp")) is not None),None)
                if latest:
                    val=ipo_num(latest["payload"].get("gmp")); upper=ipo_num(g_ipo.get("price_high"))
                    prior=next((ipo_num(z["payload"].get("gmp")) for z in reversed(gmps[:-1]) if ipo_num(z["payload"].get("gmp")) is not None),None)
                    movement=(val-prior) if prior is not None else None
                    m=st.columns(4); m[0].metric("Latest unofficial GMP",f"₹{val:,.2f}"); m[1].metric("Previous GMP",f"₹{prior:,.2f}" if prior is not None else "Unavailable"); m[2].metric("Daily movement",f"₹{movement:+,.2f}" if movement is not None else "Unavailable"); m[3].metric("Implied listing price / gain",f"₹{upper+val:,.2f} · {val/upper*100:.2f}%" if upper else "Unavailable")
                    st.warning("GMP is unofficial, speculative and may be inaccurate or manipulated. It is not exchange data and is not a forecast or guarantee of listing performance.")
                    ipo_source_badge(latest.get("data_status"))
                fig=go.Figure(go.Scatter(x=gd["Date"],y=gd["GMP ₹"],mode="lines+markers",name="GMP",line=dict(color="#159b72",width=3)))
                fig.update_layout(title="Recorded GMP history · unofficial",height=330,template="plotly_white",yaxis_title="₹ per share",margin=dict(l=20,r=20,t=50,b=20))
                st.plotly_chart(fig,use_container_width=True); light_dataframe(gd,use_container_width=True,hide_index=True)
            else: st.info("No GMP record available. TradeNova does not infer or invent GMP. Add only a named unofficial source with timestamp.")
        else: st.info("No IPO records available.")

    # Fundamentals / peer comparison
    with ipo_pages[4]:
        if all_ipos:
            f_label=st.selectbox("IPO",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_fin_select")
            f_ipo=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==f_label)
            fin=ipo_obs(con,f_ipo["id"],"financials")
            if fin:
                fr=[]
                for z in fin:
                    a=z["payload"]; fr.append({"Period":z.get("reporting_date"),**a,"Source":z.get("source"),"Status":z.get("data_status")})
                light_dataframe(pd.DataFrame(fr),use_container_width=True,hide_index=True)
                fin_chart=pd.DataFrame([{"Period":z.get("reporting_date"),"Revenue ₹ cr":ipo_num(z["payload"].get("revenue_cr")),"EBITDA ₹ cr":ipo_num(z["payload"].get("ebitda_cr")),"PAT ₹ cr":ipo_num(z["payload"].get("pat_cr"))} for z in fin])
                if fin_chart[["Revenue ₹ cr","EBITDA ₹ cr","PAT ₹ cr"]].notna().any().any():
                    ff=go.Figure()
                    for metric in ["Revenue ₹ cr","EBITDA ₹ cr","PAT ₹ cr"]: ff.add_trace(go.Scatter(x=fin_chart["Period"],y=fin_chart[metric],mode="lines+markers",name=metric))
                    ff.update_layout(title="Historical financial performance · ₹ crore",height=330,template="plotly_white",margin=dict(l=20,r=20,t=50,b=20))
                    st.plotly_chart(ff,use_container_width=True)
                fields=["revenue_cagr_pct","revenue_cr","ebitda_cr","ebitda_margin_pct","pat_cr","eps","operating_cash_flow_cr","free_cash_flow_cr","roe_pct","roce_pct","debt_to_equity","borrowings_cr","working_capital_cr","pe","pb","ev_ebitda","post_ipo_market_cap_cr"]
                latest=fin[-1]["payload"]
                ratios=[(k.replace("_"," ").title(),latest.get(k)) for k in fields]
                st.markdown("**Latest supplied financial and valuation metrics**")
                light_dataframe(pd.DataFrame(ratios,columns=["Metric","Value"]),use_container_width=True,hide_index=True)
            else: st.info("No financial statements or ratios imported. Use audited annual reports/RHP data; blank metrics remain unavailable.")
            peers=ipo_obs(con,f_ipo["id"],"peer")
            if peers:
                pr=[{**z["payload"],"Reporting date":z.get("reporting_date"),"Source":z.get("source")} for z in peers]
                st.markdown("**Listed peer comparison**"); light_dataframe(pd.DataFrame(pr),use_container_width=True,hide_index=True)
            else: st.caption("No peer observations loaded. Peer metrics must use a common reporting period and consistent accounting definitions.")
            st.markdown("**Business profile & concentration disclosures**")
            biz=ipo_obs(con,f_ipo["id"],"business")
            if biz:
                for z in biz: st.write(z["payload"])
            else: st.caption("Business model, products, revenue segments, geography, market share and customer/supplier concentration are not yet documented in the local dossier.")
        else: st.info("No IPO records available.")

    # Management / risks / objectives
    with ipo_pages[5]:
        if all_ipos:
            r_label=st.selectbox("IPO",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_risk_select")
            r_ipo=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==r_label)
            for kind,title in [("management","Promoters & management"),("objectives","Use of proceeds / OFS"),("risk","Risk factors from DRHP/RHP")]:
                st.markdown(f"**{title}**")
                items=ipo_obs(con,r_ipo["id"],kind)
                if items:
                    tab=[]
                    for z in items: tab.append({**z["payload"],"Reporting date":z.get("reporting_date"),"Source":z.get("source"),"Status":z.get("data_status")})
                    light_dataframe(pd.DataFrame(tab),use_container_width=True,hide_index=True)
                else: st.caption(f"{title}: unavailable — import sourced disclosures to populate this panel.")
        else: st.info("No IPO records available.")

    # Explainable score / report / watchlist / compare
    with ipo_pages[6]:
        if all_ipos:
            sc1,sc2=st.columns([2,1])
            score_label=sc1.selectbox("IPO dossier",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_score_select")
            score_ipo=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==score_label)
            score_fin=ipo_obs(con,score_ipo["id"],"financials")
            score_sub=ipo_obs(con,score_ipo["id"],"subscription")
            score_anchor=ipo_obs(con,score_ipo["id"],"anchor")
            score_risk=ipo_obs(con,score_ipo["id"],"risk")
            latest_fin=score_fin[-1]["payload"] if score_fin else {}
            latest_sub=score_sub[-1]["payload"] if score_sub else {}
            # Every component is scored only when its underlying evidence exists.
            components_score={}
            rev=ipo_num(latest_fin.get("revenue_cagr_pct")); margin=ipo_num(latest_fin.get("ebitda_margin_pct")); pat=ipo_num(latest_fin.get("pat_cr")); roe=ipo_num(latest_fin.get("roe_pct")); ocf=ipo_num(latest_fin.get("operating_cash_flow_cr"))
            fvals=[(rev is not None, 5 if rev is not None and rev>=15 else 3 if rev is not None and rev>=5 else 1 if rev is not None and rev>=0 else 0),
                   (margin is not None,5 if margin is not None and margin>=20 else 3 if margin is not None and margin>=10 else 1 if margin is not None and margin>=0 else 0),
                   (pat is not None,5 if pat is not None and pat>0 else 0),(roe is not None,5 if roe is not None and roe>=15 else 3 if roe is not None and roe>=8 else 1 if roe is not None and roe>=0 else 0),
                   (ocf is not None,5 if ocf is not None and ocf>0 else 0)]
            if any(x[0] for x in fvals): components_score["Fundamentals (25)"]=sum(x[1] for x in fvals if x[0]) / (5*sum(x[0] for x in fvals))*25
            pe=ipo_num(latest_fin.get("pe")); peer_pe=ipo_num(latest_fin.get("peer_pe"))
            if pe is not None and peer_pe and peer_pe>0: components_score["Valuation (20)"]=20*max(0,min(1,1-(pe/peer_pe-0.75)/1.5))
            total_sub_rows=[z for z in score_sub if str(z.get("category") or z["payload"].get("category") or "").strip().lower() in ("total","overall","total subscription")]
            total_sub=total_sub_rows[-1]["payload"] if total_sub_rows else {}
            sub=ipo_num(total_sub.get("subscription_multiple"))
            if sub is not None: components_score["Subscription (15)"]=15*min(1,sub/10)
            if score_anchor:
                disclosed_quality=[ipo_num(z["payload"].get("anchor_quality_score_0_10")) for z in score_anchor]
                disclosed_quality=[v for v in disclosed_quality if v is not None]
                if disclosed_quality:
                    components_score["Anchor quality (10)"]=max(0,min(10,sum(disclosed_quality)/len(disclosed_quality)))
            industry=ipo_num(latest_fin.get("industry_growth_score_0_10"))
            if industry is not None: components_score["Industry & growth (10)"]=max(0,min(10,industry))
            mgmt=ipo_obs(con,score_ipo["id"],"management")
            mgmt_score=ipo_num(mgmt[-1]["payload"].get("governance_score_0_10")) if mgmt else None
            if mgmt_score is not None: components_score["Management & governance (10)"]=max(0,min(10,mgmt_score))
            total=ipo_num(score_ipo.get("issue_size_cr")); fresh=ipo_num(score_ipo.get("fresh_issue_cr")); ofs=ipo_num(score_ipo.get("ofs_cr"))
            if total and total>0 and fresh is not None and ofs is not None:
                components_score["Issue structure (5)"]=5*max(0,min(1,fresh/total))
            # Market conditions: free Yahoo Finance index history; treated as delayed/latest-available context.
            try:
                market_data=yf.download(["^NSEI","^BSESN"],period="1mo",interval="1d",progress=False,auto_adjust=True,threads=False)
                market_close=market_data.get("Close")
                market_returns=[]
                if market_close is not None and not market_close.empty:
                    for ticker in ["^NSEI","^BSESN"]:
                        if ticker in market_close.columns:
                            series=market_close[ticker].dropna()
                            if len(series)>1: market_returns.append(float((series.iloc[-1]/series.iloc[0]-1)*100))
                if market_returns:
                    avg_market=sum(market_returns)/len(market_returns)
                    components_score["Market conditions (5)"]=5 if avg_market>=2 else 3.5 if avg_market>=0 else 2 if avg_market>=-3 else 0.5
                    st.caption(f"Market context · Nifty/Sensex 1-month average return: {avg_market:+.2f}% · Yahoo Finance, delayed/latest available · {pd.Timestamp.now():%Y-%m-%d %H:%M IST}")
            except Exception:
                pass
            if score_risk:
                levels=[str(z["payload"].get("risk_level") or z["payload"].get("severity") or "").strip().lower() for z in score_risk]
                levels=[v for v in levels if v in ("low","moderate","high")]
                if levels:
                    risk_points=sum({"low":3,"moderate":10,"high":20}[v] for v in levels)
                    risk_score=max(0,100-risk_points)
                    st.metric("Risk score",f"{risk_score}/100",help="Higher means fewer/lower-severity risks in the imported risk register. This is not a probability of loss.")
            if components_score:
                weights={"Fundamentals (25)":25,"Valuation (20)":20,"Subscription (15)":15,"Anchor quality (10)":10,"Industry & growth (10)":10,"Management & governance (10)":10,"Issue structure (5)":5,"Market conditions (5)":5}
                coverage=sum(weights[k] for k in components_score)
                st.markdown("#### Explainable IPO score")
                st.caption(f"Evidence coverage: {coverage}/100 weighted points. Missing categories are excluded, not treated as zero. This is a research framework, not a recommendation.")
                for name,val in components_score.items(): st.progress(max(0,min(1,val/weights[name])),text=f"{name}: {val:.1f}/{weights[name]}")
                if coverage>=60:
                    overall=sum(components_score.values())/coverage*100
                    st.metric("Evidence-normalised score",f"{overall:.1f}/100")
                else: st.warning("Insufficient evidence coverage for a defensible overall score. Add more sourced data; component scores only are shown.")
            else: st.info("Scoring unavailable until sourced fundamentals, subscription, anchor, management or issue-structure observations are loaded.")
            st.markdown("**Three separate research perspectives**")
            rev_c=ipo_num(latest_fin.get("revenue_cagr_pct")); ebitda_m=ipo_num(latest_fin.get("ebitda_margin_pct")); pat_v=ipo_num(latest_fin.get("pat_cr")); ocf_v=ipo_num(latest_fin.get("operating_cash_flow_cr")); roe_v=ipo_num(latest_fin.get("roe_pct")); debt_v=ipo_num(latest_fin.get("debt_to_equity"))
            quality_signals=[]
            if rev_c is not None: quality_signals.append(f"revenue CAGR {rev_c:.1f}%")
            if ebitda_m is not None: quality_signals.append(f"EBITDA margin {ebitda_m:.1f}%")
            if pat_v is not None: quality_signals.append("PAT positive" if pat_v>0 else "PAT non-positive")
            if ocf_v is not None: quality_signals.append("operating cash flow positive" if ocf_v>0 else "operating cash flow negative")
            if roe_v is not None: quality_signals.append(f"ROE {roe_v:.1f}%")
            if debt_v is not None: quality_signals.append(f"debt/equity {debt_v:.2f}x")
            st.write("- **Long-term business quality:** "+("; ".join(quality_signals)+". These are reported indicators, not a standalone quality verdict." if quality_signals else "insufficient financial disclosures loaded to assess revenue durability, margins, cash conversion and returns on capital."))
            if pe is not None and peer_pe:
                valuation_text=f"IPO P/E {pe:.1f}x versus peer P/E {peer_pe:.1f}x ({'premium' if pe>peer_pe else 'discount'} of {abs((pe/peer_pe-1)*100):.1f}%). Confirm same period, diluted EPS and peer accounting before interpretation."
            else: valuation_text="peer-matched P/E data is unavailable; no valuation attractiveness verdict is generated."
            st.write("- **Valuation attractiveness:** "+valuation_text)
            gmp_records=ipo_obs(con,score_ipo["id"],"gmp"); gmp_latest=next((ipo_num(z["payload"].get("gmp")) for z in reversed(gmp_records) if ipo_num(z["payload"].get("gmp")) is not None),None)
            short_parts=[]
            if sub is not None: short_parts.append(f"total subscription {sub:.2f}x")
            if gmp_latest is not None: short_parts.append(f"unofficial GMP ₹{gmp_latest:.2f}")
            st.write("- **Short-term listing uncertainty:** "+("; ".join(short_parts)+" are sentiment indicators only; GMP is unofficial and neither guarantees nor predicts listing performance." if short_parts else "subscription/GMP evidence is unavailable; listing outcome remains uncertain."))
            # Local report export
            report={"IPO":score_ipo,"financials":[z["payload"] for z in score_fin],"subscription":[z["payload"] for z in score_sub],"anchors":[z["payload"] for z in score_anchor],"risks":[z["payload"] for z in score_risk],"scores":components_score}
            st.download_button("Download IPO research dossier (JSON)",json.dumps(report,indent=2,default=str),file_name=f"{score_ipo['symbol']}_ipo_research.json",mime="application/json")
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
                from reportlab.lib import colors
                from reportlab.lib.styles import getSampleStyleSheet
                from xml.sax.saxutils import escape
                buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4); styles=getSampleStyleSheet(); story=[Paragraph(f"TradeNova IPO Research — {escape(str(score_ipo['name']))}",styles["Title"]),Spacer(1,12)]
                for key,val in [("Symbol",score_ipo.get("symbol")),("Status",score_ipo.get("status")),("Price band",f"{score_ipo.get('price_low')} - {score_ipo.get('price_high')}"),("Issue size ₹ cr",score_ipo.get("issue_size_cr")),("Source",score_ipo.get("source")),("Reporting date",score_ipo.get("reporting_date")),("Score components",json.dumps(components_score))]: story.append(Paragraph(f"<b>{escape(str(key))}:</b> {escape(str(val))}",styles["BodyText"])); story.append(Spacer(1,6))
                story.append(Paragraph("Important: This report is educational research, not personalised investment advice. Unavailable fields have not been estimated.",styles["Italic"])); doc.build(story)
                st.download_button("Download IPO report (PDF)",buf.getvalue(),file_name=f"{score_ipo['symbol']}_ipo_report.pdf",mime="application/pdf")
            except Exception: st.caption("PDF export requires reportlab in requirements.txt; JSON export remains available.")
            watch=st.session_state.setdefault("ipo_watchlist",[])
            if st.button("☆ Add IPO to watchlist",key="ipo_watch_add"):
                if score_ipo["id"] not in watch: watch.append(score_ipo["id"])
                st.success("Added to this session's IPO watchlist.")
            if watch:
                st.caption("IPO watchlist (current session)")
                st.write([x["name"] for x in all_ipos if x["id"] in watch])
            comp_ids=st.multiselect("Compare IPOs",options=[x["id"] for x in all_ipos],format_func=lambda z:next((x["name"] for x in all_ipos if x["id"]==z),str(z)),key="ipo_compare")
            if len(comp_ids)>=2:
                compare=[x for x in all_ipos if x["id"] in comp_ids]
                light_dataframe(pd.DataFrame([{k:x.get(k) for k in ["name","board","status","price_low","price_high","issue_size_cr","fresh_issue_cr","ofs_cr","open_date","close_date"]} for x in compare]),use_container_width=True,hide_index=True)
        else: st.info("No IPO records available.")

    # Data administration / controlled ingestion
    with ipo_pages[7]:
        st.markdown("#### IPO master record")
        st.caption("Add verified IPO metadata from NSE/BSE issue pages or the issuer's offer document. Every record requires a source and reporting date.")
        with st.form("ipo_master_add_form",clear_on_submit=True):
            a,b,c=st.columns(3)
            nm=a.text_input("Company name *"); sym=b.text_input("Unique symbol / slug *").upper(); board=c.selectbox("Board",["Mainboard","SME"])
            d,e,f=st.columns(3); status=d.selectbox("IPO status",["Upcoming","Open","Recently Closed","Listed"]); exch=e.selectbox("Exchange",["NSE","BSE","NSE & BSE","Unavailable"]); sector=f.text_input("Sector")
            g,h,i=st.columns(3); op=g.text_input("Open date (YYYY-MM-DD)"); cl=h.text_input("Close date (YYYY-MM-DD)"); ld=i.text_input("Listing date (YYYY-MM-DD)")
            j,k,l=st.columns(3); pl=j.number_input("Price band — lower ₹",min_value=0.0,step=1.0); ph=k.number_input("Price band — upper ₹",min_value=0.0,step=1.0); lot=l.number_input("Lot size",min_value=0,step=1)
            m,n,o=st.columns(3); issue=m.number_input("Issue size ₹ crore",min_value=0.0,step=1.0); fresh=n.number_input("Fresh issue ₹ crore",min_value=0.0,step=1.0); ofs=o.number_input("OFS ₹ crore",min_value=0.0,step=1.0)
            source=st.text_input("Source URL *",placeholder="Official NSE/BSE/issuer/SEBI URL"); report_date=st.text_input("Reporting date * (YYYY-MM-DD)",value=date.today().isoformat()); data_status=st.selectbox("Data status",["Final","Delayed","Live","Estimated","Unavailable"])
            drhp=st.text_input("DRHP URL"); rhp=st.text_input("RHP / Prospectus URL"); company=st.text_input("Company website URL"); logo=st.text_input("Company logo URL (optional)"); registrar=st.text_input("Registrar")
            save_master=st.form_submit_button("Save verified IPO")
        if save_master:
            if not nm.strip() or not sym.strip() or not source.startswith("http") or not report_date.strip(): st.error("Company, unique symbol, source URL and reporting date are required.")
            elif ph and pl and ph<pl: st.error("Upper price band must be greater than or equal to lower price band.")
            elif issue and fresh+ofs>issue*1.02: st.error("Fresh issue + OFS exceeds the stated issue size. Verify the figures before saving.")
            else:
                try:
                    con.execute("""INSERT INTO ipo_master(name,symbol,board,status,open_date,close_date,listing_date,price_low,price_high,lot_size,issue_size_cr,fresh_issue_cr,ofs_cr,exchange,sector,logo_url,registrar,drhp_url,rhp_url,company_url,source,reporting_date,data_status,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(nm.strip(),sym.strip(),board,status,ipo_date(op),ipo_date(cl),ipo_date(ld),pl or None,ph or None,lot or None,issue or None,fresh or None,ofs or None,exch,sector,logo,registrar,drhp,rhp,company,source,report_date,data_status,datetime.now().isoformat(timespec="seconds")))
                    con.commit(); st.success("IPO saved."); st.rerun()
                except sqlite3.IntegrityError: st.error("That symbol already exists. Use a unique symbol/slug.")

        st.markdown("#### Bulk import IPO master (CSV)")
        master_template=pd.DataFrame(columns=IPO_MASTER_FIELDS)
        st.download_button("Download IPO master CSV template",master_template.to_csv(index=False),file_name="tradenova_ipo_master_template.csv",mime="text/csv")
        master_upload=st.file_uploader("Upload IPO master CSV",type=["csv"],key="ipo_master_upload")
        if master_upload is not None and st.button("Validate and import IPO master",key="ipo_master_import"):
            try:
                master_df=pd.read_csv(master_upload,dtype=str).fillna("")
                required_master={"name","symbol","source","reporting_date"}
                if not required_master.issubset(master_df.columns):
                    st.error("Required columns: name, symbol, source, reporting_date.")
                else:
                    added_master=0; skipped=[]
                    for ridx,row in master_df.iterrows():
                        if not row["name"].strip() or not row["symbol"].strip() or not row["source"].startswith("http"):
                            skipped.append(f"Row {ridx+2}: missing name/symbol or valid source URL"); continue
                        try:
                            con.execute("""INSERT OR IGNORE INTO ipo_master(name,symbol,board,status,open_date,close_date,listing_date,price_low,price_high,lot_size,issue_size_cr,fresh_issue_cr,ofs_cr,exchange,sector,logo_url,registrar,drhp_url,rhp_url,company_url,source,reporting_date,data_status,updated_at)
                            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(
                                row.get("name"),row.get("symbol").upper(),row.get("board"),row.get("status"),ipo_date(row.get("open_date")),ipo_date(row.get("close_date")),ipo_date(row.get("listing_date")),
                                ipo_num(row.get("price_low")),ipo_num(row.get("price_high")),ipo_num(row.get("lot_size")),ipo_num(row.get("issue_size_cr")),ipo_num(row.get("fresh_issue_cr")),ipo_num(row.get("ofs_cr")),row.get("exchange"),row.get("sector"),row.get("logo_url"),row.get("registrar"),row.get("drhp_url"),row.get("rhp_url"),row.get("company_url"),row.get("source"),row.get("reporting_date"),row.get("data_status") or "Unavailable",datetime.now().isoformat(timespec="seconds")))
                            if con.execute("SELECT changes()").fetchone()[0]: added_master+=1
                        except Exception as ex: skipped.append(f"Row {ridx+2}: {ex}")
                    con.commit(); st.success(f"Imported {added_master} new IPO master record(s). Duplicate symbols were ignored.")
                    if skipped: st.warning("Skipped rows:\n"+"\n".join(skipped[:20]))
            except Exception as ex: st.error(f"Master CSV import failed: {ex}")

        if all_ipos:
            st.markdown("#### Correct an existing IPO master record")
            edit_label=st.selectbox("Select record to correct",[f"{x['name']} · {x['symbol']}" for x in all_ipos],key="ipo_master_edit_select")
            edit_row=next(x for x in all_ipos if f"{x['name']} · {x['symbol']}"==edit_label)
            with st.form("ipo_master_correction_form"):
                ec1,ec2,ec3=st.columns(3)
                edit_status=ec1.selectbox("Correct status",["Upcoming","Open","Recently Closed","Listed"],index=["Upcoming","Open","Recently Closed","Listed"].index(edit_row.get("status") if edit_row.get("status") in ["Upcoming","Open","Recently Closed","Listed"] else "Upcoming"))
                edit_low=ec2.number_input("Correct lower band ₹",min_value=0.0,value=float(edit_row.get("price_low") or 0),step=1.0)
                edit_high=ec3.number_input("Correct upper band ₹",min_value=0.0,value=float(edit_row.get("price_high") or 0),step=1.0)
                ec4,ec5,ec6=st.columns(3)
                edit_issue=ec4.number_input("Correct issue size ₹ cr",min_value=0.0,value=float(edit_row.get("issue_size_cr") or 0),step=1.0)
                edit_fresh=ec5.number_input("Correct fresh issue ₹ cr",min_value=0.0,value=float(edit_row.get("fresh_issue_cr") or 0),step=1.0)
                edit_ofs=ec6.number_input("Correct OFS ₹ cr",min_value=0.0,value=float(edit_row.get("ofs_cr") or 0),step=1.0)
                edit_source=st.text_input("Correction source URL",value=edit_row.get("source") or "")
                edit_reporting=st.text_input("Correction reporting date",value=date.today().isoformat())
                do_edit=st.form_submit_button("Save correction")
            if do_edit:
                if edit_high and edit_low and edit_high<edit_low: st.error("Upper band cannot be below lower band.")
                elif not edit_source.startswith("http"): st.error("A source URL is required for every correction.")
                else:
                    con.execute("UPDATE ipo_master SET status=?,price_low=?,price_high=?,issue_size_cr=?,fresh_issue_cr=?,ofs_cr=?,source=?,reporting_date=?,updated_at=? WHERE id=?",
                        (edit_status,edit_low or None,edit_high or None,edit_issue or None,edit_fresh or None,edit_ofs or None,edit_source,edit_reporting,datetime.now().isoformat(timespec="seconds"),edit_row["id"]))
                    con.commit(); st.success("IPO master corrected; source and reporting date updated."); st.rerun()

        st.markdown("#### Import research observations (CSV)")
        st.caption("Upload one row per observation. Required columns: symbol, kind, reporting_date, source, data_status, category, payload_json. kind must be subscription, anchor, gmp, financials, peer, business, management, objectives, risk or performance. payload_json is a JSON object containing the fields shown in the relevant analysis panel.")
        template=pd.DataFrame(columns=["symbol","kind","reporting_date","source","data_status","category","payload_json"])
        st.download_button("Download observation CSV template",template.to_csv(index=False),file_name="tradenova_ipo_observations_template.csv",mime="text/csv")
        with st.expander("Observation payload examples (JSON object)"):
            st.code("""subscription: {"category":"Retail","shares_offered":100000,"shares_applied":250000,"subscription_multiple":2.5,"demand_pct":250}
anchor: {"investor_name":"Institution name","investor_type":"Mutual Fund","allocation_cr":25,"shares":100000,"allocation_price":150,"lockin_expiry":"YYYY-MM-DD","anchor_quality_score_0_10":7}
gmp: {"gmp":45}
financials: {"revenue_cr":1200,"revenue_cagr_pct":18,"ebitda_cr":180,"ebitda_margin_pct":15,"pat_cr":75,"eps":8.2,"operating_cash_flow_cr":90,"free_cash_flow_cr":40,"roe_pct":16,"roce_pct":19,"debt_to_equity":0.4,"borrowings_cr":120,"working_capital_cr":80,"pe":28,"pb":4.2,"ev_ebitda":16,"peer_pe":32,"post_ipo_market_cap_cr":4200,"industry_growth_score_0_10":7}
peer: {"company":"Listed peer","pe":24,"pb":3.1,"ev_ebitda":13,"roe_pct":15,"reporting_period":"FY2026"}
management: {"promoter_holding_pre_pct":65,"promoter_holding_post_pct":48,"pledge_pct":0,"governance_score_0_10":8,"related_party_transactions":"Disclosure summary"}
objectives: {"objective":"Debt repayment","amount_cr":100,"allocation_pct":35,"ofs_pct":42}
risk: {"risk_level":"High","risk_category":"Customer concentration","explanation":"Disclosure-based explanation","evidence":"RHP risk factor section","page":"Page reference"}
performance: {"issue_price":150,"listing_price":168,"listing_gain_pct":12,"last_price":174,"current_return_pct":16}""",language="json")
        upload=st.file_uploader("Upload IPO observation CSV",type=["csv"],key="ipo_obs_upload")
        if upload is not None and st.button("Validate and import observations",key="ipo_obs_import"):
            try:
                imp=pd.read_csv(upload,dtype=str).fillna(""); required=set(template.columns)
                if not required.issubset(imp.columns): st.error("CSV is missing required columns: "+", ".join(sorted(required-set(imp.columns))))
                else:
                    symbols={x["symbol"]:x["id"] for x in all_ipos}; inserted=0; errors=[]
                    for idx,row in imp.iterrows():
                        symbol=row["symbol"].strip().upper(); kind=row["kind"].strip().lower()
                        if symbol not in symbols: errors.append(f"Row {idx+2}: unknown symbol {symbol}"); continue
                        if kind not in {"subscription","anchor","gmp","financials","peer","business","management","objectives","risk","performance"}: errors.append(f"Row {idx+2}: invalid kind {kind}"); continue
                        if not row["source"].startswith("http"): errors.append(f"Row {idx+2}: source must be a URL"); continue
                        try: payload=json.loads(row["payload_json"])
                        except Exception: errors.append(f"Row {idx+2}: payload_json is invalid"); continue
                        if not isinstance(payload,dict): errors.append(f"Row {idx+2}: payload_json must be an object"); continue
                        added=ipo_add_obs(con,symbols[symbol],kind,payload,row["reporting_date"],row["category"],row["source"],row["data_status"] or "Unavailable")
                        if added: inserted+=1
                    st.success(f"Imported {inserted} observation(s).")
                    if errors: st.warning("Some rows were skipped:\n"+"\n".join(errors[:20]))
            except Exception as ex: st.error(f"Could not import CSV: {ex}")

        st.markdown("#### Data governance")
        st.markdown("""- **Official primary sources:** NSE/BSE issue pages, SEBI public-issue filings, DRHP/RHP/prospectus and issuer annual reports.
- **Subscription:** record exchange bid data with reporting date and Live/Delayed/Final status.
- **GMP:** unofficial only; store source name/URL and timestamp; no exchange publishes an official GMP.
- **Anchor book:** use issuer/exchange allocation announcements; record each institution and lock-in expiry where disclosed.
- **Production storage:** this local SQLite file is suitable for a single-instance prototype. Streamlit Cloud local disk can be ephemeral; use managed PostgreSQL (e.g. Supabase free tier subject to its limits) for durable multi-user production, with scheduled ingestion and audit logs.""")
        st.markdown("**Official source directory**")
        st.markdown("- [SEBI — Public Issues filings](https://www.sebi.gov.in/filings/public-issues.html)\n- [SEBI — curated securities-market data links (NSE/BSE primary-market issue data)](https://www.sebi.gov.in/Curation_Links_for_Securities_Market_Data.html)\n- [NSE — upcoming and current IPO issues](https://www.nseindia.in/market-data/all-upcoming-issues-ipo)\n- [NSE — IPO performance tracker](https://www.nseindia.in/ipo-tracker?type=ipo_year)\n- [BSE — public issues](https://www.bseindia.com/publicissue.html)\n- [BSE SME — IPO documents](https://www.bsesme.com/PublicIssues/SMEIPODRHP.aspx)")
    con.close()
