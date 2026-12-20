"""TradeNova - Step 1 and 2: brand look + Home dashboard (Streamlit)."""
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="TradeNova", page_icon="📈", layout="wide")

# ---------- Theme ----------
THEMES = {
    "dark": dict(bg="#080E0C", surface="#171F1B", text="#FFFFFF", muted="#8A9A92", border="#25302A"),
    "light": dict(bg="#FFFFFF", surface="#E8F7F0", text="#080E0C", muted="#5B6B63", border="#CFE5D9"),
}
EMERALD, RED = "#00C986", "#E5484D"

light = st.sidebar.toggle("Light mode", value=False)
t = THEMES["light" if light else "dark"]

st.markdown(
    "<style>@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');"
    f":root{{--bg:{t['bg']};--surface:{t['surface']};--text:{t['text']};--muted:{t['muted']};--border:{t['border']};}}"
    """
    html, body, [class*="css"], .stApp {font-family:'Plus Jakarta Sans',sans-serif !important;}
    .stApp {background:var(--bg); color:var(--text);}
    [data-testid="stSidebar"] {background:var(--surface);}
    header[data-testid="stHeader"] {background:transparent;}
    .block-container {padding-top:1.5rem; max-width:1280px;}
    h1,h2,h3,p,span,label,div {color:var(--text);}
    .logo {font-size:30px; font-weight:800; letter-spacing:-1px;}
    .logo span {color:#00C986;}
    .tag {color:var(--muted); letter-spacing:4px; font-size:11px; margin-bottom:18px;}
    .card {background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:16px; margin-bottom:12px;}
    .card.hero {border-color:#00C986;}
    .lbl {color:var(--muted); font-size:12px; font-weight:500;}
    .big {font-size:34px; font-weight:800;}
    .mid {font-size:20px; font-weight:700;}
    .row {display:flex; align-items:center; gap:12px;}
    .av {width:40px; height:40px; border-radius:20px; background:var(--bg); color:#00C986;
         display:flex; align-items:center; justify-content:center; font-weight:700;}
    .grow {flex:1;}
    .right {text-align:right;}
    .up {color:#00C986; font-weight:600;}
    .down {color:#E5484D; font-weight:600;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Data ----------
INDICES = {"NIFTY 50": "^NSEI", "SENSEX": "^BSESN"}
STOCKS = {
    "Tata Motors": "TATAMOTORS.NS", "Infosys": "INFY.NS", "Reliance": "RELIANCE.NS",
    "HDFC Bank": "HDFCBANK.NS", "TCS": "TCS.NS", "ICICI Bank": "ICICIBANK.NS",
    "SBI": "SBIN.NS", "Piramal Pharma": "PIRAMALPHARMA.NS", "ITC": "ITC.NS",
    "Wipro": "WIPRO.NS",
}


@st.cache_data(ttl=60)
def quote(symbol: str):
    """Last close vs previous close. Returns None if data is unavailable."""
    try:
        closes = yf.Ticker(symbol).history(period="5d")["Close"].dropna()
        if len(closes) < 2:
            return None
        last, prev = float(closes.iloc[-1]), float(closes.iloc[-2])
        return {"price": last, "change": last - prev, "pct": (last - prev) / prev * 100}
    except Exception:
        return None


def inr(n: float) -> str:
    return f"₹{n:,.2f}"


def cls(n: float) -> str:
    return "up" if n >= 0 else "down"


def sign(n: float) -> str:
    return "+" if n >= 0 else ""


# ---------- Header ----------
st.markdown('<div class="logo">Trade<span>Nova</span> ↗</div>'
            '<div class="tag">INVEST · TRADE · GROW</div>', unsafe_allow_html=True)
st.markdown("## Hello, Trader! 👋")
st.caption("Let's grow your portfolio today")
query = st.text_input("Search stocks", placeholder="Search stocks...", label_visibility="collapsed")

main, side = st.columns([2, 1], gap="large")

# ---------- Main column ----------
with main:
    # Sample portfolio (real paper-trading portfolio comes in the next step)
    value, invested = 124560.0, 118420.0
    day = 4560.0
    st.markdown(
        f'<div class="card hero"><div class="lbl">Portfolio Value · Sample data</div>'
        f'<div class="big">{inr(value)}</div>'
        f'<div class="up">+{inr(day)} (+{day / (value - day) * 100:.2f}%)</div></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(len(INDICES))
    for col, (name, sym) in zip(cols, INDICES.items()):
        q = quote(sym)
        with col:
            if q:
                st.markdown(
                    f'<div class="card"><div class="lbl">{name}</div>'
                    f'<div class="mid">{q["price"]:,.2f}</div>'
                    f'<div class="{cls(q["change"])}">{sign(q["change"])}{q["change"]:,.2f} '
                    f'({sign(q["pct"])}{q["pct"]:.2f}%)</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(f'<div class="card"><div class="lbl">{name}</div>'
                            '<div class="lbl">Data unavailable right now</div></div>',
                            unsafe_allow_html=True)

# ---------- Movers (right panel) ----------
def render_movers(rows):
    if not rows:
        st.info("No matching stocks.")
    for name, sym, q in rows:
        st.markdown(
            f'<div class="card row"><div class="av">{name[:2].upper()}</div>'
            f'<div class="grow"><div style="font-weight:600">{name}</div>'
            f'<div class="lbl">{sym.replace(".NS", "")}</div></div>'
            f'<div class="right"><div style="font-weight:600">{inr(q["price"])}</div>'
            f'<div class="{cls(q["pct"])}">{sign(q["pct"])}{q["pct"]:.2f}%</div></div></div>',
            unsafe_allow_html=True,
        )


with side:
    st.markdown("### Market Movers")
    rows = []
    for name, sym in STOCKS.items():
        if query.strip().lower() in f"{name} {sym}".lower():
            q = quote(sym)
            if q:
                rows.append((name, sym, q))
    rows.sort(key=lambda r: r[2]["pct"], reverse=True)
    gainers_tab, losers_tab = st.tabs(["Gainers", "Losers"])
    with gainers_tab:
        render_movers(rows[:5])
    with losers_tab:
        render_movers(list(reversed(rows[-5:])))

st.caption("Prices from Yahoo Finance via yfinance, last close vs previous close. "
           "May be delayed. For learning, not investment advice.")
