from pathlib import Path
import base64
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
st.set_page_config(page_title="Zippto · Night Owl", page_icon="🌙",
                   layout="wide", initial_sidebar_state="auto")

if "mobile_sidebar_open" not in st.session_state:
    st.session_state.mobile_sidebar_open = False

def toggle_mobile_sidebar():
    st.session_state.mobile_sidebar_open = not st.session_state.mobile_sidebar_open

def close_mobile_sidebar():
    st.session_state.mobile_sidebar_open = False

NAVY = "#14283F"
TEAL = "#007F86"
GOLD = "#D4A843"
RED  = "#C0392B"

# ─────────────────────────────────────────────────────────────────────────────
#  CSS — written to match reference screenshot exactly
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ═══ RESET & CHROME ══════════════════════════════════════════ */
*{box-sizing:border-box;margin:0;padding:0}
[data-testid="stToolbar"],
#MainMenu,footer{display:none!important}
[data-testid="stApp"]{background:#F2F6F8!important}
[data-testid="stAppViewContainer"]{background:#F2F6F8!important}
.block-container{padding:0!important;max-width:100%!important}
[data-testid="stMainBlockContainer"]{
  background:#F2F6F8!important;
  padding:4px 18px 6px!important;
}
/* kill ALL vertical gaps in main */
[data-testid="stVerticalBlock"]{gap:8px!important}
[data-testid="stHorizontalBlock"]{gap:8px!important}

/* ═══ SIDEBAR ═════════════════════════════════════════════════ */
section[data-testid="stSidebar"]{
  background:linear-gradient(180deg,#0A1E2E 0%,#0D2638 70%,#091C2A 100%)!important;
  min-width:220px!important;max-width:220px!important;
  border-right:1px solid rgba(255,255,255,.04)!important;
}
[data-testid="stSidebarContent"]{
  padding:0!important;
  overflow:hidden!important;
  height:100vh!important;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:0!important;padding:0!important}
[data-testid="stSidebarContent"]>div>div{
  padding:0 12px 8px!important;
  gap:0!important;
  overflow:hidden!important;
  display:flex!important;
  flex-direction:column!important;
  height:100%!important;
}
/* Kill Streamlit's default ~60px top padding on sidebar */
[data-testid="stSidebarContent"]>div{
  margin-top:0!important;
  padding-top:0!important;
}
[data-testid="stSidebarContent"] [data-testid="stVerticalBlock"]:first-child{
  padding-top:0!important;
  margin-top:0!important;
}
/* Hide Streamlit's native sidebar header bar that adds blank space at top */
[data-testid="stSidebarHeader"]{
  display:none!important;
  height:0!important;
  min-height:0!important;
  padding:0!important;
  margin:0!important;
}
/* ── BRAND ── */
.brand{
  display:flex;align-items:center;gap:12px;
  padding:20px 0 16px;
  border-bottom:1px solid rgba(255,255,255,.08);
  margin-bottom:0;
}
.brand-icon{
  width:38px;height:38px;border-radius:10px;flex-shrink:0;
  background:linear-gradient(135deg,#1EC8C0,#0A8A8F);
  display:flex;align-items:center;justify-content:center;
  font-size:18px;font-weight:900;color:#0A1E2E;
}
.brand-text .brand-name{
  font-size:17px;font-weight:700;color:#fff;line-height:1.2;letter-spacing:-.3px}
.brand-text .brand-sub{
  font-size:9px;font-weight:600;letter-spacing:1.6px;
  color:#3A7A8E;text-transform:uppercase;margin-top:3px}

/* ── SECTION LABEL ── */
.sb-sec,.sb-filter-head{
  display:block;font-size:9px;font-weight:700;letter-spacing:2.2px;
  color:#2A5F70;text-transform:uppercase;padding:14px 0 6px;margin:0;
}
.sb-filter-head{
  border-top:1px solid rgba(255,255,255,.07);
  margin-top:14px;padding-top:14px;
}

/* ── NAV LINKS ── */
.sb-nav{padding:0;margin:0;flex:1}
.sb-nav a{
  display:flex;align-items:center;gap:10px;
  padding:11px 10px;border-radius:6px;
  font-size:14px;font-weight:400;color:#7AAEC0;
  text-decoration:none;margin-bottom:3px;
  transition:background .12s,color .12s;line-height:1.3;
}
.sb-nav a:hover{background:rgba(255,255,255,.07);color:#D0EEF4}
.sb-nav a.active{
  background:rgba(14,100,110,.4);
  border-left:3px solid #1EC8C0;padding-left:7px;
  color:#fff;font-weight:600;
}
.sb-nav a .nav-icon{font-size:14px;flex-shrink:0;width:16px;text-align:center}
.sb-nav a .nav-label{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* ── FILTER WIDGETS ── */
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{
  font-size:11px!important;font-weight:500!important;
  color:#4A8898!important;margin:0 0 3px!important;line-height:1.3!important}
[data-testid="stSidebar"] .stSelectbox{margin-bottom:6px!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{
  background:#091C2A!important;
  border:1px solid #1A3A50!important;
  border-radius:6px!important;
  min-height:34px!important;
  height:34px!important;
  padding:0 10px!important;
  align-items:center!important;
}
[data-testid="stSidebar"] [data-baseweb="select"] [class*="singleValue"],
[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] span{
  color:#88B8C8!important;font-size:12px!important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg{
  width:14px!important;height:14px!important;color:#4A8898!important;
}

/* ── NAV BUTTONS (st.button styled as nav links) ── */
[data-testid="stSidebar"] [data-testid="stButton"]{
  margin:1px 0!important;padding:0!important;display:block!important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button{
  all:unset!important;
  display:block!important;
  width:100%!important;
  padding:9px 10px!important;border-radius:6px!important;
  font-size:13.5px!important;font-weight:400!important;
  color:#7AAEC0!important;cursor:pointer!important;
  transition:background .12s,color .12s!important;
  line-height:1.3!important;
  box-sizing:border-box!important;
  text-align:left!important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
  background:rgba(255,255,255,.07)!important;color:#D0EEF4!important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
  background:rgba(14,100,110,.4)!important;
  border-left:3px solid #1EC8C0!important;
  padding-left:7px!important;
  color:#fff!important;font-weight:600!important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button *{
  display:inline!important;
  font-size:13.5px!important;
  color:inherit!important;
  line-height:1.3!important;
  text-align:left!important;
  vertical-align:middle!important;
}
[data-testid="stSidebar"] [data-testid="stIconMaterial"]{display:none!important}
/* ═══ HERO ════════════════════════════════════════════════════ */
.hero{
  background:linear-gradient(100deg,#0C2838 0%,#0A6472 55%,#0C7278 100%);
  border-radius:10px;
  padding:8px 20px;
  display:flex;align-items:center;justify-content:space-between;
  margin-bottom:12px;
}
.hero .ey{font-size:8px;letter-spacing:2px;color:#40B8B4;font-weight:700;text-transform:uppercase;margin-bottom:2px}
.hero h1{font-size:20px;font-weight:800;color:#fff;margin:0 0 2px;letter-spacing:-.5px;line-height:1.1}
.hero p{font-size:10px;color:#88C4CA;margin:0}
.hero img{height:80px;width:auto;opacity:.95;flex-shrink:0}

/* ═══ KPI CARDS ═══════════════════════════════════════════════ */
.krow{display:flex;gap:10px;margin:10px 0 14px}
.kc{
  flex:1;background:#fff;
  border:1px solid #DCE8EC;border-radius:12px;
  padding:12px 14px 10px;
  position:relative;overflow:hidden;
  box-shadow:0 2px 8px rgba(14,36,52,.07);
}
/* colored top accent bar */
.kc::before{
  content:'';position:absolute;top:0;left:0;right:0;height:3px;
  background:var(--kc,#007F86);border-radius:12px 12px 0 0;
}
.kc-top{display:flex;align-items:center;gap:8px;margin-bottom:7px}
.kc-icon{
  width:26px;height:26px;border-radius:7px;flex-shrink:0;
  display:flex;align-items:center;justify-content:center;font-size:13px;
  background:color-mix(in srgb,var(--kc,#007F86) 14%,#fff);
}
.kc-label{font-size:10.5px;font-weight:600;color:#2C3E50;line-height:1.2}
.kc-val{font-size:22px;font-weight:800;color:#0D2435;letter-spacing:-.6px;line-height:1.1;margin-bottom:3px}
.kc-hint{font-size:9.5px;color:#4A6070}
/* negative/alert card */
.kc.kc-neg{background:linear-gradient(130deg,#4A1620,#7A2831);border-color:#8B2E38}
.kc.kc-neg .kc-label{color:#F4C8CE}
.kc.kc-neg .kc-val{color:#fff;font-size:24px}
.kc.kc-neg .kc-hint{color:#E8ACB4}
.kc.kc-neg .kc-icon{background:rgba(255,255,255,.18)}
/* gold value */
.kc.kc-gold .kc-val{color:#7A5000}

/* ═══ CHART PANELS — keyed containers ════════════════════════ */
/* Primary: keyed class selector */
[class*="st-key-chart_card_"] {
  background-color: #FFFFFF !important;
  border: 1px solid #C8D6DC !important;
  border-radius: 12px !important;
  padding: 14px !important;
  box-shadow: 0 1px 6px rgba(14,36,52,.06) !important;
}
/* Fallback: Streamlit border wrapper */
[data-testid="stVerticalBlockBorderWrapper"]{
  background:#FFFFFF!important;
  border:1px solid #C8D6DC!important;
  border-radius:12px!important;
  box-shadow:0 1px 6px rgba(14,36,52,.06)!important;
}
.pt{font-size:14px;font-weight:700;color:#0D2435;letter-spacing:-.3px;margin-bottom:2px}
.ps{font-size:10px;color:#3D5466;margin-bottom:4px}

/* ═══ INSIGHT ══════════════════════════════════════════════════ */
.ins{
  background:#D0E8EB;
  border-left:3px solid #007F86;
  border-radius:0 5px 5px 0;
  padding:8px 14px;
  font-size:12.5px;color:#0D2C38;line-height:1.5;
  margin-top:4px;
}

/* ═══ TABLE ════════════════════════════════════════════════════ */
.ct{width:100%;border-collapse:collapse;font-size:11px;color:#182C38}
.ct thead th{
  text-align:left;font-weight:700;color:#fff;
  padding:10px 12px;border-bottom:2px solid #006970;
  background:#007F86}
.ct tbody td{padding:10px 12px;border-bottom:1px solid #E4EEF2}
.ct tbody tr:last-child td{border-bottom:none}
.ct tbody tr:hover td{background:#F2F8FA}

/* plotly no padding */
[data-testid="stPlotlyChart"]{padding:0!important}
[data-testid="stPlotlyChart"]>div{padding:0!important}
[data-testid="stCaptionContainer"]{font-size:9px!important}

/* ═══ INLINE DRILL FILTER (compact selectbox inside card header) ═ */
.st-key-chart_card_city_drilldown [data-baseweb="select"]>div,
[data-testid="stVerticalBlockBorderWrapper"] [data-baseweb="select"]>div{
  min-height:30px!important;height:30px!important;
  padding:0 8px!important;border-radius:6px!important;
  border:1px solid #C8D8DE!important;background:#F5F9FA!important;
}
.st-key-chart_card_city_drilldown [data-baseweb="select"] [class*="singleValue"],
[data-testid="stVerticalBlockBorderWrapper"] [data-baseweb="select"] [class*="singleValue"]{
  font-size:11px!important;color:#0D2435!important;
}
.st-key-chart_card_city_drilldown [data-baseweb="select"] svg,
[data-testid="stVerticalBlockBorderWrapper"] [data-baseweb="select"] svg{
  width:13px!important;height:13px!important;
}
.st-key-chart_card_city_drilldown .stSelectbox,
[data-testid="stVerticalBlockBorderWrapper"] .stSelectbox{margin-bottom:0!important;}

/* ═══ BONUS ANALYSIS — slider cards compact ══════════════════ */
.st-key-chart_card_be_slider,
.st-key-chart_card_cost_slider{
  padding:10px 14px 8px!important;
}
.st-key-chart_card_be_slider [data-testid="stSlider"],
.st-key-chart_card_cost_slider [data-testid="stSlider"]{
  padding-top:4px!important;padding-bottom:4px!important;
  margin-bottom:0!important;
}

[data-testid="stHeader"]{background:transparent!important}
/* ═══ MOBILE ══════════════════════════════════════════════════ */
@media (max-width:480px){
  [data-testid="stHeader"]{pointer-events:none!important}
  .krow{flex-wrap:wrap}
  .kc{flex:1 1 calc(50% - 5px);min-width:140px}
  .hero h1{font-size:16px!important}
  .hero img{height:40px!important}
  [data-testid="stMainBlockContainer"]{padding:4px 8px 4px!important}
  [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important}
  .st-key-mobile_sidebar_toggle,
  .st-key-mobile_sidebar_close{display:block!important}
  .st-key-mobile_sidebar_toggle button,
  .st-key-mobile_sidebar_close button{
    min-height:40px!important;
    touch-action:manipulation!important;
  }
  /* Use app-owned controls because Streamlit hides its sidebar toggle on mobile. */
  section[data-testid="stSidebar"]{
    display:block!important;
    width:85vw!important;min-width:85vw!important;max-width:85vw!important;
    position:fixed!important;z-index:999!important;
    height:100vh!important;height:100dvh!important;top:0!important;left:0!important;
    transform:translateX(-100%)!important;
    visibility:hidden!important;
    transition:transform .2s ease,visibility .2s ease!important;
  }
  [data-testid="stSidebarHeader"]{
    display:none!important;
  }
  .st-key-mobile_sidebar_toggle{margin-bottom:8px!important}
  .st-key-mobile_sidebar_close{margin:8px 0!important}
}
@media (min-width:481px){
  .st-key-mobile_sidebar_toggle,
  .st-key-mobile_sidebar_close{display:none!important}
}
@media (max-width:480px){
  [data-testid="stSidebarContent"]{
    height:100vh!important;
    height:100dvh!important;
    overflow-x:hidden!important;
    overflow-y:auto!important;
    -webkit-overflow-scrolling:touch;
  }
  [data-testid="stSidebarContent"]>div>div{
    height:auto!important;
    min-height:100%!important;
    overflow:visible!important;
  }
  [data-testid="stSidebar"] [data-testid="stButton"] button{
    pointer-events:auto!important;
    touch-action:manipulation!important;
  }
}
@media (max-width:420px){
  .krow{flex-wrap:wrap}
  .kc{flex:1 1 100%;min-width:0}
  .hero{flex-direction:column;align-items:flex-start;gap:6px}
  .hero img{height:32px!important}
  .hero h1{font-size:15px!important}
  [data-testid="stMainBlockContainer"]{padding:4px 6px!important}
  [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:6px!important}
  .ct{font-size:10px}
  .ct thead th,.ct tbody td{padding:7px 8px}
  [class*="st-key-chart_card_"],[data-testid="stVerticalBlockBorderWrapper"]{
    padding:10px!important;
  }
}
</style>
""", unsafe_allow_html=True)

if st.session_state.mobile_sidebar_open:
    st.markdown("""
    <style>
    @media (max-width:480px){
      section[data-testid="stSidebar"]{
        display:block!important;
        transform:translateX(0)!important;
        visibility:visible!important;
      }
    }
    </style>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  DATA LOAD
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data
def load():
    return (pd.read_csv(ROOT/"data/zippto_public_metrics.csv"),
            pd.read_csv(ROOT/"data/zippto_repeat_lookup.csv", dtype=str),
            pd.read_csv(ROOT/"data/data_quality.csv"),
            pd.read_csv(ROOT/"data/experiment_effects.csv"))

data, repeats, quality, effects = load()

PAGES = ["Overview", "Unit economics", "Service & retention", "Experiment", "Data quality", "Bonus Analysis"]
FULL  = {
    "Overview":            "Executive Overview",
    "Unit economics":      "Unit Economics",
    "Service & retention": "Service & Retention",
    "Experiment":          "Experiment",
    "Data quality":        "Data Quality",
    "Bonus Analysis":      "Bonus Analysis",
}
SUBS = {
    "Overview":            "Launch performance and delivery economics",
    "Unit economics":      "Contribution after operating costs",
    "Service & retention": "Delivery reliability and repeat night ordering",
    "Experiment":          "Free delivery versus control · full launch window",
    "Data quality":        "Raw-to-clean reconciliation · all 16 weeks",
    "Bonus Analysis":      "Break-even pricing · city profitability · cost sensitivity",
}

if "pg" not in st.session_state:
    st.session_state.pg = "Overview"
if "drill_city_click" not in st.session_state:
    st.session_state.drill_city_click = None

page = st.session_state.pg

# ─────────────────────────────────────────────────────────────────────────────
#  SIDEBAR  — brand + nav + filters all inside sidebar
# ─────────────────────────────────────────────────────────────────────────────
art = base64.b64encode((ROOT/"assets/night_delivery.png").read_bytes()).decode()

with st.sidebar:
    st.button("Close menu", key="mobile_sidebar_close",
              use_container_width=True, on_click=close_mobile_sidebar)

    # ── Brand ──────────────────────────────────────────────────
    st.markdown(
        '<div class="brand">'
        '  <div class="brand-icon">Z</div>'
        '  <div class="brand-text">'
        '    <div class="brand-name">Night Owl</div>'
        '    <div class="brand-sub">Zippto / Analytics</div>'
        '  </div>'
        '</div>',
        unsafe_allow_html=True)

    # ── Nav ────────────────────────────────────────────────────
    NAV_ICONS = {
        "Overview":            "📊",
        "Unit economics":      "📈",
        "Service & retention": "🚚",
        "Experiment":          "🔬",
        "Data quality":        "✅",
        "Bonus Analysis":      "🧮",
    }
    st.markdown('<span class="sb-sec">Workspace</span>', unsafe_allow_html=True)

    for p in PAGES:
        icon      = NAV_ICONS[p]
        btn_label = f"{icon}  {p}"
        if st.button(btn_label, key=f"nav_{p}",
                     type="primary" if p == page else "secondary",
                     use_container_width=True):
            st.session_state.pg = p
            st.session_state.mobile_sidebar_open = False
            st.rerun()

    full_page = FULL[page]

    # ── Filters ────────────────────────────────────────────────
    if full_page not in ("Experiment", "Data Quality", "Bonus Analysis"):
        st.markdown('<span class="sb-filter-head">Filter launch data</span>',
                    unsafe_allow_html=True)
        filters = {}
        for col, lbl in [("city","City"),
                         ("hour_band","Hour band"),
                         ("week","Week"),
                         ("experiment_group","Experiment group")]:
            opts = ["All"] + sorted(data[col].unique().tolist())
            filters[col] = st.selectbox(lbl, opts, key=f"f_{col}")

        d = data.copy()
        for col, val in filters.items():
            if val != "All":
                d = d[d[col] == val]

        m = repeats[
            (repeats.city_filter  == str(filters["city"])) &
            (repeats.band_filter  == str(filters["hour_band"])) &
            (repeats.week_filter  == str(filters["week"])) &
            (repeats.group_filter == str(filters["experiment_group"]))]
        night_u  = int(m.iloc[0].night_customers)  if len(m) else 0
        repeat_u = int(m.iloc[0].repeat_customers) if len(m) else 0
    else:
        d = data
        filters  = {"city":"All","hour_band":"All","week":"All","experiment_group":"All"}
        night_u  = 0
        repeat_u = 0

st.button(
    "Close menu" if st.session_state.mobile_sidebar_open else "☰ Menu",
    key="mobile_sidebar_toggle",
    type="secondary",
    on_click=toggle_mobile_sidebar,
)


# ─────────────────────────────────────────────────────────────────────────────
#  HERO
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    f'<div class="hero">'
    f'<div>'
    f'<div class="ey">Zippto / Night Owl</div>'
    f'<h1>{FULL[page]}</h1>'
    f'<p>{SUBS[page]}</p>'
    f'</div>'
    f'<img src="data:image/png;base64,{art}">'
    f'</div>',
    unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def ratio(a, b):  return a/b if b else None

def money(n):
    """Format currency. Negative as -₹21.52, not ₹-21.52."""
    if n is None: return "—"
    if n < 0:     return f"-₹{abs(n):,.2f}"
    return f"₹{n:,.2f}"

def pct(n):       return "—" if n is None else f"{n:.2%}"

def agg(frame, keys):
    a = frame.groupby(keys, as_index=False).agg(
        orders    =("orders",    "sum"),
        gmv       =("gmv",       "sum"),
        net_gmv   =("net_gmv",   "sum"),
        margin    =("margin",    "sum"),
        store_cost=("store_cost","sum"),
        eligible  =("eligible",  "sum"),
        on_time   =("on_time",   "sum"))
    a["mpo"] = a.margin / a.orders
    a["otp"] = 100 * a.on_time / a.eligible.replace(0, float("nan"))
    return a

KEMOJI = {"orders":"📦","money":"💰","trend":"📈","clock":"⏱️","users":"👥","alert":"⚠️","check":"✅"}

def _pick_icon(name, color):
    l = name.lower()
    if color == RED:   return "alert"
    if any(x in l for x in ("repeat","customer","user")): return "users"
    if "time" in l:    return "clock"
    if "order" in l or "row" in l: return "orders"
    if "clean" in l or "unique" in l: return "check"
    if "lift" in l:    return "trend"
    return "money"

def kpis(items):
    """Render KPI cards. Wraps into 2 rows when more than 6 items."""
    def _row(row_items):
        parts = []
        for label, val, hint, color in row_items:
            icon = KEMOJI[_pick_icon(label, color)]
            cls  = " kc-neg" if color == RED else (" kc-gold" if color == GOLD else "")
            parts.append(
                f'<div class="kc{cls}" style="--kc:{color}">'
                f'<div class="kc-top">'
                f'<div class="kc-icon">{icon}</div>'
                f'<div class="kc-label">{label}</div>'
                f'</div>'
                f'<div class="kc-val">{val}</div>'
                f'<div class="kc-hint">{hint}</div>'
                f'</div>')
        st.markdown('<div class="krow">' + "".join(parts) + '</div>',
                    unsafe_allow_html=True)

    if len(items) <= 6:
        _row(items)
    else:
        mid = (len(items) + 1) // 2
        _row(items[:mid])
        _row(items[mid:])

def fig_base(fig, h=170):
    fig.update_layout(
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", font_color=NAVY,
        margin=dict(l=4, r=8, t=4, b=30), height=h,
        legend=dict(orientation="h", y=-0.18, xanchor="left", x=0,
                    title=None, font_size=10, bgcolor="rgba(255,255,255,1)"),
        hoverlabel=dict(bgcolor="#0D2435", font_color="white", font_size=10))
    fig.update_xaxes(title=None, gridcolor="#EEF2F4",
                     zerolinecolor="#C8D6DC", tickfont_size=10)
    fig.update_yaxes(title=None, gridcolor="#EEF2F4",
                     zerolinecolor="#C8D6DC", tickfont_size=10)
    return fig

def panel(title, sub=""):
    st.markdown(
        f'<div class="pt">{title}</div>'
        f'<div class="ps">{sub}</div>',
        unsafe_allow_html=True)

def chart(fig, h=170):
    st.plotly_chart(fig_base(fig, h), use_container_width=True,
                    config={"displayModeBar": False})

def tbl(frame, cols=None):
    if cols:
        frame = frame[cols]
    st.markdown(
        frame.to_html(index=False, border=0, classes="ct", escape=True,
                      float_format=lambda x: f"{x:,.2f}"),
        unsafe_allow_html=True)

def insight(msg):
    st.markdown(
        f'<div class="ins">💡 <b>Insight</b> — {msg}</div>',
        unsafe_allow_html=True)

def _otp_hint(frame, filt):
    """On-time KPI subtitle: show Night/Day split when no band filter is active."""
    if filt.get("hour_band", "All") != "All":
        return "Eligible orders"
    n = frame[frame.hour_band == "Night"]
    dy = frame[frame.hour_band == "Day"]
    n_otp  = ratio(n.on_time.sum(),  n.eligible.sum())
    d_otp  = ratio(dy.on_time.sum(), dy.eligible.sum())
    if n_otp is None or d_otp is None:
        return "Eligible orders"
    return f"Night {n_otp:.2%} · Day {d_otp:.2%}"

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────
if page == "Overview":
    if d.empty:
        st.info("No orders match the selected filters.")
        st.stop()

    n  = d[d.hour_band == "Night"]
    nm = ratio(n.margin.sum(), n.orders.sum())

    overview_repeat_label = "Within-week repeat" if filters.get("week", "All") != "All" else "Night repeat"

    _all_filters = all(filters.get(k, "All") == "All" for k in ("city","hour_band","week","experiment_group"))
    _launch_hint = "Since launch (28 Sep 2026)"

    kpis([
        ("Orders",               f"{d.orders.sum():,}",
         _launch_hint if _all_filters else "Delivered",                              TEAL),
        ("Net GMV",              f"₹{d.net_gmv.sum()/1e6:.2f}M",
         _launch_hint if _all_filters else "After refunds",                          TEAL),
        ("AOV",                  money(ratio(d.gmv.sum(), d.orders.sum())),          "GMV / order",     TEAL),
        ("Night margin / order", money(nm),                                          "After costs",     RED),
        (overview_repeat_label,  pct(ratio(repeat_u, night_u)),                      "Night cohort",    GOLD),
        ("On-time",              pct(ratio(d.on_time.sum(), d.eligible.sum())),
         _otp_hint(d, filters),                                                      TEAL),
    ])

    col1, col2 = st.columns([1.1, 1], gap="small")
    with col1:
        with st.container(border=True, key="chart_card_weekly_demand"):
            panel("Weekly order demand", "Delivered orders by hour band")
            chart(px.line(agg(d, ["week","hour_band"]),
                          x="week", y="orders", color="hour_band",
                          markers=True,
                          color_discrete_map={"Day": TEAL, "Night": GOLD}))
    with col2:
        with st.container(border=True, key="chart_card_gmv_city"):
            panel("Net GMV by city", "After refunds · INR millions · click a bar to drill down")
            a = agg(d, ["city"]).sort_values("net_gmv")
            a["gmv_m"] = (a.net_gmv / 1e6).round(1)
            fig_gmv = px.bar(a, x="gmv_m", y="city", orientation="h",
                             text="gmv_m",
                             custom_data=["city"],
                             color_discrete_sequence=[TEAL])
            fig_gmv = fig_base(fig_gmv)
            fig_gmv.update_layout(clickmode="event+select")
            gmv_sel = st.plotly_chart(
                fig_gmv, use_container_width=True,
                config={"displayModeBar": False},
                on_select="rerun",
                selection_mode="points",
                key="gmv_city_chart")
            _pts = (gmv_sel.selection.get("points") or []) if gmv_sel else []
            if _pts:
                _cd      = _pts[0].get("customdata")
                _clicked = _cd[0] if _cd else _pts[0].get("y")
                if _clicked and _clicked in d.city.values:
                    st.session_state.drill_city_click    = _clicked
                    st.session_state["drill_city_sel"]   = _clicked

    col3, col4 = st.columns([1.42, 1], gap="small")
    with col3:
        with st.container(border=True, key="chart_card_day_night"):
            panel("Day vs night", "Margin per delivered order · INR")
            chart(px.bar(agg(d, ["hour_band"]),
                         x="mpo", y="hour_band", orientation="h",
                         text_auto=".2f", color="hour_band",
                         color_discrete_map={"Day": TEAL, "Night": RED}))
    with col4:
        with st.container(border=True, key="chart_card_city_drilldown"):
            hcol, fcol = st.columns([1.6, 1], gap="small")
            with hcol:
                panel("City → store drill-down", "Orders, GMV and margin by store")
            city_list = sorted(d.city.unique().tolist())
            if city_list:
                with fcol:
                    drill_city = st.selectbox(
                        "City", city_list,
                        key="drill_city_sel",
                        label_visibility="collapsed")
                if drill_city != st.session_state.get("drill_city_click"):
                    st.session_state.drill_city_click = None
                sub = agg(d[d.city == drill_city], ["store_id"]).sort_values("orders", ascending=False)
                if sub.empty:
                    st.info("No orders for the selected filters.")
                else:
                    sub["GMV"]            = sub["gmv"].apply(money)
                    sub["Margin / Order"] = sub["mpo"].apply(money)
                    sub = sub.rename(columns={"store_id": "Store ID", "orders": "Orders"})
                    html = sub[["Store ID", "Orders", "GMV", "Margin / Order"]].to_html(
                        index=False, border=0, classes="ct", escape=True)
                    st.markdown(
                        f'<div style="max-height:155px;overflow-y:auto;overflow-x:hidden">{html}</div>',
                        unsafe_allow_html=True)
            else:
                st.info("No data for current filters.")

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: UNIT ECONOMICS
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Unit economics":
    if d.empty:
        st.info("No orders match the selected filters.")
        st.stop()

    n   = d[d.hour_band == "Night"]
    day = d[d.hour_band == "Day"]
    nm  = ratio(n.margin.sum(), n.orders.sum())

    kpis([
        ("Night margin / order", money(nm),                                                     "After costs",  RED),
        ("Night orders",         f"{n.orders.sum():,}",                                        "Delivered",    TEAL),
        ("Night store cost",     f"₹{n.store_cost.sum()/100000:.2f} lakh",                     "Allocated",    TEAL),
        ("Day margin / order",   money(ratio(day.margin.sum(), day.orders.sum())),              "Contribution", TEAL),
    ])

    col1, col2 = st.columns(2, gap="small")
    with col1:
        with st.container(border=True, key="chart_card_night_margin_city"):
            panel("Night margin by city", "INR / order")
            if len(n):
                chart(px.bar(agg(n, ["city"]).sort_values("mpo"),
                             x="mpo", y="city", orientation="h",
                             text_auto=".2f", color_discrete_sequence=[RED]))
            else:
                st.info("No night orders for this selection.")
    with col2:
        with st.container(border=True, key="chart_card_day_night_margin"):
            panel("Day vs night margin", "INR / order")
            chart(px.bar(agg(d, ["hour_band"]),
                         x="hour_band", y="mpo", color="hour_band",
                         text_auto=".2f",
                         color_discrete_map={"Day": TEAL, "Night": RED}))

    col3, col4 = st.columns([1.42, 1], gap="small")
    with col3:
        with st.container(border=True, key="chart_card_heatmap"):
            panel("City × week heatmap", "Night contribution · INR / order")
            if len(n):
                pv = agg(n, ["city","week"]).pivot(
                    index="city", columns="week", values="mpo")
                _zmax = max(abs(pv.values.min()), abs(pv.values.max()))
                _zlabels = [[
                    (f"-₹{abs(v):.1f}" if v < 0 else f"₹{v:.1f}") if v == v else ""
                    for v in row] for row in pv.values]
                chart(go.Figure(go.Heatmap(
                    z=pv.values, x=pv.columns, y=pv.index,
                    colorscale="RdYlGn",
                    zmid=0, zmin=-_zmax, zmax=_zmax,
                    text=_zlabels, texttemplate="%{text}",
                    colorbar=dict(thickness=8, tickfont_size=9))),
                    h=170)
            else:
                st.info("No night orders.")
    with col4:
        with st.container(border=True, key="chart_card_night_store"):
            panel("Night store detail", "Top stores by orders")
            if len(n):
                sub = agg(n, ["store_id"]).sort_values("orders", ascending=False).head(8)
                html = sub.rename(columns={"store_id":"Store","orders":"Orders","mpo":"₹/order"})[["Store","Orders","₹/order"]].to_html(
                    index=False, border=0, classes="ct", escape=True,
                    float_format=lambda x: f"{x:,.2f}")
                st.markdown(
                    f'<div style="max-height:200px;overflow-y:auto;overflow-x:hidden;background:#fff">{html}</div>',
                    unsafe_allow_html=True)
            else:
                st.info("No night orders.")

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: SERVICE & RETENTION
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Service & retention":
    if d.empty:
        st.info("No orders match the selected filters.")
        st.stop()

    repeat_kpi_label = "Within-week repeat" if filters.get("week","All") != "All" else "Night repeat"
    kpis([
        ("On-time",           pct(ratio(d.on_time.sum(), d.eligible.sum())),
         _otp_hint(d, filters),                                               TEAL),
        (repeat_kpi_label,    pct(ratio(repeat_u, night_u)),                 "Night cohort",    GOLD),
        ("Night customers",   f"{night_u:,}",                               "Distinct",        TEAL),
        ("Repeat customers",  f"{repeat_u:,}",                              "2+ night orders", TEAL),
    ])

    col1, col2 = st.columns([1.2, 1], gap="small")
    with col1:
        with st.container(border=True, key="chart_card_ontime_city"):
            panel("On-time by city", "Share of eligible orders · %")
            chart(px.bar(agg(d, ["city","hour_band"]),
                         x="city", y="otp", color="hour_band", barmode="group",
                         color_discrete_map={"Day": TEAL, "Night": GOLD}))
    with col2:
        with st.container(border=True, key="chart_card_customer_mix"):
            panel("Night customer mix", "Distinct customers")
            if night_u:
                chart(go.Figure(go.Pie(
                    labels=["Repeat", "Single"],
                    values=[repeat_u, night_u - repeat_u],
                    hole=.55,
                    marker=dict(colors=[TEAL, GOLD]),
                    textinfo="label+percent", textfont_size=11)))
            else:
                st.info("No night customers for this selection.")

    with st.container(border=True, key="chart_card_repeat_trend"):
        panel("Within-week night repeat (%)",
              "Orders per week: % of that week's night customers who ordered 2+ times in the same week · "
              "distinct from the 85.72% cumulative launch-window repeat shown in the KPI above")
        wk = repeats[
            (repeats.city_filter  == str(filters["city"])) &
            (repeats.band_filter  == str(filters["hour_band"])) &
            (repeats.group_filter == str(filters["experiment_group"])) &
            (repeats.week_filter  != "All")].copy()
        if filters["week"] != "All":
            wk = wk[wk.week_filter == str(filters["week"])]
        if len(wk) and wk.night_customers.astype(float).sum() > 0:
            wk["wk"]   = wk.week_filter.astype(int)
            wk["rpct"] = (100 * wk.repeat_customers.astype(float)
                          / wk.night_customers.astype(float).replace(0, float("nan")))
            chart(px.line(wk.sort_values("wk"), x="wk", y="rpct",
                          markers=True, color_discrete_sequence=[TEAL]), h=120)
        else:
            st.info("No within-week repeat data for this selection.")

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: EXPERIMENT
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Experiment":
    kpis([
        ("Night frequency lift",  "+14.85%",   "Control 0.6501 · Free 0.7467 orders/user", TEAL),
        ("Variable margin / user","−₹12.48",   "Free minus control",                        RED),
        ("Night conversion",      "+0.353 pp", "p = 0.377",                                 GOLD),
        ("Night AOV change",      "+₹0.99",    "p = 0.710",                                 TEAL),
    ])

    col1, col2 = st.columns([1.3, 1], gap="small")
    with col1:
        with st.container(border=True, key="chart_card_weekly_frequency"):
            panel("Weekly night frequency",
                  "Orders per assigned user (incl. zero-order users) · "
                  "Control 0.6501 · Free delivery 0.7467 · Lift +14.85%")
            a = data[(data.hour_band == "Night") &
                     data.experiment_group.isin(["control","free_delivery"])]
            a = a.groupby(["week","experiment_group"], as_index=False).orders.sum()
            a["rate"] = a.orders / a.experiment_group.map(
                {"control": 20902, "free_delivery": 21098})
            chart(px.line(a, x="week", y="rate", color="experiment_group",
                          markers=True,
                          color_discrete_map={"control": TEAL, "free_delivery": GOLD}),
                  h=320)
    with col2:
        with st.container(border=True, key="chart_card_effect_estimates"):
            panel("Effect estimates", "Free delivery minus control · 95% CI")
            ef = effects.rename(columns={
                    "metric":"Metric","difference":"Effect",
                    "ci":"95% CI","p_value":"p"}).fillna("—")
            html = ef[["Metric","Effect","95% CI","p"]].to_html(
                index=False, border=0, classes="ct", escape=True)
            st.markdown(
                f'<div style="min-height:280px;overflow-y:auto">{html}</div>',
                unsafe_allow_html=True)

    insight("Night frequency rose from 0.6501 to 0.7467 orders/assigned user (+14.85%), but "
            "variable margin per assigned user fell −₹12.48 and the early lift faded. "
            "Consider targeted offers. Fixed store costs excluded.")
    st.markdown(
        '<div class="ins" style="margin-top:8px">📋 <b>Randomization check</b> — '
        'Control: 20,902 users · Free delivery: 21,098 users. '
        'Group size p=0.339, city mix p=0.492. '
        'Pre-launch delivered orders per assigned user: control 3.41, free delivery 3.41 (p=0.83).</div>',
        unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: DATA QUALITY
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Data quality":
    kpis([
        ("Raw rows",        "340,249", "All source rows",     TEAL),
        ("Unique IDs",      "336,547", "After deduplication", TEAL),
        ("Duplicates",      "3,702",   "Removed",             GOLD),
        ("Clean delivered", "316,981", "All 16 weeks",        TEAL),
    ])
    with st.container(border=True, key="chart_card_cleaning_audit"):
        panel("Cleaning audit", "Counts and treatments · original v1.1")
        # Assign Q-labels by issue name, not by row position
        Q_MAP = {
            "Clean delivered orders": "Q1",
            "Duplicate rows":         "Q10",
            "UTC rows":               "Q11",
        }
        audit_df = quality.rename(columns={
                "issue":      "Issue",
                "count":      "Count",
                "definition": "Treatment"}).copy()
        audit_df.insert(0, "Ref", audit_df["Issue"].map(Q_MAP).fillna(""))
        tbl(audit_df)
    st.markdown(
        '<div class="ins" style="margin-top:8px">🔢 <b>Reconciliation</b> — '
        '336,547 unique IDs − 8,691 cancelled − 870 delivered test orders − 10,005 refund records '
        '= <b>316,981 clean delivered orders</b>. '
        'Refund records are <em>separate negative rows</em> in the source data; '
        'they do not remove the original delivered order from the count.</div>',
        unsafe_allow_html=True)
    st.markdown(
        '<div class="ins" style="margin-top:8px">🏙️ <b>City normalisation</b> — '
        'Raw data contained spelling variants (e.g. "Bengaluru" / "Bangalore"). '
        'All city names standardised to 4 canonical values: '
        'Bengaluru, Mumbai, Gurugram, Hyderabad before any aggregation.</div>',
        unsafe_allow_html=True)
    insight("UTC timestamps converted to IST. Test, cancelled and refund rows "
            "handled separately.")

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: BONUS ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Bonus Analysis":

    # ── Baseline: night orders calculated from data ─────────────────────────
    night_all       = data[data.hour_band == "Night"]
    base_orders     = night_all.orders.sum()
    base_margin_tot = night_all.margin.sum()
    base_sc_tot     = night_all.store_cost.sum()
    base_mpo        = base_margin_tot / base_orders
    breakeven_fee   = max(0.0, -base_mpo)

    # ── ROW 1: both sliders side-by-side ────────────────────────────────────
    col_s1, col_s2 = st.columns(2, gap="small")
    with col_s1:
        with st.container(border=True, key="chart_card_be_slider"):
            panel("Extra net revenue / night order",
                  "₹0 – ₹100 · delivery fee or upsell")
            extra_rev = st.slider(
                "extra_rev", min_value=0, max_value=100, value=25, step=1,
                key="slider_extra_rev", label_visibility="collapsed",
                format="₹%d")
    with col_s2:
        with st.container(border=True, key="chart_card_cost_slider"):
            panel("Night store cost change",
                  "−30% to +30% of allocated store costs")
            cost_pct = st.slider(
                "cost_pct", min_value=-30, max_value=30, value=0, step=1,
                key="slider_cost_pct", label_visibility="collapsed",
                format="%d%%")

    # ── Derived figures ──────────────────────────────────────────────────────
    sign         = "+" if cost_pct >= 0 else ""
    delta_sc     = base_sc_tot * (cost_pct / 100.0)
    combined_mpo = (base_margin_tot + base_orders * extra_rev - delta_sc) / base_orders
    sim_color    = TEAL if combined_mpo >= 0 else RED

    # ── ROW 2: KPIs ─────────────────────────────────────────────────────────
    kpis([
        ("Baseline margin/order",         money(base_mpo),      f"{int(base_orders):,} night orders", RED),
        ("Simulated margin/order",        money(combined_mpo),  "Both sliders applied",               sim_color),
        ("Baseline break-even revenue",   money(breakeven_fee), "To reach ₹0/order",                  TEAL),
    ])

    # ── ROW 3: simulator bar + city chart ───────────────────────────────────
    col_b, col_c = st.columns([1, 1.3], gap="small")

    with col_b:
        with st.container(border=True, key="chart_card_be_bar"):
            panel("Baseline vs simulated", "Night margin / order · INR")
            wf = pd.DataFrame({
                "Scenario":         ["Baseline", "Simulated"],
                "Margin/order (₹)": [round(base_mpo, 2), round(combined_mpo, 2)],
            })
            fig_be = px.bar(
                wf, x="Scenario", y="Margin/order (₹)", text_auto=".2f",
                color="Scenario",
                color_discrete_map={
                    "Baseline":  RED  if base_mpo    < 0 else TEAL,
                    "Simulated": RED  if combined_mpo < 0 else TEAL,
                })
            fig_be.add_hline(y=0, line_dash="dot", line_color="#6A8898",
                             annotation_text="Break-even", annotation_font_size=9)
            fig_be.update_traces(textposition="outside", textfont_size=12)
            _ymin = min(base_mpo, combined_mpo)
            _ymax = max(base_mpo, combined_mpo, 0)
            _pad  = max(abs(_ymax), abs(_ymin), 1) * 0.35
            fig_be.update_layout(
                showlegend=False,
                margin=dict(l=8, r=8, t=30, b=30),
                yaxis=dict(range=[_ymin - _pad, _ymax + _pad]),
            )
            st.plotly_chart(fig_base(fig_be, h=240), use_container_width=True,
                            config={"displayModeBar": False})

    with col_c:
        with st.container(border=True, key="chart_card_city_margin"):
            panel("City-wise Simulated Margin / Order",
                  "INR · sliders applied per city")

            # Per-city calculation using each city's own orders and store costs
            city_night = agg(night_all, ["city"]).copy()
            city_night["sim_mpo"] = (
                city_night["mpo"]
                + extra_rev
                - (city_night["store_cost"] * (cost_pct / 100.0)
                   / city_night["orders"])
            )
            city_night = city_night.sort_values("sim_mpo")
            city_night["label"] = city_night["sim_mpo"].apply(
                lambda v: f"-₹{abs(v):.2f}" if v < 0 else f"₹{v:.2f}"
            )

            _cmin = city_night.sim_mpo.min()
            _cmax = city_night.sim_mpo.max()

            fig_city = px.bar(
                city_night,
                x="sim_mpo", y="city", orientation="h",
                text="label",
                color=city_night["sim_mpo"].apply(
                    lambda v: "Positive" if v >= 0 else "Negative"),
                color_discrete_map={"Negative": RED, "Positive": TEAL},
                category_orders={"color": ["Negative", "Positive"]},
            )
            fig_city.update_traces(
                textposition="inside",
                insidetextanchor="end",
                textfont=dict(size=11, color="white"),
            )
            fig_city.update_layout(showlegend=False)
            fig_city.add_vline(x=0, line_dash="dot", line_color="#6A8898",
                               annotation_text="Break-even",
                               annotation_font_size=9,
                               annotation_position="top right")
            fig_city.update_layout(
                showlegend=False,
                margin=dict(l=8, r=16, t=10, b=30),
                xaxis=dict(range=[
                    min(_cmin * 1.18, -5),
                    max(_cmax * 1.2,  5),
                ]),
            )
            st.plotly_chart(fig_base(fig_city, h=240), use_container_width=True,
                            config={"displayModeBar": False})

    # ── ROW 4: recommendation ────────────────────────────────────────────────
    if combined_mpo >= 0:
        rec = (
            f"At ₹{extra_rev}/order extra revenue and {sign}{cost_pct}% store cost change, "
            f"the simulated margin/order reaches <b>{money(combined_mpo)}</b> — above break-even. "
            f"Demand is assumed unchanged; a live delivery fee may reduce order volume.")
    else:
        gap = money(-combined_mpo)
        rec = (
            f"The scenario remains loss-making at <b>{money(combined_mpo)}</b>/order; "
            f"a further <b>{gap}</b> per order is needed to break even. "
            f"Demand is assumed unchanged.")

    st.markdown(
        f'<div class="ins" style="margin-top:4px">'
        f'💡 <b>Recommendation</b> — {rec}</div>',
        unsafe_allow_html=True)

