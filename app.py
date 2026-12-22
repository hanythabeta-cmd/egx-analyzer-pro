import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
import math

CAIRO_TZ = ZoneInfo("Africa/Cairo")

def now_local():
    """The host runs on UTC; every clock shown in the app is Cairo wall time."""
    return datetime.now(CAIRO_TZ).replace(tzinfo=None)
import os

# tvdatafeed is no longer installed: its GitHub repo is gone and there is no PyPI package.
# The app runs on Yahoo Finance only.

st.set_page_config(
    page_title="EGX Analyzer Pro | منصة تحليل البورصة المصرية",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'IBM Plex Sans Arabic', sans-serif !important;
    }
    .stApp {
        direction: rtl;
        text-align: right;
    }
    section[data-testid="stSidebar"] {
        direction: rtl;
        text-align: right;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(148, 163, 184, 0.08);
        border: 1px solid rgba(148, 163, 184, 0.25);
        padding: 12px 14px;
        border-radius: 10px;
    }
    div[data-testid="stMetricValue"] div {
        font-size: 19px !important;
        direction: ltr;
        text-align: right;
    }
    div[data-testid="stMetricDelta"] div {
        direction: ltr;
    }
    .timestamp-bar {
        background-color: rgba(2, 132, 199, 0.1);
        border: 1px solid rgba(2, 132, 199, 0.35);
        padding: 8px 14px;
        border-radius: 8px;
        font-size: 14px;
        margin-bottom: 12px;
        display: inline-block;
    }
    .info-card-sidebar {
        background-color: rgba(59, 130, 246, 0.1);
        border-right: 4px solid #3b82f6;
        padding: 10px 12px;
        border-radius: 6px;
        font-size: 12.5px;
        line-height: 1.6;
        margin-top: 8px;
        margin-bottom: 12px;
    }
    .t0-rules-box {
        background-color: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.35);
        border-right: 5px solid #10b981;
        padding: 14px 18px;
        border-radius: 8px;
        font-size: 13.5px;
        line-height: 1.8;
        margin-top: 15px;
    }
    .trend-bull {
        background-color: rgba(22, 163, 74, 0.12);
        border: 1px solid #16a34a;
        border-right: 6px solid #16a34a;
        color: #15803d;
        padding: 12px 18px;
        border-radius: 8px;
        font-size: 15px;
        font-weight: 700;
        margin-bottom: 14px;
    }
    .trend-bear {
        background-color: rgba(220, 38, 38, 0.12);
        border: 1px solid #dc2626;
        border-right: 6px solid #dc2626;
        color: #b91c1c;
        padding: 12px 18px;
        border-radius: 8px;
        font-size: 15px;
        font-weight: 700;
        margin-bottom: 14px;
    }
    .disclaimer-box {
        background-color: rgba(100, 116, 139, 0.1);
        border: 1px solid rgba(100, 116, 139, 0.3);
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 30px;
        font-size: 13px;
        line-height: 1.7;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)
EGX_STOCKS = {
    "COMI.CA": "البنك التجاري الدولي (CIB)",
    "TMGH.CA": "مجموعة طلعت مصطفى القابضة",
    "SWDY.CA": "السويدي إليكتريك",
    "HRHO.CA": "مجموعة إي إف جي القابضة",
    "FWRY.CA": "فوري لتكنولوجيا البنوك",
    "EAST.CA": "الشرقية للدخان",
    "MFPC.CA": "مصر لإنتاج الأسمدة (موبكو)",
    "ABUK.CA": "أبو قير للأسمدة",
    "ETEL.CA": "المصرية للاتصالات",
    "ORAS.CA": "أوراسكوم كونستراكشون",
    "HELI.CA": "مصر الجديدة للإسكان والتعمير",
    "PHDC.CA": "بالم هيلز للتعمير",
    "EFIH.CA": "إي فاينانس للاستثمارات المالية",
    "AMOC.CA": "الإسكندرية للزيوت المعدنية (أموك)",
    "SKPC.CA": "سيدي كرير للبتروكيماويات",
    "ISPH.CA": "ابن سينا فارما",
    "CLHO.CA": "مستشفى كليوباترا",
    "JUFO.CA": "جهينة للصناعات الغذائية",
    "EFID.CA": "إيديتا للصناعات الغذائية",
    "ORWE.CA": "النساجون الشرقيون",
    "GBCO.CA": "جي بي كورب (غبور)",
    "ADIB.CA": "مصرف أبوظبي الإسلامي",
    "CIEB.CA": "بنك كريدي أجريكول مصر",
    "FAIT.CA": "بنك فيصل الإسلامي (جنيه)",
    "HDBK.CA": "بنك التعمير والإسكان",
    "EXPA.CA": "البنك المصري لتنمية الصادرات",
    "CIRA.CA": "القاهرة للاستثمار والتنمية العقارية",
    "MASR.CA": "مدينة مصر للإسكان والتعمير",
    "EMFD.CA": "إعمار مصر للتنمية",
    "OCDI.CA": "السادس من أكتوبر (سوديك)",
    "ORHD.CA": "أوراسكوم للتنمية مصر",
    "BTFH.CA": "بلتون القابضة",
    "CCAP.CA": "القلعة للاستشارات المالية",
    "ASCM.CA": "أسيك للتعدين (أسكوم)",
    "EGAL.CA": "مصر للألومنيوم",
    "ALCN.CA": "الإسكندرية لتداول الحاويات",
    "CSAG.CA": "القناة للتوكيلات الملاحية",
    "MPRC.CA": "المصرية لمدينة الإنتاج الإعلامي",
    "RMDA.CA": "العاشر من رمضان (راميدا)",
    "MCQE.CA": "مصر للأسمنت - قنا",
    "ARCC.CA": "الأسمنت العربية",
    "SVCE.CA": "أسمنت جنوب الوادي",
    "POUL.CA": "القاهرة للدواجن",
    "ISMQ.CA": "الحديد والصلب للمناجم والمحاجر",
    "MPCO.CA": "المنصورة للدواجن",
    "AJWA.CA": "أجواء للصناعات الغذائية",
    "BINV.CA": "بي إنفستمنتس القابضة",
    "ATQA.CA": "عتاقة للصلب",
    "ZMID.CA": "زهراء المعادي للاستثمار",
    "ELSH.CA": "الشمس للإسكان والتعمير",
    "UNIT.CA": "المتحدة للإسكان والتعمير",
    "EHDR.CA": "المصريين للإسكان والتنمية",
    "ACAMD.CA": "العربية لإدارة وتطوير الأصول",
    "DSCW.CA": "دايس للملابس الجاهزة",
    "KABO.CA": "النصر للملابس والمنسوجات (كابو)",
    "SPIN.CA": "الإسكندرية للغزل والنسيج (سبينالكس)",
    "EGTS.CA": "المصرية للمنتجعات السياحية",
    "SDTI.CA": "شارم دريمز للاستثمار السياحي",
    "PHTV.CA": "بيراميزا للفنادق والقرى السياحية",
    "RACC.CA": "راية لخدمات مراكز الاتصالات",
    "RAYA.CA": "راية القابضة للاستثمارات المالية",
    "MTIE.CA": "إم إم جروب للصناعة والتجارة",
    "CNFN.CA": "كونتكت المالية القابضة",
    "OFH.CA": "أوراسكوم المالية القابضة",
    "OIH.CA": "أوراسكوم للاستثمار القابضة"
}

TRADES_FILE = "trades_log.csv"
# Trade log storage. On a public deployment every visitor would share one CSV on the server,
# so by default the log lives in the visitor's own session only. Set EGX_PERSIST_TRADES=1
# when running it on your own machine and you want the file on disk.
PERSIST_TRADES = os.environ.get("EGX_PERSIST_TRADES", "").strip().lower() in ("1", "true", "yes")
BASE_COLUMNS = ["تاريخ الإضافة", "الرمز", "اسم الشركة", "الاستراتيجية", "سعر الشراء", "وقف الخسارة", "الهدف"]

STRAT_BREAKOUT = "اختراق وزخم (Breakout & Momentum)"
STRAT_BOUNCE = "ارتداد آمن من الارتكاز (Pivot Bounce)"
def get_row_at(df_obj, pos=0):
    target = df_obj.tail(abs(pos)) if pos < 0 else df_obj.iloc[pos:pos+1]
    _, row_data = next(target.iterrows())
    return row_data

def _is_finite(val):
    """رقم حقيقي؟ (مش None ولا NaN ولا inf)"""
    try:
        return bool(pd.notna(val)) and math.isfinite(float(val))
    except (TypeError, ValueError):
        return False

def _drop_empty_bars(df_obj):
    """يشيل الشموع اللي من غير أسعار.

    ياهو بيرجّع شمعة فاضية (Open/High/Low/Close/Volume كلهم None) لليوم الحالي قبل
    ما الجلسة تبدأ أو في يوم إجازة. الشمعة دي بتخلّي «آخر سعر» NaN، وكل الحسابات
    اللي بعدها بتبقى NaN — فبنشيلها قبل أي حساب بدل ما نقع.
    """
    if df_obj is None or len(df_obj) == 0:
        return df_obj
    clean = df_obj.copy()
    for col in ("Open", "High", "Low", "Close", "Volume"):
        if col in clean.columns:
            clean[col] = pd.to_numeric(clean[col], errors="coerce")
    if "Volume" in clean.columns:
        clean["Volume"] = clean["Volume"].fillna(0.0)
    keep = pd.Series(True, index=clean.index)
    for col in ("Close", "High", "Low"):
        if col in clean.columns:
            keep &= clean[col].apply(_is_finite)
    return clean[keep]

def get_first_item(seq, fallback=None):
    return next(iter(seq), fallback)

def _empty_trades():
    return pd.DataFrame(columns=BASE_COLUMNS)

def _normalize_trades(df):
    if "الاستراتيجية" not in df.columns:
        df["الاستراتيجية"] = STRAT_BREAKOUT
    for col in BASE_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[BASE_COLUMNS]

def _store_trades(df):
    st.session_state["trades_df"] = _normalize_trades(df.copy())
    if PERSIST_TRADES:
        st.session_state["trades_df"].to_csv(TRADES_FILE, index=False, encoding="utf-8-sig")

def load_trades():
    if "trades_df" not in st.session_state:
        df = None
        if PERSIST_TRADES and os.path.exists(TRADES_FILE):
            try:
                df = pd.read_csv(TRADES_FILE)
            except Exception:
                df = None
        st.session_state["trades_df"] = _normalize_trades(df) if df is not None else _empty_trades()
    return st.session_state["trades_df"].copy()

def save_trade(ticker, name, entry, sl, target, strategy):
    df_t = load_trades()
    new_row = pd.DataFrame([{
        "تاريخ الإضافة": now_local().strftime("%Y-%m-%d %H:%M"),
        "الرمز": ticker,
        "اسم الشركة": name,
        "الاستراتيجية": strategy,
        "سعر الشراء": round(entry, 2),
        "وقف الخسارة": round(sl, 2),
        "الهدف": round(target, 2)
    }])
    df_t = pd.concat([df_t, new_row], ignore_index=True)
    _store_trades(df_t)

def format_time_diff(dt_past, dt_now):
    if pd.isna(dt_past):
        return "غير متاح"
    if getattr(dt_past, "tzinfo", None) is not None:
        dt_past = dt_past.tz_localize(None)
    diff = dt_now - dt_past
    total_mins = int(diff.total_seconds() // 60)
    if total_mins < 0:
        return "الآن"
    days = total_mins // (24 * 60)
    hours = (total_mins % (24 * 60)) // 60
    mins = total_mins % 60
    parts = []
    if days > 0:
        parts.append(f"{days} يوم")
    if hours > 0:
        parts.append(f"{hours} ساعة")
    if mins > 0 or not parts:
        parts.append(f"{mins} دقيقة")
    return "منذ " + " و ".join(parts)

def _is_daily_index(index):
    """شمعة يومية؟ (كل الشموع مختومة بمنتصف الليل، يعني مفيش ساعات في البيانات)"""
    try:
        stamps = pd.DatetimeIndex(index)
        if len(stamps) == 0:
            return False
        if stamps.tz is not None:
            stamps = stamps.tz_localize(None)
        return bool((stamps == stamps.normalize()).all())
    except Exception:
        return False


def _bars_since_text(n):
    """عمر الاختراق بعدد الشموع اليومية، مش بدقايق وساعات."""
    if n <= 0:
        return "شمعة الاختراق هي آخر شمعة"
    if n == 1:
        return "منذ جلسة واحدة"
    if n == 2:
        return "منذ جلستين"
    return f"منذ {n} جلسات"


def get_breakout_info(df_intra, pivot_val, r1_val):
    if df_intra is None or len(df_intra) < 2:
        return "غير متاح", "غير متاح"
    
    last_close = float(df_intra["Close"].iloc[-1])
    target_level = r1_val if last_close > r1_val else pivot_val
    
    breakout_dt = None
    for i in range(len(df_intra) - 1, 0, -1):
        curr_c = float(df_intra["Close"].iloc[i])
        prev_c = float(df_intra["Close"].iloc[i - 1])
        if curr_c > target_level and prev_c <= target_level:
            breakout_dt = df_intra.index[i]
            break
            
    if breakout_dt is None and last_close > target_level:
        above_bars = df_intra[df_intra["Close"] > target_level]
        if not above_bars.empty:
            breakout_dt = above_bars.index[0]
            
    if breakout_dt is not None:
        dt_clean = breakout_dt.tz_localize(None) if getattr(breakout_dt, "tzinfo", None) is not None else breakout_dt
        if _is_daily_index(df_intra.index):
            # شمعة يومية: وقتها مختوم بمنتصف الليل، فالساعات والدقايق اللي من الساعة دي
            # مش وقت حقيقي للاختراق. الأصدق نعد الشموع (الجلسات) من شمعة الاختراق.
            pos = int(df_intra.index.get_indexer([breakout_dt])[0])
            dt_str = dt_clean.strftime("%Y-%m-%d")
            diff_str = (_bars_since_text(len(df_intra) - 1 - pos) if pos >= 0
                        else format_time_diff(dt_clean, now_local()))
            return dt_str, diff_str
        dt_str = dt_clean.strftime("%Y-%m-%d %H:%M")
        diff_str = format_time_diff(dt_clean, now_local())
        return dt_str, diff_str
        
    return "لم يتحقق اختراق", "-"
def calculate_pivots(high, low, close, method="Classic"):
    p = (high + low + close) / 3
    rng = high - low
    if method == "Fibonacci":
        r1 = p + (0.382 * rng)
        r2 = p + (0.618 * rng)
        r3 = p + (1.000 * rng)
        s1 = p - (0.382 * rng)
        s2 = p - (0.618 * rng)
        s3 = p - (1.000 * rng)
    else:
        r1 = (2 * p) - low
        r2 = p + rng
        r3 = high + 2 * (p - low)
        s1 = (2 * p) - high
        s2 = p - rng
        s3 = low - 2 * (high - p)
        
    return {
        "P": round(p, 2),
        "R1": round(r1, 2), "R2": round(r2, 2), "R3": round(r3, 2),
        "S1": round(s1, 2), "S2": round(s2, 2), "S3": round(s3, 2)
    }

def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

DEFAULT_FEES = {
    "broker_pct": 0.1,     # عمولة الوسيط %
    "broker_fixed": 2.0,   # جنيه لكل أمر
    "egx_pct": 0.01,       # البورصة
    "mcdr_pct": 0.01,      # المقاصة والإيداع
    "fra_pct": 0.005,      # الرقابة المالية
    "fra_min": 1.0,        # حد أدنى للرقابة
    "ins_pct": 0.005,      # تأمين المخاطر
    "stamp_pct": 0.025,    # الدمغة (نفس الجلسة)
    "spread_piasters": 2.0,  # فرق السعر بين الشراء والبيع (قرش للسهم)
}

def side_cost(notional, fees):
    """تكلفة جانب واحد (شراء أو بيع) بالجنيه."""
    if notional <= 0:
        return 0.0
    pct = (fees["broker_pct"] + fees["egx_pct"] + fees["mcdr_pct"]
           + fees["fra_pct"] + fees["ins_pct"] + fees["stamp_pct"]) / 100.0
    fra_topup = max(0.0, fees["fra_min"] - notional * fees["fra_pct"] / 100.0)
    return notional * pct + fra_topup + fees["broker_fixed"]

def round_trip_cost(notional, fees, price=0.0):
    """تكلفة ذهاب وعودة: عمولات الجانبين + فرق السعر (سبريد) على عدد الأسهم."""
    cost = 2.0 * side_cost(notional, fees)
    if price and price > 0 and notional > 0:
        shares = notional / price
        cost += shares * fees.get("spread_piasters", 0.0) / 100.0
    return cost

def breakeven_move(price, notional, fees):
    """أقل حركة في سعر السهم (جنيه) تغطي التكلفة ذهاب وعودة."""
    if notional <= 0 or price <= 0:
        return 0.0
    return round_trip_cost(notional, fees, price) * price / notional

def position_size(capital, risk_pct, median_value, price):
    """قيمة الصفقة: رأس المال × النسبة، بحد أقصى 5% من متوسط قيمة التداول."""
    if not _is_finite(price) or price <= 0:
        return 0, 0.0
    want = capital * risk_pct / 100.0
    if _is_finite(median_value) and median_value > 0:
        want = min(want, 0.05 * median_value)
    if not _is_finite(want) or want <= 0:
        return 0, 0.0
    shares = int(want // price)
    return shares, shares * price

@st.cache_data(ttl=900)
def fetch_all_stocks_parallel(tickers_dict, timeframe_choice="Daily"):
    results = {}
    fetch_time = now_local().strftime("%Y-%m-%d | %I:%M:%S %p")
    fallback_count = 0

    def fetch_single(item):
        ticker, name = item
        df_intraday = None
        df_daily = None
        source_used = "Yahoo Finance"
        fell_back = False

        try:
            stock = yf.Ticker(ticker)
            df_d = stock.history(period="2mo")
            if timeframe_choice == "15m":
                df_i = stock.history(period="10d", interval="15m")
                if len(df_i) >= 15 and len(df_d) >= 2:
                    df_intraday = df_i
                    df_daily = df_d
                elif len(df_d) >= 15:
                    # Yahoo returns one bar per session for EGX, not real 15m bars.
                    df_intraday = df_d
                    df_daily = df_d
                    fell_back = True
            else:
                if len(df_d) >= 15:
                    df_intraday = df_d
                    df_daily = df_d
        except Exception:
            pass

        if df_intraday is not None and df_daily is not None and len(df_intraday) >= 15 and len(df_daily) >= 2:
            df_intraday = df_intraday.copy()
            # أي سعر راجع كنص أو فاضي يتحول NaN بدل ما يوقع الحساب كله
            df_intraday['Close'] = pd.to_numeric(df_intraday['Close'], errors='coerce')
            if 'Volume' in df_intraday.columns:
                df_intraday['Volume'] = pd.to_numeric(df_intraday['Volume'], errors='coerce').fillna(0.0)
            df_intraday['RSI'] = calculate_rsi(df_intraday['Close'], 14)
            df_intraday['EMA20'] = df_intraday['Close'].ewm(span=20, adjust=False).mean()
            df_intraday['Vol_Avg10'] = df_intraday['Volume'].rolling(window=10).mean().shift(1)
            return ticker, (name, df_intraday, df_daily, source_used, fell_back)

        return ticker, None

    with ThreadPoolExecutor(max_workers=4) as executor:
        for ticker, data in executor.map(fetch_single, tickers_dict.items()):
            if data is not None:
                results[ticker] = data
                if data[4]:
                    fallback_count += 1

    return results, fetch_time, fallback_count
def render_tv_widget(ticker_full, height=520):
    """Official TradingView advanced-chart embed (display only, 15-min delayed for EGX)."""
    tv_symbol = "EGX:" + str(ticker_full).replace(".CA", "")
    widget_html = f"""
        <div class="tradingview-widget-container" style="height:{height}px;width:100%">
          <div class="tradingview-widget-container__widget" style="height:{height}px;width:100%"></div>
          <script type="text/javascript"
            src="https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js" async>
          {{
          "symbol": "{tv_symbol}",
          "interval": "15",
          "timezone": "Africa/Cairo",
          "theme": "light",
          "style": "1",
          "locale": "en",
          "hide_side_toolbar": false,
          "allow_symbol_change": true,
          "withdateranges": true,
          "details": false,
          "calendar": false,
          "studies": [],
          "autosize": false,
          "width": "100%",
          "height": {height}
          }}
          </script>
        </div>
        """
    components.html(widget_html, height=height, scrolling=False)

st.sidebar.title("⚡ EGX Analyzer Pro")

if st.sidebar.button("🔄 تحديث الأسعار الآن (Refresh)", width="stretch", type="primary"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")

timeframe_opt = st.sidebar.radio(
    "⏱️ الإطار الزمني للبيانات (Timeframe):",
    ["Daily", "15m"],
    format_func=lambda x: "يومي (Daily)" if x == "Daily" else "لحظي 15 دقيقة (لو متاح)"
)

pivot_method = st.sidebar.selectbox(
    "📐 معادلة الحساب (Pivot Formula):",
    ["Classic", "Fibonacci"]
)

if pivot_method == "Classic":
    st.sidebar.markdown("""
    <div class="info-card-sidebar">
        <strong>📘 المعادلة الكلاسيكية (Classic):</strong><br>
        الأكثر استخداماً في المضاربة اليومية بالبورصة المصرية؛ تعتمد على مضاعفة الفارق بين نقطة الارتكاز وأعلى/أدنى سعر لتحديد مستويات اختراق واضحة وسريعة.
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
    <div class="info-card-sidebar">
        <strong>📙 معادلة فيبوناتشي (Fibonacci):</strong><br>
        تعتمد على النسب الذهبية (<strong>38.2%</strong>، <strong>61.8%</strong>، <strong>100%</strong>) من مدى حركة السعر؛ تعطي مستويات ارتداد أكثر دقة وهدوءاً في الأسهم ذات التذبذب العالي.
    </div>
    """, unsafe_allow_html=True)

with st.sidebar.expander("💸 رأس المال والتكلفة", expanded=True):
    capital = st.number_input("رأس المال (جنيه):", min_value=1000, value=10000, step=1000)
    risk_pct = st.number_input("نسبة رأس المال في الصفقة %:", min_value=1, max_value=100, value=100, step=5)
    st.caption("🔧 الأرقام دي **افتراضات** من جدول رسوم منشور، مش من حسابك عند وسيطك. "
               "غيّرها بأرقام وسيطك الحقيقية قبل ما تعتمد على أي صفقة.")
    f_broker = st.number_input("عمولة الوسيط % (افتراض):", min_value=0.0, value=0.1, step=0.01, format="%.3f")
    f_fixed = st.number_input("ثابت لكل أمر — جنيه (افتراض):", min_value=0.0, value=2.0, step=1.0)
    f_stamp = st.number_input("الدمغة % — نفس الجلسة (افتراض):", min_value=0.0, value=0.025, step=0.005, format="%.3f")
    f_spread = st.number_input("فرق السعر شراء/بيع — قرش (افتراض):", min_value=0.0, value=2.0, step=0.5)
    FEES_UNCONFIRMED = (
        abs(float(f_broker) - DEFAULT_FEES["broker_pct"]) < 1e-9
        and abs(float(f_fixed) - DEFAULT_FEES["broker_fixed"]) < 1e-9
        and abs(float(f_stamp) - DEFAULT_FEES["stamp_pct"]) < 1e-9
    )
    if FEES_UNCONFIRMED:
        st.caption("⚠️ لسه شغال على الأرقام الافتراضية — أي ✅ في الجداول يتحسب **مشروط** لحد ما تدخل أرقام وسيطك.")

FEES = dict(DEFAULT_FEES)
FEES["broker_pct"] = float(f_broker)
FEES["broker_fixed"] = float(f_fixed)
FEES["stamp_pct"] = float(f_stamp)
FEES["spread_piasters"] = float(f_spread)

custom_ticker = st.sidebar.text_input(
    "🔍 بحث سريع عن أي سهم إضافي:",
    placeholder="اكتب رمز السهم واضغط Enter..."
).strip().upper()

active_stocks = EGX_STOCKS.copy()
if custom_ticker:
    formatted_ticker = custom_ticker if custom_ticker.endswith(".CA") else f"{custom_ticker}.CA"
    if formatted_ticker not in active_stocks:
        active_stocks[formatted_ticker] = f"سهم مخصص ({custom_ticker.replace('.CA', '')})"

saved_trades_df = load_trades()
for t_code in saved_trades_df["الرمز"].unique():
    full_t = f"{t_code}.CA" if not str(t_code).endswith(".CA") else str(t_code)
    if full_t not in active_stocks:
        active_stocks[full_t] = f"سهم مسجل ({t_code})"

with st.spinner("جاري سحب البيانات من ياهو فاينانس..."):
    raw_market_data, last_update_time, fallback_count = fetch_all_stocks_parallel(active_stocks, timeframe_opt)

summary_list = []
hist_dict = {}
active_source = "TradingView (15m)"

skipped_tickers = []

for ticker, (name, df_intra, df_day, src_used, _fell_back) in raw_market_data.items():
    df_intra = _drop_empty_bars(df_intra)
    df_day = _drop_empty_bars(df_day)
    if len(df_intra) >= 2 and len(df_day) >= 2:
        prev_day = get_row_at(df_day, -2)
        curr_bar = get_row_at(df_intra, -1)
        last_close = round(float(curr_bar['Close']), 2)
        if not _is_finite(last_close) or last_close <= 0:
            skipped_tickers.append(f"{ticker.replace('.CA', '')} ({name})")
            continue

        active_source = src_used
        hist_dict[ticker] = df_intra

        last_bar_time = df_intra.tail(1).index.strftime("%Y-%m-%d %H:%M").tolist().pop()

        pivots = calculate_pivots(prev_day['High'], prev_day['Low'], prev_day['Close'], pivot_method)
        prev_close = float(prev_day['Close'])
        change_pct = round(((last_close - prev_close) / prev_close) * 100, 2) if prev_close > 0 else 0.0
        dist_to_r1 = round(((pivots["R1"] - last_close) / last_close) * 100, 2) if last_close > 0 else 0.0
        dist_from_pivot = (round(((last_close - pivots["P"]) / pivots["P"]) * 100, 2)
                           if _is_finite(pivots["P"]) and pivots["P"] > 0 else 0.0)
        rsi_val = round(float(curr_bar['RSI']), 1) if _is_finite(curr_bar['RSI']) else 50.0

        vol_curr = float(curr_bar['Volume']) if _is_finite(curr_bar['Volume']) else 0.0
        vol_avg = float(curr_bar['Vol_Avg10']) if _is_finite(curr_bar['Vol_Avg10']) and curr_bar['Vol_Avg10'] > 0 else vol_curr
        vol_ratio = round(vol_curr / vol_avg, 2) if vol_avg > 0 else 1.0
        
        if vol_ratio >= 1.5:
            vol_status = f"مرتفع جداً 🔥 ({vol_ratio}x)"
        elif vol_ratio >= 1.1:
            vol_status = f"عالي 📈 ({vol_ratio}x)"
        elif vol_ratio >= 0.7:
            vol_status = f"متوسط ➖ ({vol_ratio}x)"
        else:
            vol_status = f"قليل 📉 ({vol_ratio}x)"
            
        status = "صاعد 🟢" if last_close > pivots["P"] else "هابط 🔴"
        
        if last_close > pivots["P"] and vol_ratio >= 1.3:
            smart_signal = "اختراق بسيولة عالية 🚀"
        elif rsi_val <= 32:
            smart_signal = "تشبع بيعي (ارتداد) 💎"
        elif rsi_val >= 72:
            smart_signal = "تشبع شرائي (حذر) ⚠️"
        elif last_close > pivots["P"]:
            smart_signal = "إيجابي أعلى الارتكاز ✅"
        else:
            smart_signal = "سلبي أدنى الارتكاز 🔻"

        bo_time, bo_diff = get_breakout_info(df_intra, pivots["P"], pivots["R1"])

        median_value = float((df_day["Close"] * df_day["Volume"]).tail(20).median())
        if not _is_finite(median_value):
            median_value = 0.0
        target_lvl = pivots["R1"] if last_close < pivots["R1"] else pivots["R2"]
        target_move = max(0.0, round(float(target_lvl) - last_close, 4))
        shares_n, pos_value = position_size(capital, risk_pct, median_value, last_close)
        rt_cost_n = round_trip_cost(pos_value, FEES, last_close)
        net_target_n = shares_n * target_move - rt_cost_n
        be_move_n = breakeven_move(last_close, pos_value, FEES)
        zero_vol = vol_curr <= 0
        spread_cost_n = shares_n * FEES.get("spread_piasters", 0.0) / 100.0
        if net_target_n <= 0:
            cover_n = "❌"
        elif FEES_UNCONFIRMED or net_target_n <= spread_cost_n:
            cover_n = "⚠️ مشروط"
        else:
            cover_n = "✅"

        summary_list.append({
            "الرمز": ticker.replace(".CA", ""),
            "اسم الشركة": name,
            "آخر سعر": last_close,
            "التغير %": change_pct,
            "الاتجاه": status,
            "حجم التداول": vol_status,
            "RSI": rsi_val,
            "الإشارة الفنية": smart_signal,
            "الهدف R1 %": dist_to_r1,
            "S3": pivots["S3"], "S2": pivots["S2"], "S1": pivots["S1"],
            "Pivot": pivots["P"],
            "R1": pivots["R1"], "R2": pivots["R2"], "R3": pivots["R3"],
            "نسبة السيولة": vol_ratio,
            "البعد عن الارتكاز %": dist_from_pivot,
            "توقيت الشمعة": last_bar_time,
            "توقيت الاختراق": bo_time,
            "منذ الاختراق": bo_diff,
            "حركة الهدف (قرش)": round(target_move * 100, 1),
            "الأسهم": shares_n,
            "قيمة الصفقة": round(pos_value),
            "التعادل (قرش)": round(be_move_n * 100, 1),
            "صافي الهدف (جنيه)": round(net_target_n, 1),
            "يغطي التكلفة": cover_n,
            "حجم اليوم": "⚠️ صفر" if zero_vol else "",
            "ticker_full": ticker
        })
    else:
        skipped_tickers.append(f"{ticker.replace('.CA', '')} ({name})")

df_summary = pd.DataFrame(summary_list)

_COL_ORDER = ["الرمز", "اسم الشركة", "آخر سعر", "صافي الهدف (جنيه)", "يغطي التكلفة", "حجم اليوم", "حركة الهدف (قرش)",
              "الأسهم", "قيمة الصفقة", "التغير %", "الاتجاه", "حجم التداول", "RSI", "الإشارة الفنية",
              "الهدف R1 %", "التعادل (قرش)", "S3", "S2", "S1", "Pivot", "R1", "R2", "R3",
              "نسبة السيولة", "البعد عن الارتكاز %", "توقيت الشمعة", "توقيت الاختراق", "منذ الاختراق", "ticker_full"]
df_summary = df_summary[[c for c in _COL_ORDER if c in df_summary.columns]]

if df_summary.empty:
    st.error("تعذر تحميل أي سعر صالح من ياهو فاينانس دلوقتي — مفيش ولا سهم رجع بشمعة فيها سعر إغلاق رقمي. "
             "ده معناه إن مصدر البيانات نفسه مش راجع أسعار في الوقت الحالي، مش مشكلة في جهازك. "
             "جرّب زر «تحديث الأسعار» بعد شوية.")
    if skipped_tickers:
        st.caption("الأسهم اللي رجعت من غير سعر: " + "، ".join(skipped_tickers))
    st.stop()

if skipped_tickers:
    st.warning("⚠️ **متعذر حساب " + str(len(skipped_tickers)) + " سهم** — ياهو رجّع لهم بيانات فاضية أو غير رقمية "
               "(مفيش سعر إغلاق صالح في آخر شمعة): " + "، ".join(skipped_tickers) +
               ". باقي الأسهم محسوبة عادي تحت.")
symbols_list = df_summary["الرمز"].tolist()
first_symbol = get_first_item(symbols_list)

if "active_symbol" not in st.session_state:
    st.session_state["active_symbol"] = first_symbol

if "active_strategy" not in st.session_state:
    st.session_state["active_strategy"] = STRAT_BREAKOUT

if custom_ticker:
    clean_custom = custom_ticker.replace(".CA", "")
    if clean_custom in symbols_list and st.session_state.get("last_custom") != clean_custom:
        st.session_state["active_symbol"] = clean_custom
        st.session_state["last_custom"] = clean_custom

if st.session_state["active_symbol"] not in symbols_list:
    st.session_state["active_symbol"] = first_symbol

name_map = dict(zip(df_summary["الرمز"], df_summary["اسم الشركة"]))

sidebar_choice = st.sidebar.selectbox(
    f"📈 اختر السهم ({len(df_summary)} سهم متاح):",
    options=symbols_list,
    index=symbols_list.index(st.session_state["active_symbol"]),
    format_func=lambda x: f"{x} - {name_map.get(x, '')}"
)

if sidebar_choice != st.session_state["active_symbol"]:
    st.session_state["active_symbol"] = sidebar_choice
    st.rerun()

selected_short = st.session_state["active_symbol"]
st.markdown(
    '<h1 dir="rtl" style="font-size:2.05rem; margin-bottom:0.4rem; padding:0;">'
    '📊 منصة التحليل الفني للبورصة المصرية '
    '<span dir="ltr" style="font-size:1.25rem;">EGX Analyzer Pro</span></h1>',
    unsafe_allow_html=True,
)

latest_bar_dt = get_row_at(df_summary[df_summary["الرمز"] == selected_short], 0)["توقيت الشمعة"]

if timeframe_opt == "15m" and fallback_count:
    st.warning(
        f"⚠️ ياهو مش بيوفر شموع ١٥ دقيقة للبورصة المصرية — بيرجع شمعة واحدة لكل جلسة. "
        f"البيانات المعروضة يومية لـ {fallback_count} سهم من {len(raw_market_data)}."
    )

try:
    _bar_age_days = (now_local() - pd.to_datetime(latest_bar_dt)).days
except Exception:
    _bar_age_days = 0
if _bar_age_days >= 3:
    st.error(f"⚠️ آخر شمعة عند ياهو من {_bar_age_days} يوم — الأسعار المعروضة مش محدثة، راجعها قبل أي قرار. "
             f"وكل الأرقام محسوبة على شمعة يومية مغلقة: دي مراجعة تكلفة تقديرية، مش إشارة دخول.")
st.markdown(f"""
<div class="timestamp-bar">
    📡 <strong>المصدر:</strong> {active_source} &nbsp;|&nbsp; 🕒 <strong>آخر سحب:</strong> <span dir="ltr">{last_update_time}</span> &nbsp;|&nbsp; 🕯️ <strong>آخر شمعة:</strong> <span dir="ltr">{latest_bar_dt}</span> &nbsp;|&nbsp; 📊 <strong>السهم المحدد:</strong> {selected_short}
</div>
""", unsafe_allow_html=True)
st.caption("🔎 **البيانات يومية ومغلقة، مش لحظية.** أي هدف أو «تغطية تكلفة» في الصفحة دي حساب تقديري على آخر شمعة — "
           "مش توصية ولا إشارة دخول حية. راجع السعر اللحظي عند وسيطك قبل أي صفقة.")

hot_stocks = df_summary[(df_summary["نسبة السيولة"] >= 1.5) & (df_summary["الاتجاه"] == "صاعد 🟢")]
if not hot_stocks.empty:
    hot_list = " ، ".join(hot_stocks["الرمز"].head(8).tolist())
    st.info(f"🔥 **رادار السيولة ({timeframe_opt}):** أسهم صاعدة تشهد تدفق سيولة أعلى من 1.5 ضعف المتوسط: **{hot_list}**")

tab1, tab2, tab3, tab5 = st.tabs([
    "📈 الشارت والمستويات", 
    "⚡ رادار صفقات T+0 السريعة",
    "📋 رادار السوق (Pivot & Volume)", 
    "📑 تقرير سجل الصفقات"
])

with tab1:
    row = get_row_at(df_summary[df_summary["الرمز"] == selected_short], 0)
    df_chart = hist_dict[row["ticker_full"]]
    
    frame_label = "Daily (ياهو)" if (timeframe_opt == "15m" and fallback_count) else timeframe_opt
    st.subheader(f"📌 {row['اسم الشركة']} ({selected_short}) — فريم {frame_label}")
    
    if row["آخر سعر"] > row["Pivot"]:
        st.markdown(f"""
        <div class="trend-bull">
            📈 اتجاه السهم: <strong>صاعد (إيجابي)</strong> — السعر ({row['آخر سعر']}) أعلى نقطة الارتكاز ({row['Pivot']}) &nbsp;|&nbsp; 📊 الفوليوم: <strong>{row['حجم التداول']}</strong> &nbsp;|&nbsp; ⚡ RSI: <strong>{row['RSI']}</strong> &nbsp;|&nbsp; 💡 {row['الإشارة الفنية']}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="trend-bear">
            📉 اتجاه السهم: <strong>هابط (سلبي)</strong> — السعر ({row['آخر سعر']}) أدنى نقطة الارتكاز ({row['Pivot']}) &nbsp;|&nbsp; 📊 الفوليوم: <strong>{row['حجم التداول']}</strong> &nbsp;|&nbsp; ⚡ RSI: <strong>{row['RSI']}</strong> &nbsp;|&nbsp; 💡 {row['الإشارة الفنية']}
        </div>
        """, unsafe_allow_html=True)
    
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("آخر سعر", f"{row['آخر سعر']} EGP", f"{row['التغير %']}%")
    c2.metric("نقطة الارتكاز (P)", f"{row['Pivot']}")
    if row["الهدف R1 %"] >= 0:
        c3.metric("المقاومة R1", f"{row['R1']}", f"{row['الهدف R1 %']}%")
    else:
        c3.metric("المقاومة R1", f"{row['R1']}", "السعر فوق R1", delta_color="off")
    c4.metric("المقاومة R2", f"{row['R2']}")
    c5.metric("الدعم S1", f"{row['S1']}")
    c6.metric("حجم التداول", f"{row['نسبة السيولة']}x", "مقارنة بالمتوسط")

    _pos = float(row["قيمة الصفقة"])
    _sh = int(row["الأسهم"])
    _rt = round_trip_cost(_pos, FEES, float(row["آخر سعر"]))
    _be = float(row["التعادل (قرش)"])
    _net = float(row["صافي الهدف (جنيه)"])
    _spread_cost = _sh * FEES.get("spread_piasters", 0.0) / 100.0
    _cond = _net > 0 and (FEES_UNCONFIRMED or _net <= _spread_cost)
    _cover_txt = "أقل من التكلفة" if _net <= 0 else ("مشروط بالافتراضات" if _cond else "يغطي التكلفة")
    _cover_col = "inverse" if _net <= 0 else ("off" if _cond else "normal")
    cc1, cc2, cc3, cc4 = st.columns(4)
    cc1.metric("قيمة الصفقة", f"{_pos:,.0f} EGP", f"{_sh:,} سهم", delta_color="off")
    cc2.metric("تكلفة ذهاب وعودة", f"{_rt:,.1f} EGP", f"{(round(_rt / _pos * 100, 2) if _pos else 0)}%", delta_color="off")
    cc3.metric("حركة التعادل", f"{_be:,.1f} قرش", "أقل من كده خسارة", delta_color="off")
    cc4.metric("صافي الهدف R1/R2", f"{_net:,.0f} EGP", _cover_txt, delta_color=_cover_col)
    st.caption(
        f"التكلفة على {FEES['broker_pct']}% عمولة + {FEES['broker_fixed']:.0f} ج لكل أمر + رسوم البورصة والمقاصة "
        f"والرقابة والتأمين + دمغة {FEES['stamp_pct']}%. قيمة الصفقة محدودة بـ 5% من متوسط قيمة التداول اليومي. "
        f"عدّل الأرقام من الشريط الجانبي. «مشروط» معناها إن الهدف بيغطي التكلفة بالأرقام الافتراضية بس "
        f"(سبريد أو رسوم لسه مش مؤكدة)، مش بأرقام وسيطك."
    )
    if _net <= 0:
        st.warning("⚠️ الهدف على السهم ده مش بيغطي تكلفة الصفقة — الحركة المطلوبة أكبر من المسافة للهدف.")

    fig = make_subplots(
        rows=3, cols=1, shared_xaxes=True, 
        vertical_spacing=0.04, row_heights=[0.60, 0.18, 0.22]
    )

    fig.add_trace(go.Candlestick(
        x=df_chart.index, open=df_chart['Open'], high=df_chart['High'],
        low=df_chart['Low'], close=df_chart['Close'], name="السعر",
        increasing_line_color='#16a34a', decreasing_line_color='#dc2626'
    ), row=1, col=1)

    if 'EMA20' in df_chart.columns:
        fig.add_trace(go.Scatter(
            x=df_chart.index, y=df_chart['EMA20'], mode='lines',
            line=dict(color='#f59e0b', width=1.5), name="EMA 20"
        ), row=1, col=1)

    vol_colors = ['#16a34a' if c >= o else '#dc2626' for c, o in zip(df_chart['Close'], df_chart['Open'])]
    fig.add_trace(go.Bar(
        x=df_chart.index, y=df_chart['Volume'], marker_color=vol_colors, name="الحجم", opacity=0.85
    ), row=2, col=1)

    if 'RSI' in df_chart.columns:
        fig.add_trace(go.Scatter(
            x=df_chart.index, y=df_chart['RSI'], mode='lines',
            line=dict(color='#7c3aed', width=2), name="RSI (14)"
        ), row=3, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="#dc2626", line_width=1, row=3, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#16a34a", line_width=1, row=3, col=1)

    levels = [
        ("R3", row["R3"], "#991b1b", "dot"),
        ("R2", row["R2"], "#dc2626", "dash"),
        ("R1", row["R1"], "#ef4444", "solid"),
        ("P", row["Pivot"], "#1d4ed8", "solid"),
        ("S1", row["S1"], "#16a34a", "solid"),
        ("S2", row["S2"], "#15803d", "dash"),
        ("S3", row["S3"], "#166534", "dot"),
    ]

    for lbl, val, clr, dsh in levels:
        fig.add_hline(
            y=val, line_dash=dsh, line_color=clr, line_width=1.8,
            annotation_text=f" {lbl}: {val} ",
            annotation_position="right",
            annotation_font=dict(color="#ffffff", size=10.5, family="IBM Plex Sans Arabic"),
            annotation_bgcolor=clr,
            row=1, col=1
        )

    fig.update_layout(
        font=dict(family="IBM Plex Sans Arabic, sans-serif", size=11),
        height=720,
        margin=dict(l=10, r=90, t=15, b=10),
        xaxis_rangeslider_visible=False,
        showlegend=False
    )
    fig.update_xaxes(type="date", tickformat="%d %b", nticks=12)
    fig.update_yaxes(title_text="السعر (EGP)", row=1, col=1)
    fig.update_yaxes(title_text="الحجم", row=2, col=1)
    fig.update_yaxes(dict(title_text="RSI (14)", range=list((0, 100))), row=3, col=1)

    st.plotly_chart(fig, width="stretch")

    st.markdown("#### 📺 شارت TradingView — ١٥ دقيقة")
    st.caption(
        "شارت تريدنج فيو الرسمي، بيتحرك مع السهم المختار. متأخر ١٥ دقيقة، وللعرض بس — "
        "مش بيرجّع أرقام للبرنامج. الحسابات فوق كلها من بيانات ياهو اليومية."
    )
    render_tv_widget(row["ticker_full"])
    st.caption(f"[افتح الشارت على تريدنج فيو](https://www.tradingview.com/chart/?symbol=EGX:{selected_short})")
if "table_reset_id" not in st.session_state:
    st.session_state["table_reset_id"] = 0
if "last_clicked_table" not in st.session_state:
    st.session_state["last_clicked_table"] = ""

def render_interactive_table(df_to_show, table_key, styler_obj=None, strategy_label=None):
    target_obj = styler_obj if styler_obj is not None else df_to_show.style.format(precision=2)
    dynamic_key = f"{table_key}_{st.session_state['table_reset_id']}"
    
    event = st.dataframe(
        target_obj,
        width="stretch",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        key=dynamic_key
    )
    try:
        selected_rows_list = list(event.selection.rows)
        if len(selected_rows_list) > 0:
            selected_row_idx = int(get_first_item(selected_rows_list, 0))
            clicked_ticker = str(get_row_at(df_to_show, selected_row_idx)["الرمز"])
            need_rerun = False
            if clicked_ticker != st.session_state["active_symbol"]:
                st.session_state["active_symbol"] = clicked_ticker
                need_rerun = True
            if strategy_label is not None and st.session_state.get("active_strategy") != strategy_label:
                st.session_state["active_strategy"] = strategy_label
                need_rerun = True
            if need_rerun:
                st.session_state["last_clicked_table"] = table_key
                st.session_state["table_reset_id"] += 1
                st.rerun()
    except Exception:
        pass

with tab2:
    st.subheader("⚡ رادار المضاربة اللحظية السريعة (T+0 Scalping Radar)")
    st.caption("💡 **تلميح:** عند الضغط على أي سهم في جدول **الاختراق والزخم** أو **الارتداد الآمن من الارتكاز**، يتم تحديد السهم واستراتيجيته تلقائياً في صندوق الحفظ بالأسفل (الأرقام محسوبة لسهم واحد).")
    st.warning("⛔ **دي مش إشارات دخول.** كل الأرقام تحت محسوبة على شمعة يومية مغلقة، مش على سعر لحظي، "
               "وهي مراجعة تكلفة تقديرية: بتقولك الصفقة بتغطي عمولة وسيطك المفترضة ولا لأ — مش إن السهم فرصة شراء دلوقتي. "
               "✅ بيغطي التكلفة بأرقامك، ⚠️ مشروط بيغطيها على افتراضات (سبريد أو رسوم لسه مش مؤكدة)، ❌ مش بيغطيها.")

    active_t0_row = get_row_at(df_summary[df_summary["الرمز"] == selected_short], 0)
    current_strat = st.session_state.get("active_strategy", STRAT_BREAKOUT)
    
    t0_entry = float(active_t0_row["آخر سعر"])
    t0_target = float(active_t0_row["R1"]) if t0_entry < float(active_t0_row["R1"]) else float(active_t0_row["R2"])
    if t0_target <= t0_entry:
        t0_target = round(t0_entry * 1.02, 2)
        
    if current_strat == STRAT_BOUNCE:
        t0_sl = float(active_t0_row["S1"])
    else:
        t0_sl = float(active_t0_row["Pivot"]) if t0_entry > float(active_t0_row["Pivot"]) else float(active_t0_row["S1"])
        
    if t0_sl >= t0_entry:
        t0_sl = round(t0_entry * 0.985, 2)

    with st.container(border=True):
        st.markdown(f"**⚡ تنفيذ وحفظ صفقة T+0 للسهم المحدد: `{selected_short}` — {active_t0_row['اسم الشركة']}**")
        
        q_strat_col, q1, q2, q3, q4 = st.columns([1.6, 1.0, 1.0, 1.0, 1.3])
        strat_options = [STRAT_BREAKOUT, STRAT_BOUNCE]
        default_strat_idx = strat_options.index(current_strat) if current_strat in strat_options else 0
        
        selected_strat_box = q_strat_col.selectbox(
            "الاستراتيجية:",
            options=strat_options,
            index=default_strat_idx,
            key=f"t0_strat_{selected_short}_{default_strat_idx}"
        )
        if selected_strat_box != st.session_state.get("active_strategy"):
            st.session_state["active_strategy"] = selected_strat_box
            st.rerun()

        q_entry = q1.number_input("سعر الدخول:", value=t0_entry, step=0.05, key=f"t0_e_{selected_short}_{selected_strat_box}")
        q_target = q2.number_input("الهدف اللحظي:", value=t0_target, step=0.05, key=f"t0_t_{selected_short}_{selected_strat_box}")
        q_sl = q3.number_input("وقف الخسارة:", value=t0_sl, step=0.05, key=f"t0_s_{selected_short}_{selected_strat_box}")
        
        gain_egp = round(q_target - q_entry, 2)
        gain_pct = round((gain_egp / q_entry) * 100, 2) if q_entry > 0 else 0.0
        loss_egp = round(q_entry - q_sl, 2)
        loss_pct = round((loss_egp / q_entry) * 100, 2) if q_entry > 0 else 0.0
        
        st.caption(f"💰 **تقدير السهم الواحد:** المكسب المتوقع: **+{gain_egp} EGP** (+{gain_pct}%) &nbsp;|&nbsp; الخسارة المحتملة: **-{loss_egp} EGP** (-{loss_pct}%)")

        _qty = int((capital * risk_pct / 100.0) // q_entry) if q_entry > 0 else 0
        _notional = _qty * q_entry
        _rt_t0 = round_trip_cost(_notional, FEES, q_entry)
        _net_t0 = _qty * (q_target - q_entry) - _rt_t0
        _be_t0 = breakeven_move(q_entry, _notional, FEES) * 100
        st.caption(
            f"🧾 على **{_qty:,}** سهم (صفقة {_notional:,.0f} ج): التكلفة **{_rt_t0:,.1f} ج** — "
            f"التعادل عند **{_be_t0:,.1f} قرش** — الصافي عند الهدف **{_net_t0:,.0f} ج**"
            + (" ⚠️ الهدف أصغر من التكلفة" if _net_t0 <= 0 else
               (" — ⚠️ مشروط بالافتراضات (سبريد/رسوم لسه مش مؤكدة)"
                if (FEES_UNCONFIRMED or _net_t0 <= _qty * FEES.get("spread_piasters", 0.0) / 100.0) else ""))
        )

        q4.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if q4.button(f"💾 حفظ صفقة {selected_short}", type="primary", width="stretch"):
            if q_target > q_entry and q_sl < q_entry:
                save_trade(selected_short, active_t0_row["اسم الشركة"], q_entry, q_sl, q_target, strategy=selected_strat_box)
                st.success(f"تم حفظ صفقة **{selected_short}** ضمن استراتيجية **{selected_strat_box}** في تقرير سجل الصفقات!")
            else:
                st.error("تأكد أن الهدف أعلى من الدخول والوقف أقل من الدخول.")

    st.markdown("---")
    st.markdown("### 1️⃣ أفضل الخيارات الفنية (T+0) — استراتيجية الاختراق والزخم (Breakout & Momentum)")
    base_momentum = df_summary[
        (df_summary["الاتجاه"] == "صاعد 🟢") &
        (df_summary["نسبة السيولة"] >= 1.0) &
        (df_summary["RSI"] < 68)
    ]
    t0_momentum_df = base_momentum[
        (base_momentum["صافي الهدف (جنيه)"] > 0) & (base_momentum["حجم اليوم"] == "")
    ].sort_values(by="نسبة السيولة", ascending=False).head(6)
    if len(base_momentum) > len(t0_momentum_df):
        st.caption(f"استُبعد {len(base_momentum) - len(t0_momentum_df)} سهم: هدفهم أصغر من تكلفة الصفقة أو حجم تداولهم صفر.")

    if t0_momentum_df.empty:
        if len(base_momentum):
            st.info("فيه أسهم صاعدة بسيولة كويسة، بس هدفها مش بيغطي تكلفة الصفقة — مش مناسبة للـT+0 بالعمولة الحالية.")
        else:
            st.info("لا توجد أسهم صاعدة بسيولة أعلى من المتوسط (1.0x) حالياً في هذه الجلسة.")
    else:
        mom_rows = []
        for _, m_row in t0_momentum_df.iterrows():
            curr_p = float(m_row["آخر سعر"])
            target_lvl = float(m_row["R1"]) if curr_p < float(m_row["R1"]) else float(m_row["R2"])
            stop_lvl = float(m_row["Pivot"]) if curr_p > float(m_row["Pivot"]) else float(m_row["S1"])
            
            profit_amt = round(target_lvl - curr_p, 2)
            profit_pct = round((profit_amt / curr_p) * 100, 2) if curr_p > 0 else 0.0
            loss_amt = round(curr_p - stop_lvl, 2)
            loss_pct = round((loss_amt / curr_p) * 100, 2) if curr_p > 0 else 0.0

            mom_rows.append({
                "الرمز": m_row["الرمز"],
                "اسم الشركة": m_row["اسم الشركة"],
                "آخر سعر": curr_p,
                "صافي الهدف (جنيه)": m_row["صافي الهدف (جنيه)"],
                "حركة الهدف (قرش)": m_row["حركة الهدف (قرش)"],
                "توقيت شمعة الاختراق": m_row["توقيت الاختراق"],
                "منذ شمعة الاختراق": m_row["منذ الاختراق"],
                "حجم التداول": m_row["حجم التداول"],
                "RSI": m_row["RSI"],
                "الهدف اللحظي": target_lvl,
                "المكسب المتوقع (سهم)": f"+{profit_amt} ج ({profit_pct}%)",
                "وقف الخسارة": stop_lvl,
                "الخسارة المحتملة (سهم)": f"-{loss_amt} ج ({loss_pct}%)"
            })
        mom_df_clean = pd.DataFrame(mom_rows).reset_index(drop=True)
        render_interactive_table(mom_df_clean, "t0_mom_table", strategy_label=STRAT_BREAKOUT)
        st.caption("عمود «منذ شمعة الاختراق» بيعد الشموع (الجلسات) من شمعة الاختراق لآخر شمعة مغلقة. "
                   "«شمعة الاختراق هي آخر شمعة» معناها الاختراق حصل في آخر جلسة مغلقة، مش إن الصفقة شغالة من ساعات.")

    st.markdown("---")

    st.markdown("### 2️⃣ أفضل الخيارات الفنية (T+0) — استراتيجية الارتداد الآمن من الارتكاز (Pivot Bounce)")
    base_bounce = df_summary[
        (df_summary["الاتجاه"] == "صاعد 🟢") &
        (df_summary["البعد عن الارتكاز %"] >= 0.0) &
        (df_summary["البعد عن الارتكاز %"] <= 2.2) &
        (df_summary["RSI"] >= 40) &
        (df_summary["RSI"] <= 62) &
        (df_summary["التغير %"] >= 0)
    ]
    t0_bounce_df = base_bounce[
        (base_bounce["صافي الهدف (جنيه)"] > 0) & (base_bounce["حجم اليوم"] == "")
    ].sort_values(by="البعد عن الارتكاز %", ascending=True).head(6)
    if len(base_bounce) > len(t0_bounce_df):
        st.caption(f"استُبعد {len(base_bounce) - len(t0_bounce_df)} سهم: هدفهم أصغر من تكلفة الصفقة أو حجم تداولهم صفر.")

    if t0_bounce_df.empty:
        if len(base_bounce):
            st.info("فيه أسهم قريبة من الارتكاز، بس هدفها مش بيغطي تكلفة الصفقة — مش مناسبة للـT+0 بالعمولة الحالية.")
        else:
            st.info("لا توجد أسهم قريبة من نقطة الارتكاز بشروط الأمان المثالية حالياً.")
    else:
        bounce_rows = []
        for _, b_row in t0_bounce_df.iterrows():
            curr_p = float(b_row["آخر سعر"])
            target_b = float(b_row["R1"]) if curr_p < float(b_row["R1"]) else float(b_row["R2"])
            stop_b = float(b_row["S1"])
            
            profit_amt = round(target_b - curr_p, 2)
            profit_pct = round((profit_amt / curr_p) * 100, 2) if curr_p > 0 else 0.0
            loss_amt = round(curr_p - stop_b, 2)
            loss_pct = round((loss_amt / curr_p) * 100, 2) if curr_p > 0 else 0.0

            bounce_rows.append({
                "الرمز": b_row["الرمز"],
                "اسم الشركة": b_row["اسم الشركة"],
                "آخر سعر": curr_p,
                "صافي الهدف (جنيه)": b_row["صافي الهدف (جنيه)"],
                "حركة الهدف (قرش)": b_row["حركة الهدف (قرش)"],
                "نقطة الارتكاز": b_row["Pivot"],
                "بعد السعر عن الارتكاز %": b_row["البعد عن الارتكاز %"],
                "RSI": b_row["RSI"],
                "الهدف (R1/R2)": target_b,
                "المكسب المتوقع (سهم)": f"+{profit_amt} ج ({profit_pct}%)",
                "وقف الخسارة (S1)": stop_b,
                "الخسارة المحتملة (سهم)": f"-{loss_amt} ج ({loss_pct}%)"
            })
        bounce_df_clean = pd.DataFrame(bounce_rows).reset_index(drop=True)
        render_interactive_table(bounce_df_clean, "t0_bounce_table", strategy_label=STRAT_BOUNCE)
        st.caption("عمود «بعد السعر عن الارتكاز %» نسبة سعرية: 0.76 يعني السعر أعلى نقطة الارتكاز بـ 0.76%. "
                   "ده مش مدة زمنية ولا ساعات.")

    st.markdown("---")

    st.markdown("### 3️⃣ أسهم يُفضل تجنبها في الـ T+0 حالياً (رغم صعودها)")
    avoid_df = df_summary[
        (df_summary["الاتجاه"] == "صاعد 🟢") &
        ((df_summary["نسبة السيولة"] < 0.45) | (df_summary["RSI"] >= 68) | (df_summary["التغير %"] < 0))
    ].head(8)

    if not avoid_df.empty:
        avoid_rows = []
        for _, a_row in avoid_df.iterrows():
            reasons = []
            if a_row["نسبة السيولة"] < 0.45:
                reasons.append(f"سيولة ضعيفة جداً ({a_row['نسبة السيولة']}x) تصعّب الخروج السريع")
            if a_row["RSI"] >= 68:
                reasons.append(f"تشبع شرائي مرتفع (RSI = {a_row['RSI']})")
            if a_row["التغير %"] < 0:
                reasons.append(f"تغير لحظي سلبي ({a_row['التغير %']}%)")
            avoid_rows.append({
                "الرمز": a_row["الرمز"],
                "اسم الشركة": a_row["اسم الشركة"],
                "آخر سعر": a_row["آخر سعر"],
                "حجم التداول": a_row["حجم التداول"],
                "RSI": a_row["RSI"],
                "حجم اليوم": a_row["حجم اليوم"],
                "سبب التجنب في T+0": " + ".join(reasons)
            })
        avoid_df_clean = pd.DataFrame(avoid_rows).reset_index(drop=True)
        render_interactive_table(avoid_df_clean, "t0_avoid_table")

    st.markdown("""
    <div class="t0-rules-box">
        <strong>📌 الخلاصة وقواعد المضاربة اللحظية (T+0) على هذه الشاشة:</strong><br>
        1. <strong>قاعدة السيولة أولاً:</strong> في السوق المصري، السهم ذو الفوليوم الأقل من <code>0.7x</code> قد يرتفع بصفقات صغيرة لكنه يحبس المضارب عند البيع؛ امنح الأولوية دائماً للأسهم ذات السيولة الأعلى.<br>
        2. <strong>قاعدة القرب من الارتكاز:</strong> أفضل نقطة دخول في صفقات الارتداد هي عندما يكون السعر قريباً جداً من <code>Pivot</code> (فارق أقل من <code>1.5%</code>) ليكون وقف الخسارة قريباً ومحدداً.<br>
        3. <strong>قاعدة RSI المثالي:</strong> استهدف الأسهم التي يتراوح فيها <code>RSI</code> بين <strong>45 و 60</strong>، وتجنب الدخول الجديد عندما يتجاوز <strong>68</strong>.<br>
        4. <strong>الانضباط اللحظي:</strong> لا تحوّل صفقة <code>T+0</code> خاسرة إلى استثمار طويل الأجل؛ كسر مستوى الارتكاز أو الدعم المحدد هو إشارة خروج فورية.
    </div>
    """, unsafe_allow_html=True)

with tab3:
    st.subheader(f"📋 رادار البورصة المصرية الشامل ({pivot_method} Pivots — {timeframe_opt})")
    st.caption("🔎 الأرقام دي حساب تكلفة على شمعة يومية مغلقة، مش إشارة دخول. ✅ بيغطي التكلفة، ⚠️ مشروط بالافتراضات، ❌ مش بيغطيها.")
    st.caption("💡 **تلميح:** اضغط على أي صف في الجدول بالأسفل ليتم اختيار السهم تلقائياً في القائمة الجانبية وإلغاء أي تحديد سابق.")
    
    col_f1, col_f2 = st.columns(2)
    filter_opt = col_f1.radio("تصفية حسب الاتجاه:", ["الكل", "صاعد 🟢", "هابط 🔴"], horizontal=True)
    vol_filter = col_f2.radio("تصفية حسب حجم التداول (Volume):", ["جميع الأحجام", "سيولة مرتفعة 🔥 / عالية 📈", "سيولة قليلة 📉"], horizontal=True)
    
    table_df = df_summary.drop(columns=["ticker_full", "توقيت الشمعة", "نسبة السيولة", "البعد عن الارتكاز %",
                                       "توقيت الاختراق", "منذ الاختراق", "التعادل (قرش)"]).reset_index(drop=True)
    if filter_opt != "الكل":
        table_df = table_df[table_df["الاتجاه"] == filter_opt].reset_index(drop=True)
    if vol_filter == "سيولة مرتفعة 🔥 / عالية 📈":
        table_df = table_df[table_df["حجم التداول"].str.contains("مرتفع|عالي")].reset_index(drop=True)
    elif vol_filter == "سيولة قليلة 📉":
        table_df = table_df[table_df["حجم التداول"].str.contains("قليل")].reset_index(drop=True)

    def style_table(val):
        if isinstance(val, str):
            if "صاعد" in val or "مرتفع" in val or "اختراق" in val: return "color: #16a34a; font-weight: bold;"
            if "هابط" in val or "سلبي" in val: return "color: #dc2626; font-weight: bold;"
            if "عالي" in val or "تشبع بيعي" in val: return "color: #2563eb; font-weight: bold;"
        return ""

    radar_styler = (
        table_df.style
        .map(style_table)
        .background_gradient(subset=["S1", "S2", "S3"], cmap="Greens", low=0.25, high=0.55)
        .background_gradient(subset=["R1", "R2", "R3"], cmap="Reds", low=0.25, high=0.55)
        .format(precision=2)
    )
    render_interactive_table(table_df, "radar_table_select", radar_styler)
with tab5:
    st.subheader("📑 التقرير الإحصائي الشامل للصفقات المسجلة")
    
    with st.expander("📤 استيراد صفقات من ملف Excel أو CSV خارجي (Import)"):
        st.caption("يدعم الملفات التي تحتوي على الأعمدة: `الرمز`، `سعر الشراء`، `وقف الخسارة`، `الهدف` (واختيارياً: `تاريخ الإضافة`، `اسم الشركة`، `الاستراتيجية`).")
        uploaded_file = st.file_uploader("اختر ملف الصفقات (.xlsx أو .csv):", type=["csv", "xlsx", "xls"], key="import_trades_uploader")
        if uploaded_file is not None:
            if st.button("📥 دمج واستيراد الصفقات الآن", type="primary"):
                try:
                    if uploaded_file.name.endswith(".csv"):
                        imp_df = pd.read_csv(uploaded_file)
                    else:
                        imp_df = pd.read_excel(uploaded_file)
                    
                    imp_df.columns = [str(c).strip() for c in imp_df.columns]
                    if "تاريخ ووقت الإضافة" in imp_df.columns and "تاريخ الإضافة" not in imp_df.columns:
                        imp_df.rename(columns={"تاريخ ووقت الإضافة": "تاريخ الإضافة"}, inplace=True)
                        
                    required_cols = {"الرمز", "سعر الشراء", "وقف الخسارة", "الهدف"}
                    if not required_cols.issubset(set(imp_df.columns)):
                        st.error(f"الملف ينقصه بعض الأعمدة الأساسية المطلوبة: {required_cols}")
                    else:
                        current_df = load_trades()
                        added_count = 0
                        for _, r_imp in imp_df.iterrows():
                            sym_imp = str(r_imp["الرمز"]).strip().upper().replace(".CA", "")
                            if not sym_imp or sym_imp == "NAN":
                                continue
                            dt_imp = str(r_imp["تاريخ الإضافة"]).strip() if "تاريخ الإضافة" in imp_df.columns and pd.notna(r_imp["تاريخ الإضافة"]) else now_local().strftime("%Y-%m-%d %H:%M")
                            name_imp = str(r_imp["اسم الشركة"]).strip() if "اسم الشركة" in imp_df.columns and pd.notna(r_imp["اسم الشركة"]) else EGX_STOCKS.get(f"{sym_imp}.CA", sym_imp)
                            strat_imp = str(r_imp["الاستراتيجية"]).strip() if "الاستراتيجية" in imp_df.columns and pd.notna(r_imp["الاستراتيجية"]) else STRAT_BREAKOUT
                            entry_imp = round(float(r_imp["سعر الشراء"]), 2)
                            sl_imp = round(float(r_imp["وقف الخسارة"]), 2)
                            target_imp = round(float(r_imp["الهدف"]), 2)
                            
                            is_dup = (
                                (current_df["الرمز"].astype(str) == sym_imp) &
                                (current_df["تاريخ الإضافة"].astype(str) == dt_imp) &
                                (current_df["سعر الشراء"] == entry_imp)
                            ).any()
                            
                            if not is_dup:
                                new_r = pd.DataFrame([{
                                    "تاريخ الإضافة": dt_imp,
                                    "الرمز": sym_imp,
                                    "اسم الشركة": name_imp,
                                    "الاستراتيجية": strat_imp,
                                    "سعر الشراء": entry_imp,
                                    "وقف الخسارة": sl_imp,
                                    "الهدف": target_imp
                                }])
                                current_df = pd.concat([current_df, new_r], ignore_index=True)
                                added_count += 1
                                
                        _store_trades(current_df)
                        st.success(f"تم استيراد ودمج **{added_count}** صفقة جديدة بنجاح!")
                        st.rerun()
                except Exception as e:
                    st.error(f"حدث خطأ أثناء قراءة الملف: {e}")
    trades_df = load_trades()

    if trades_df.empty:
        st.info("لا توجد صفقات مسجلة حتى الآن. يمكنك اختيار أي سهم وحفظ صفقته من تبويب **(⚡ رادار صفقات T+0 السريعة)** أو استيراد ملف Excel من الأعلى.")
    else:
        evaluated_rows = []
        wins_count = 0
        losses_count = 0
        open_count = 0

        for _, t_row in trades_df.iterrows():
            sym = str(t_row["الرمز"])
            full_sym = f"{sym}.CA" if not sym.endswith(".CA") else sym
            entry_dt = pd.to_datetime(t_row["تاريخ الإضافة"], errors="coerce")
            strat_name = str(t_row["الاستراتيجية"]) if pd.notna(t_row["الاستراتيجية"]) else STRAT_BREAKOUT
            
            entry = float(t_row["سعر الشراء"])
            sl = float(t_row["وقف الخسارة"])
            target = float(t_row["الهدف"])
            
            status_label = "مفتوحة (جارية) ⏳"
            curr_p = entry

            if full_sym in hist_dict:
                stock_df = hist_dict[full_sym].copy()
                if stock_df.index.tz is not None:
                    stock_df.index = stock_df.index.tz_localize(None)
                curr_p = round(float(get_row_at(stock_df, -1)["Close"]), 2)
                
                if pd.notna(entry_dt):
                    future_bars = stock_df[stock_df.index > entry_dt]
                else:
                    future_bars = pd.DataFrame()
                
                if not future_bars.empty:
                    for _, s_row in future_bars.iterrows():
                        if float(s_row["Low"]) <= sl:
                            status_label = "خاسرة (وقف خسارة) ❌"
                            break
                        elif float(s_row["High"]) >= target:
                            status_label = "ناجحة (تحقق الهدف) ✅"
                            break
                else:
                    if curr_p != entry:
                        if curr_p >= target:
                            status_label = "ناجحة (تحقق الهدف) ✅"
                        elif curr_p <= sl:
                            status_label = "خاسرة (وقف خسارة) ❌"

            if "ناجحة" in status_label:
                wins_count += 1
            elif "خاسرة" in status_label:
                losses_count += 1
            else:
                open_count += 1

            current_pnl_amt = round(curr_p - entry, 2)
            current_pnl_pct = round(((curr_p - entry) / entry) * 100, 2) if entry > 0 else 0.0

            evaluated_rows.append({
                "تاريخ ووقت الإضافة": t_row["تاريخ الإضافة"],
                "الرمز": sym,
                "اسم الشركة": t_row["اسم الشركة"],
                "الاستراتيجية": strat_name,
                "سعر الشراء": entry,
                "وقف الخسارة": sl,
                "الهدف": target,
                "السعر الحالي": curr_p,
                "الربح/الخسارة (جنيه)": current_pnl_amt,
                "العائد الحالي %": current_pnl_pct,
                "حالة الصفقة": status_label
            })

        total_trades = len(evaluated_rows)
        closed_trades = wins_count + losses_count
        win_rate_total = round((wins_count / total_trades) * 100, 1) if total_trades > 0 else 0.0
        loss_rate_total = round((losses_count / total_trades) * 100, 1) if total_trades > 0 else 0.0
        win_rate_closed = round((wins_count / closed_trades) * 100, 1) if closed_trades > 0 else 0.0

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        k1.metric("إجمالي الصفقات", f"{total_trades}")
        k2.metric("صفقات ناجحة ✅", f"{wins_count}", f"{win_rate_total}% من الإجمالي")
        k3.metric("صفقات خاسرة ❌", f"{losses_count}", f"-{loss_rate_total}% من الإجمالي", delta_color="inverse")
        k4.metric("صفقات مفتوحة ⏳", f"{open_count}")
        k5.metric("نسبة النجاح (المغلقة)", f"{win_rate_closed}%")
        k6.metric("نسبة الخسارة (المغلقة)", f"{round(100 - win_rate_closed, 1) if closed_trades > 0 else 0.0}%")

        st.markdown("<br>", unsafe_allow_html=True)

        eval_df = pd.DataFrame(evaluated_rows)

        def style_trade_status(val):
            if isinstance(val, str):
                if "ناجحة" in val: return "color: #16a34a; font-weight: bold;"
                if "خاسرة" in val: return "color: #dc2626; font-weight: bold;"
                if "مفتوحة" in val: return "color: #d97706; font-weight: bold;"
            return ""

        st.dataframe(
            eval_df.style
            .map(style_trade_status, subset=["حالة الصفقة"])
            .format(precision=2),
            width="stretch",
            hide_index=True
        )

        col_btn1, col_btn2 = st.columns(2)
        csv_export = eval_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        col_btn1.download_button(
            label="📥 تحميل التقرير بصيغة Excel / CSV",
            data=csv_export,
            file_name=f"EGX_Trades_Report_{now_local().strftime('%Y-%m-%d')}.csv",
            mime="text/csv"
        )
        if col_btn2.button("🗑️ مسح سجل الصفقات بالكامل"):
            _store_trades(_empty_trades())
            st.rerun()

st.markdown("""
<div class="disclaimer-box">
    ⚠️ <strong>إخلاء مسؤولية (Disclaimer):</strong><br>
    جميع البيانات والمستويات السعرية ومؤشرات التحليل الفني المعروضة في منصة <strong>EGX Analyzer Pro</strong> هي لأغراض تعليمية واسترشادية فقط، ولا تُعد بأي حال من الأحوال توصية مباشرة بالبيع أو الشراء. التداول في سوق الأوراق المالية ينطوي على مخاطر عالية، وقرارك الاستثماري هو مسؤوليتك الشخصية الكاملة.
</div>
""", unsafe_allow_html=True)
