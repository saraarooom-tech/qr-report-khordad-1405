from pathlib import Path
import re
import textwrap
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =========================================================
# Page Config
# =========================================================
st.set_page_config(
    page_title="QR Performance Report",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================================
# Paths
# =========================================================
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
WEEKLY_DIR = DATA_DIR / "weekly"
TRENDS_DIR = DATA_DIR / "trends"
TRENDS_CSV = TRENDS_DIR / "weekly_trend.csv"
DAILY_WEEK_04_DIR = DATA_DIR / "daily" / "week_04"
CONFIG_FILE = DATA_DIR / "config" / "weeks.csv"

# =========================================================
# Design Tokens
# =========================================================
ORANGE = "#ff8a00"
ORANGE_2 = "#ffb347"
ORANGE_3 = "#ffcf8a"
TEXT = "#f7f7f7"
MUTED = "#a5a5ad"
SOFT = "#73737d"
TOTAL_NAMES = {
    "total",
    "grand total",
    "sum",
    "all",
    "جمع",
    "مجموع",
    "کل",
    "جمع کل",
}
DONUT_PALETTE = [
    "#ff8a00",
    "#ffb347",
    "#d98200",
    "#c46f12",
    "#a85d1f",
    "#8f6842",
    "#b88a55",
    "#d6a86a",
    "#7a7a82",
]
STACK_PALETTE = [
    "#ff8a00",
    "#ffb347",
    "#d98200",
    "#b96a1b",
    "#9b6a3b",
    "#7a7a82",
    "#b88a55",
    "#d6a86a",
    "#6a5f55",
    "#c9974f",
]
METRIC_COLORS = {
    "qualified_request": "#ff8a00",
    "otp_verified_qr": "#ffb347",
}

# =========================================================
# CSS
# =========================================================
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}
.stApp {{
    background:
        radial-gradient(circle at 8% 8%, rgba(255, 138, 0, 0.14), transparent 24%),
        radial-gradient(circle at 92% 4%, rgba(255, 179, 71, 0.06), transparent 30%),
        linear-gradient(180deg, #0a0a0c 0%, #101012 45%, #0b0b0d 100%);
    color: {TEXT};
}}
.block-container {{
    padding-top: 1.25rem;
    padding-bottom: 3.5rem;
    max-width: 1500px;
}}
[data-testid="stHeader"] {{
    background: rgba(0,0,0,0);
}}
.report-hero {{
    position: relative;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 30px;
    padding: 28px 30px;
    background:
        linear-gradient(135deg, rgba(255,138,0,0.12), rgba(255,138,0,0.025), rgba(255,255,255,0.03)),
        linear-gradient(180deg, rgba(35,35,40,0.96), rgba(15,15,18,0.98));
    box-shadow:
        0 28px 80px rgba(0,0,0,0.38),
        inset 0 1px 0 rgba(255,255,255,0.08);
    margin-bottom: 26px;
}}
.report-hero::before {{
    content: "";
    position: absolute;
    width: 380px;
    height: 380px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,138,0,0.14), transparent 62%);
    top: -190px;
    right: -90px;
}}
.report-hero::after {{
    content: "";
    position: absolute;
    left: 28px;
    right: 28px;
    bottom: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, {ORANGE}, transparent);
    opacity: 0.65;
}}
.hero-inner {{
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 22px;
}}
.hero-title {{
    font-size: 36px;
    line-height: 1.08;
    font-weight: 900;
    color: {TEXT};
    letter-spacing: -0.7px;
}}
.hero-title span {{
    color: {ORANGE};
}}
.hero-subtitle {{
    margin-top: 9px;
    color: {MUTED};
    font-size: 13px;
    font-weight: 500;
}}
.section-title {{
    margin: 26px 0 14px 0;
    font-size: 23px;
    line-height: 1.2;
    font-weight: 900;
    color: {TEXT};
    letter-spacing: -0.25px;
}}
.section-title span {{
    color: {ORANGE};
}}
.week-card {{
    position: relative;
    overflow: hidden;
    min-height: 245px;
    border-radius: 24px;
    padding: 19px 19px 17px 19px;
    background:
        radial-gradient(circle at 100% 0%, rgba(255,138,0,0.12), transparent 27%),
        linear-gradient(180deg, rgba(37,37,42,0.98), rgba(20,20,23,0.98));
    border: 1px solid rgba(255,255,255,0.08);
    border-bottom: 3px solid {ORANGE};
    box-shadow:
        0 22px 55px rgba(0,0,0,0.30),
        inset 0 1px 0 rgba(255,255,255,0.06);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}}
.week-card:hover {{
    transform: translateY(-3px);
    border-color: rgba(255,138,0,0.48);
    box-shadow:
        0 28px 68px rgba(0,0,0,0.38),
        0 0 30px rgba(255,138,0,0.055),
        inset 0 1px 0 rgba(255,255,255,0.08);
}}
.week-top {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
    margin-bottom: 15px;
}}
.week-name {{
    color: {TEXT};
    font-size: 17px;
    font-weight: 900;
}}
.week-date {{
    margin-top: 7px;
    color: {MUTED};
    font-size: 12px;
    font-weight: 500;
}}
.week-index {{
    width: 36px;
    height: 36px;
    min-width: 36px;
    border-radius: 13px;
    color: #f4f4f4;
    border: 1px solid rgba(255,138,0,0.45);
    background:
        linear-gradient(180deg, rgba(255,255,255,0.055), rgba(255,255,255,0.025));
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    box-shadow: none;
}}
.kpi-box {{
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 10px;
}}
.kpi-line {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(10,10,12,0.30);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 12px 13px;
}}
.kpi-label {{
    color: {MUTED};
    font-size: 12px;
    font-weight: 700;
}}
.kpi-value {{
    color: {TEXT};
    font-size: 22px;
    font-weight: 900;
}}
.target-box {{
    margin-top: 14px;
    border-radius: 17px;
    padding: 12px 13px;
    background:
        linear-gradient(135deg, rgba(255,138,0,0.12), rgba(255,138,0,0.035));
    border: 1px solid rgba(255,138,0,0.22);
}}
.target-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: {ORANGE_2};
    font-size: 12px;
    font-weight: 900;
    margin-bottom: 9px;
}}
.progress-wrap {{
    height: 9px;
    width: 100%;
    border-radius: 999px;
    background: rgba(255,255,255,0.10);
    overflow: hidden;
}}
.progress-bar {{
    height: 9px;
    border-radius: 999px;
    background: linear-gradient(90deg, {ORANGE}, {ORANGE_3});
    box-shadow: 0 0 14px rgba(255,138,0,0.26);
}}
.day-card {{
    min-height: 205px;
    padding: 15px;
    border-radius: 20px;
}}
.day-card .week-name {{
    font-size: 15px;
}}
.day-card .week-index {{
    width: 30px;
    height: 30px;
    min-width: 30px;
    border-radius: 11px;
}}
.day-card .kpi-line {{
    padding: 9px 10px;
    border-radius: 13px;
    display: block;
}}
.day-card .kpi-value {{
    font-size: 18px;
}}
div[data-testid="stMetric"] {{
    background:
        linear-gradient(180deg, rgba(34,34,39,0.98), rgba(18,18,21,0.98));
    border: 1px solid rgba(255,255,255,0.075);
    border-bottom: 2px solid {ORANGE};
    border-radius: 20px;
    padding: 16px 17px;
    box-shadow:
        0 16px 40px rgba(0,0,0,0.22),
        inset 0 1px 0 rgba(255,255,255,0.05);
}}
[data-testid="stMetricLabel"] {{
    color: {MUTED};
    font-weight: 700;
}}
[data-testid="stMetricValue"] {{
    color: {TEXT};
    font-weight: 900;
}}
[data-testid="stMetricDelta"] {{
    color: {ORANGE_2};
}}
div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
    justify-content: center;
    gap: 10px;
    background:
        linear-gradient(180deg, rgba(30,30,34,0.72), rgba(16,16,19,0.72));
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 999px;
    padding: 8px;
    width: fit-content;
    margin-left: auto;
    margin-right: auto;
    box-shadow: 0 16px 42px rgba(0,0,0,0.22);
}}
div[data-testid="stTabs"] button {{
    color: {TEXT};
    border-radius: 999px;
    padding: 8px 20px;
    font-weight: 900;
}}
div[data-testid="stTabs"] button[aria-selected="true"] {{
    background: linear-gradient(135deg, {ORANGE}, {ORANGE_2});
    color: #111111;
    box-shadow: 0 8px 22px rgba(255,138,0,0.18);
}}
div[data-testid="stTabs"] button p {{
    font-weight: 900;
}}
.stRadio label {{
    color: {TEXT} !important;
    font-weight: 700;
}}
hr {{
    border-color: rgba(255,255,255,0.08);
    margin-top: 1.4rem;
    margin-bottom: 1.4rem;
}}
[data-testid="stDataFrame"] {{
    border-radius: 18px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.07);
    box-shadow: 0 16px 45px rgba(0,0,0,0.20);
}}
[data-testid="stDataFrame"] div {{
    text-align: center;
}}
.js-plotly-plot .plotly .main-svg {{
    border-radius: 22px;
}}
.footer-note {{
    margin-top: 30px;
    color: {SOFT};
    font-size: 12px;
    text-align: center;
}}
.warning-box {{
    border: 1px solid rgba(255,138,0,0.30);
    background: rgba(255,138,0,0.07);
    color: {ORANGE_2};
    padding: 14px 16px;
    border-radius: 18px;
    font-weight: 700;
}}
@media (max-width: 900px) {{
    .hero-inner {{
        flex-direction: column;
        align-items: flex-start;
    }}
    .hero-title {{
        font-size: 28px;
    }}
}}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# Helper Functions
# =========================================================
def html_block(html: str):
    cleaned = textwrap.dedent(html).strip()
    cleaned = re.sub(r">\s+<", "><", cleaned)
    st.markdown(cleaned, unsafe_allow_html=True)

def read_csv_smart(path: Path) -> pd.DataFrame:
    encodings = ["utf-8-sig", "utf-8", "cp1256", "latin1"]
    last_error = None
    for enc in encodings:
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception as e:
            last_error = e
    raise last_error

def clean_column_name(col) -> str:
    return str(col).strip().replace("\ufeff", "")

def normalize_columns(df: pd.DataFrame, file_name: str = "") -> pd.DataFrame:
    df = df.copy()
    df.columns = [clean_column_name(c) for c in df.columns]
    rename_map = {}
    for col in df.columns:
        low = col.strip().lower()
        if low in [
            "attribution_title",
            "attribution title",
            "channel",
            "source",
            "media",
            "campaign",
        ]:
            rename_map[col] = "attribution_title"
        elif low in [
            "qualified request",
            "qualified_request",
            "qualified requests",
            "qualified",
            "qr",
        ]:
            rename_map[col] = "qualified_request"
        elif low in [
            "otp verified qr",
            "otp_verified_qr",
            "otp verified",
            "otp",
            "verified qr",
        ]:
            rename_map[col] = "otp_verified_qr"
    df = df.rename(columns=rename_map)
    required_cols = ["attribution_title", "qualified_request", "otp_verified_qr"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        st.error(f"در فایل {file_name} این ستون‌ها پیدا نشد: {missing}")
        st.write("ستون‌های موجود در فایل:")
        st.write(list(df.columns))
        st.stop()
    df = df[required_cols].copy()
    df["attribution_title"] = df["attribution_title"].astype(str).str.strip()
    for col in ["qualified_request", "otp_verified_qr"]:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
        )
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    df = df[df["attribution_title"].notna()]
    df = df[df["attribution_title"].astype(str).str.strip() != ""]
    df = df[df["attribution_title"].astype(str).str.lower() != "nan"]
    return df

def is_total_row(value: str) -> bool:
    return str(value).strip().lower() in TOTAL_NAMES

def split_total_and_channels(df: pd.DataFrame):
    total_df = df[df["attribution_title"].apply(is_total_row)].copy()
    channels_df = df[~df["attribution_title"].apply(is_total_row)].copy()
    return total_df, channels_df

def get_total_values(df: pd.DataFrame):
    total_df, channels_df = split_total_and_channels(df)
    if not total_df.empty:
        total_qr = int(total_df["qualified_request"].sum())
        total_otp = int(total_df["otp_verified_qr"].sum())
    else:
        total_qr = int(channels_df["qualified_request"].sum())
        total_otp = int(channels_df["otp_verified_qr"].sum())
    return total_qr, total_otp

def format_number(value) -> str:
    try:
        return f"{int(value):,}"
    except Exception:
        return str(value)

def safe_percent(value, target) -> float:
    try:
        value = float(value)
        target = float(target)
        if target == 0:
            return 0
        return round((value / target) * 100, 1)
    except Exception:
        return 0

def clean_date(value) -> str:
    return str(value).replace("-", "/")

def apply_plot_style(fig, title_color=ORANGE):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#151519",
        font=dict(color=TEXT, size=12, family="Inter"),
        title=dict(font=dict(color=title_color, size=17, family="Inter")),
        margin=dict(l=18, r=18, t=55, b=40),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT, size=11),
        ),
        hoverlabel=dict(
            bgcolor="#202024",
            bordercolor=ORANGE,
            font=dict(color=TEXT),
        ),
    )
    fig.update_xaxes(
        gridcolor="rgba(255,255,255,0.055)",
        linecolor="rgba(255,255,255,0.14)",
        zerolinecolor="rgba(255,255,255,0.10)",
        title_font=dict(color=TEXT, size=12),
        tickfont=dict(color=TEXT, size=11),
    )
    fig.update_yaxes(
        gridcolor="rgba(255,255,255,0.055)",
        linecolor="rgba(255,255,255,0.14)",
        zerolinecolor="rgba(255,255,255,0.10)",
        title_font=dict(color=TEXT, size=12),
        tickfont=dict(color=TEXT, size=11),
    )
    return fig

def try_apply_rounded_bars(fig, radius=8):
    try:
        fig.update_layout(barcornerradius=radius)
    except Exception:
        pass
    return fig

def prepare_donut_data(df: pd.DataFrame, metric_col: str, top_n: int = 8) -> pd.DataFrame:
    temp = df[df[metric_col] > 0].copy()
    temp = temp.sort_values(metric_col, ascending=False)
    if len(temp) <= top_n:
        return temp
    top_df = temp.head(top_n).copy()
    others_value = int(temp.iloc[top_n:][metric_col].sum())
    if others_value > 0:
        others_row = {
            "attribution_title": "Others",
            "qualified_request": 0,
            "otp_verified_qr": 0,
        }
        others_row[metric_col] = others_value
        top_df = pd.concat([top_df, pd.DataFrame([others_row])], ignore_index=True)
    return top_df

def show_centered_table(df: pd.DataFrame, columns=None, rename=None, height=None):
    display_df = df.copy()
    if columns:
        display_df = display_df[columns]
    if rename:
        display_df = display_df.rename(columns=rename)
    styler = (
        display_df.style
        .set_properties(
            **{
                "text-align": "center",
                "background-color": "#101014",
                "color": TEXT,
                "border-color": "rgba(255,255,255,0.08)",
                "font-weight": "600",
            }
        )
        .set_table_styles(
            [
                {
                    "selector": "th",
                    "props": [
                        ("text-align", "center"),
                        ("background-color", "#19191f"),
                        ("color", "#d8d8de"),
                        ("font-weight", "800"),
                        ("border-color", "rgba(255,255,255,0.10)"),
                    ],
                },
                {
                    "selector": "td",
                    "props": [
                        ("text-align", "center"),
                    ],
                },
            ]
        )
    )
    dataframe_kwargs = {
        "data": styler,
        "use_container_width": True,
        "hide_index": True,
    }
    if height is not None:
        dataframe_kwargs["height"] = height
    st.dataframe(**dataframe_kwargs)

def make_donut_chart(df, metric_col, title):
    donut_df = prepare_donut_data(df, metric_col, top_n=8)
    if donut_df.empty:
        return None
    fig = px.pie(
        donut_df,
        names="attribution_title",
        values=metric_col,
        hole=0.64,
        title=title,
        template="plotly_dark",
        color_discrete_sequence=DONUT_PALETTE,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont=dict(size=10, color=TEXT),
        marker=dict(line=dict(color="#111111", width=1.1)),
        hovertemplate="<b>%{label}</b><br>%{value:,}<br>%{percent}<extra></extra>",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#151519",
        font=dict(color=TEXT, size=11),
        title=dict(font=dict(color=ORANGE, size=16)),
        margin=dict(l=6, r=6, t=54, b=6),
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02,
            font=dict(size=10),
        ),
    )
    fig.add_annotation(
        text=f"<b>{format_number(donut_df[metric_col].sum())}</b><br>Total",
        x=0.5,
        y=0.5,
        font=dict(size=15, color=TEXT),
        showarrow=False,
    )
    return fig

def make_grouped_bar(df, title):
    fig = px.bar(
        df,
        x="attribution_title",
        y="value",
        color="metric",
        barmode="group",
        title=title,
        template="plotly_dark",
        color_discrete_map=METRIC_COLORS,
    )
    fig.update_traces(
        marker_line_color="rgba(255,255,255,0.08)",
        marker_line_width=0.6,
        opacity=0.94,
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#151519",
        font=dict(color=TEXT, size=11),
        title=dict(font=dict(color=ORANGE, size=16)),
        margin=dict(l=18, r=18, t=55, b=120),
        xaxis_tickangle=-35,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.04)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    try_apply_rounded_bars(fig, radius=8)
    return fig

# =========================================================
# Data Loaders
# =========================================================
def load_weeks_config() -> pd.DataFrame:
    if not CONFIG_FILE.exists():
        st.error(f"فایل weeks.csv پیدا نشد: {CONFIG_FILE}")
        st.stop()
    df = read_csv_smart(CONFIG_FILE)
    df.columns = [clean_column_name(c) for c in df.columns]
    required = [
        "week_id",
        "week_title",
        "start_date_jalali",
        "end_date_jalali",
        "qualified_request_target",
        "otp_verified_qr_target",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        st.error(f"ستون‌های لازم در weeks.csv پیدا نشد: {missing}")
        st.stop()
    df["week_id"] = pd.to_numeric(df["week_id"], errors="coerce").fillna(0).astype(int)
    df["qualified_request_target"] = pd.to_numeric(
        df["qualified_request_target"],
        errors="coerce",
    ).fillna(0).astype(int)
    df["otp_verified_qr_target"] = pd.to_numeric(
        df["otp_verified_qr_target"],
        errors="coerce",
    ).fillna(0).astype(int)
    return df.sort_values("week_id")

def load_weekly_data(max_weeks: int):
    weekly_data = {}
    for week_id in range(1, max_weeks + 1):
        path = WEEKLY_DIR / f"week_{week_id:02d}.csv"
        if not path.exists():
            st.error(f"فایل هفتگی پیدا نشد: {path}")
            st.stop()
        raw = read_csv_smart(path)
        df = normalize_columns(raw, file_name=path.name)
        weekly_data[week_id] = df
    return weekly_data


def _to_int_series(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
        .replace({"": "0", "nan": "0", "None": "0"})
        .pipe(pd.to_numeric, errors="coerce")
        .fillna(0)
        .astype(int)
    )


def _normalize_week_label(value) -> str:
    text = str(value).strip().lower()
    match = re.search(r"(\d+)", text)
    if match:
        return f"Week {int(match.group(1)):02d}"
    return str(value).strip()


def _week_sort_key(label: str) -> int:
    match = re.search(r"(\d+)", str(label))
    return int(match.group(1)) if match else 0


def load_trends_data():
    if not TRENDS_CSV.exists():
        return pd.DataFrame(), pd.DataFrame()

    df = read_csv_smart(TRENDS_CSV)
    df.columns = [clean_column_name(c) for c in df.columns]

    rename_map = {}
    for col in df.columns:
        low = col.strip().lower()
        if low in ["day", "date"]:
            rename_map[col] = "day"
        elif low in ["week", "week_id", "week_label", "week_title"]:
            rename_map[col] = "week"
        elif low in ["total", "weekly total", "total weekly"]:
            rename_map[col] = "total"
        elif low in ["otp_verified_count", "otp verified count", "otp"]:
            rename_map[col] = "otp_verified_count"
        elif low in ["ai_verified_count", "ai verified count", "ai"]:
            rename_map[col] = "ai_verified_count"
        elif low in ["manual_verified_count", "manual verified count", "manual"]:
            rename_map[col] = "manual_verified_count"
        elif low in ["total verified qr", "total_verified_qr", "verified qr", "total verified"]:
            rename_map[col] = "total_verified_qr"

    df = df.rename(columns=rename_map)
    required = {"otp_verified_count", "ai_verified_count", "manual_verified_count"}
    if not required.issubset(df.columns):
        return pd.DataFrame(), pd.DataFrame()

    out = df.copy()
    for col in ["otp_verified_count", "ai_verified_count", "manual_verified_count"]:
        out[col] = _to_int_series(out[col])

    if "total_verified_qr" in out.columns:
        out["total_verified_qr"] = _to_int_series(out["total_verified_qr"])
    else:
        out["total_verified_qr"] = (
            out["otp_verified_count"] + out["ai_verified_count"] + out["manual_verified_count"]
        )

    if "total" in out.columns:
        out["total"] = pd.to_numeric(
            out["total"].astype(str).str.replace(",", "", regex=False).str.strip(),
            errors="coerce",
        )
    else:
        out["total"] = pd.NA

    if "week" in out.columns:
        out["week"] = out["week"].astype(str).str.strip()
        out.loc[out["week"].isin(["", "nan", "None", "NaN"]), "week"] = pd.NA
        out["week"] = out["week"].ffill()
    else:
        out["week"] = pd.NA

    out = out[out["week"].notna()].copy()
    out["week_label"] = out["week"].map(_normalize_week_label)
    out["day_label"] = out["day"].astype(str).str.strip() if "day" in out.columns else out.index.astype(str)
    daily_df = out.iloc[::-1].reset_index(drop=True)

    weekly_rows = []
    for week_label, group in out.groupby("week_label", sort=False):
        total_value = group["total"].dropna()
        weekly_total = int(total_value.iloc[0]) if not total_value.empty else int(group["total_verified_qr"].sum())
        weekly_rows.append(
            {
                "week_label": week_label,
                "week_sort": _week_sort_key(week_label),
                "total": weekly_total,
                "otp_verified_count": int(group["otp_verified_count"].sum()),
                "ai_verified_count": int(group["ai_verified_count"].sum()),
                "manual_verified_count": int(group["manual_verified_count"].sum()),
                "total_verified_qr": int(group["total_verified_qr"].sum()),
            }
        )

    weekly_df = pd.DataFrame(weekly_rows).sort_values("week_sort").reset_index(drop=True)
    return daily_df, weekly_df

def parse_day_file_info(path: Path):
    match = re.search(r"day_(\d{2})_(\d{4}-\d{2}-\d{2})", path.stem)
    if not match:
        return None, None
    return int(match.group(1)), match.group(2)

def load_daily_week_04() -> pd.DataFrame:
    if not DAILY_WEEK_04_DIR.exists():
        return pd.DataFrame()
    frames = []
    for path in sorted(DAILY_WEEK_04_DIR.glob("*.csv")):
        day_index, date_jalali = parse_day_file_info(path)
        if day_index is None:
            continue
        raw = read_csv_smart(path)
        df = normalize_columns(raw, file_name=path.name)
        _, channels_df = split_total_and_channels(df)
        channels_df = channels_df.copy()
        channels_df["day_index"] = day_index
        channels_df["date_jalali"] = date_jalali
        channels_df["day_label"] = f"Day {day_index}"
        frames.append(channels_df)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)

# =========================================================
# Load Data
# =========================================================
weeks_df = load_weeks_config()
weekly_data = load_weekly_data(len(weeks_df))
daily_week_04_df = load_daily_week_04()
trend_daily_df, trend_weekly_df = load_trends_data()

# =========================================================
# Build Weekly Summary
# =========================================================
summary_rows = []
for _, week in weeks_df.iterrows():
    week_id = int(week["week_id"])
    week_df = weekly_data[week_id]
    total_qr, total_otp = get_total_values(week_df)
    otp_target = int(week["otp_verified_qr_target"])
    qr_target = int(week["qualified_request_target"])
    summary_rows.append(
        {
            "week_id": week_id,
            "week_title": week["week_title"],
            "start_date_jalali": week["start_date_jalali"],
            "end_date_jalali": week["end_date_jalali"],
            "qualified_request": total_qr,
            "otp_verified_qr": total_otp,
            "qualified_request_target": qr_target,
            "otp_verified_qr_target": otp_target,
            "otp_achievement_percent": safe_percent(total_otp, otp_target),
        }
    )
summary_df = pd.DataFrame(summary_rows)
week_titles = {f"week_{i:02d}": f"Week {i:02d}" for i in range(1, len(weeks_df) + 1)}
summary_df["week_label"] = (
    summary_df["week_title"]
    .map(week_titles)
    .fillna(summary_df["week_title"])
)

# =========================================================
# Header
# =========================================================
html_block(
    """
<div class="report-hero">
    <div class="hero-inner">
        <div>
            <div class="hero-title">QR Performance Report</div>
            <div class="hero-subtitle">
                Weekly and daily dashboard for qualified request and OTP verified QR by attribution channel
            </div>
        </div>
    </div>
</div>
"""
)

# =========================================================
# Weekly Overview
# =========================================================
html_block("""<div class="section-title">Weekly <span>Overview</span></div>""")
overview_periods = []
for start in range(0, len(summary_df), 4):
    chunk = summary_df.iloc[start : start + 4]
    first_id = int(chunk.iloc[0]["week_id"])
    last_id = int(chunk.iloc[-1]["week_id"])
    overview_periods.append(
        {
            "label": f"Weeks {first_id:02d}–{last_id:02d}",
            "df": chunk.reset_index(drop=True),
        }
    )
default_period_index = len(overview_periods) - 1 if overview_periods else 0
overview_period = st.radio(
    "Overview period",
    [p["label"] for p in overview_periods],
    index=default_period_index,
    horizontal=True,
    key="overview_period_selector",
    label_visibility="collapsed",
)
overview_df = next(p["df"] for p in overview_periods if p["label"] == overview_period)
card_cols = st.columns(len(overview_df))
for i, row in overview_df.iterrows():
    week_id = int(row["week_id"])
    week_title = row["week_label"]
    total_qr = int(row["qualified_request"])
    total_otp = int(row["otp_verified_qr"])
    otp_target = int(row["otp_verified_qr_target"])
    percent = float(row["otp_achievement_percent"])
    progress_width = min(percent, 100)
    start_date = clean_date(row["start_date_jalali"])
    end_date = clean_date(row["end_date_jalali"])
    card_html = f"""
<div class="week-card">
    <div class="week-top">
        <div>
            <div class="week-name">{week_title}</div>
            <div class="week-date">{start_date} to {end_date}</div>
        </div>
        <div class="week-index">{week_id}</div>
    </div>
    <div class="kpi-box">
        <div class="kpi-line">
            <div class="kpi-label">qualified request</div>
            <div class="kpi-value">{format_number(total_qr)}</div>
        </div>
        <div class="kpi-line">
            <div class="kpi-label">OTP verified QR</div>
            <div class="kpi-value">{format_number(total_otp)}</div>
        </div>
    </div>
    <div class="target-box">
        <div class="target-row">
            <div>OTP Target</div>
            <div>{format_number(otp_target)} | {percent}%</div>
        </div>
        <div class="progress-wrap">
            <div class="progress-bar" style="width:{progress_width}%;"></div>
        </div>
    </div>
</div>
"""
    with card_cols[i]:
        html_block(card_html)

# =========================================================
# Weekly Trends - from data/trends/weekly_trend.csv
# =========================================================
html_block("""<div class="section-title">Weekly <span>Trends</span></div>""")
if trend_weekly_df.empty:
    html_block(
        """
<div class="warning-box">
    Trends file not found. Put data in data/trends/weekly_trend.csv
</div>
"""
    )
else:
    trend_view = st.radio(
        "Trend view",
        ["Weekly Total", "Verified Breakdown", "Daily Verified"],
        horizontal=True,
        key="trend_view_selector",
    )

    fig_trend = go.Figure()
    if trend_view == "Weekly Total":
        fig_trend.add_trace(
            go.Scatter(
                x=trend_weekly_df["week_label"],
                y=trend_weekly_df["total"],
                mode="lines+markers",
                name="total",
                line=dict(color=ORANGE, width=3.5, shape="spline"),
                marker=dict(size=9, color=ORANGE, line=dict(color="#ffffff", width=1)),
                fill="tozeroy",
                fillcolor="rgba(255,138,0,0.10)",
                hovertemplate="<b>%{x}</b><br>total: %{y:,}<extra></extra>",
            )
        )
        fig_trend.update_layout(title="Weekly Trend | total", height=430)
    elif trend_view == "Verified Breakdown":
        breakdown_series = [
            ("otp_verified_count", ORANGE),
            ("ai_verified_count", ORANGE_2),
            ("manual_verified_count", "#d98200"),
            ("total_verified_qr", ORANGE_3),
        ]
        for col_name, color in breakdown_series:
            fig_trend.add_trace(
                go.Scatter(
                    x=trend_weekly_df["week_label"],
                    y=trend_weekly_df[col_name],
                    mode="lines+markers",
                    name=col_name.replace("_", " ") if col_name != "total_verified_qr" else "total verified QR",
                    line=dict(color=color, width=3.5, shape="spline"),
                    marker=dict(size=8, color=color, line=dict(color="#ffffff", width=1)),
                    hovertemplate=f"<b>%{{x}}</b><br>{col_name}: %{{y:,}}<extra></extra>",
                )
            )
        fig_trend.update_layout(title="Weekly Trend | verified breakdown", height=430)
    else:
        if trend_daily_df.empty:
            html_block("""<div class="warning-box">Daily trend rows not found.</div>""")
        else:
            daily_series = [
                ("otp_verified_count", ORANGE),
                ("ai_verified_count", ORANGE_2),
                ("manual_verified_count", "#d98200"),
                ("total_verified_qr", ORANGE_3),
            ]
            for col_name, color in daily_series:
                fig_trend.add_trace(
                    go.Scatter(
                        x=trend_daily_df["day_label"],
                        y=trend_daily_df[col_name],
                        mode="lines+markers",
                        name=col_name.replace("_", " ") if col_name != "total_verified_qr" else "total verified QR",
                        line=dict(color=color, width=3.2, shape="spline"),
                        marker=dict(size=7, color=color, line=dict(color="#ffffff", width=1)),
                        hovertemplate=f"<b>%{{x}}</b><br>{col_name}: %{{y:,}}<extra></extra>",
                    )
                )
            fig_trend.update_layout(title="Daily Trend | verified QR", height=460)

    if len(fig_trend.data) > 0:
        apply_plot_style(fig_trend)
        st.plotly_chart(fig_trend, use_container_width=True)
# =========================================================
# Weekly Tabs
# =========================================================
html_block("""<div class="section-title">Weekly <span>Channel Analysis</span></div>""")
tabs = st.tabs(summary_df["week_label"].tolist())

for tab_index, tab in enumerate(tabs, start=1):
    with tab:
        current_df = weekly_data[tab_index]
        _, channels_df = split_total_and_channels(current_df)
        total_qr, total_otp = get_total_values(current_df)

        target = int(
            summary_df.loc[
                summary_df["week_id"] == tab_index,
                "otp_verified_qr_target",
            ].iloc[0]
        )
        achievement = safe_percent(total_otp, target)

        st.markdown("")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("qualified request", format_number(total_qr))
        m2.metric("OTP verified QR", format_number(total_otp))
        m3.metric("OTP Target", format_number(target))
        m4.metric("Achievement", f"{achievement}%")

        st.divider()

        chart_left, chart_right = st.columns([1, 1.35])

        with chart_left:
            metric_choice = st.radio(
                "Channel share based on",
                ["OTP verified QR", "qualified request"],
                key=f"share_metric_{tab_index}",
                horizontal=True,
            )
            metric_col = (
                "otp_verified_qr"
                if metric_choice == "OTP verified QR"
                else "qualified_request"
            )
            fig_donut = make_donut_chart(
                channels_df,
                metric_col,
                f"Channel Share | {metric_choice}",
            )
            if fig_donut is None:
                html_block(
                    """
<div class="warning-box">
    برای نمودار سهم چنل‌ها دیتا وجود ندارد.
</div>
"""
                )
            else:
                st.plotly_chart(fig_donut, use_container_width=True)

        with chart_right:
            top10_df = (
                channels_df
                .sort_values("otp_verified_qr", ascending=False)
                .head(10)
                .copy()
            )
            top10_long = top10_df.melt(
                id_vars="attribution_title",
                value_vars=["qualified_request", "otp_verified_qr"],
                var_name="metric",
                value_name="value",
            )
            fig_bar = make_grouped_bar(
                top10_long,
                "Top 10 Channels | qualified request vs OTP verified QR",
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("#### Channel Detail")

        table_df = channels_df.sort_values("otp_verified_qr", ascending=False).copy()
        table_df["qualified_request"] = table_df["qualified_request"].map(format_number)
        table_df["otp_verified_qr"] = table_df["otp_verified_qr"].map(format_number)
        show_centered_table(table_df, height=420)

        # =================================================
        # Week 04 Daily Analysis
        # =================================================
        if tab_index == 4:
            st.divider()
            html_block("""<div class="section-title">Week 04 <span>Daily Analysis</span></div>""")

            if daily_week_04_df.empty:
                html_block(
                    """
<div class="warning-box">
    دیتای روزانه هفته چهارم پیدا نشد.
</div>
"""
                )
            else:
                daily_summary = (
                    daily_week_04_df
                    .groupby(["day_index", "date_jalali"], as_index=False)[
                        ["qualified_request", "otp_verified_qr"]
                    ]
                    .sum()
                    .sort_values("day_index")
                )

                daily_summary["date_label"] = daily_summary["date_jalali"].apply(clean_date)
                daily_summary["day_title"] = daily_summary["day_index"].apply(lambda x: f"Day {int(x)}")
                daily_summary["otp_to_qualified_rate"] = daily_summary.apply(
                    lambda r: safe_percent(r["otp_verified_qr"], r["qualified_request"]),
                    axis=1,
                )

                total_daily_qr = int(daily_summary["qualified_request"].sum())
                total_daily_otp = int(daily_summary["otp_verified_qr"].sum())
                avg_daily_otp = int(daily_summary["otp_verified_qr"].mean())
                best_day_row = daily_summary.sort_values("otp_verified_qr", ascending=False).iloc[0]

                d1, d2, d3, d4 = st.columns(4)
                d1.metric("Week 04 Qualified Total", format_number(total_daily_qr))
                d2.metric("Week 04 OTP Total", format_number(total_daily_otp))
                d3.metric("Avg Daily OTP", format_number(avg_daily_otp))
                d4.metric(
                    "Best OTP Day",
                    f"{best_day_row['day_title']}",
                    f"{format_number(best_day_row['otp_verified_qr'])}",
                )

                st.divider()

                html_block("""<div class="section-title">7 Days <span>Overview</span></div>""")

                day_card_cols = st.columns(7)

                for _, day_row in daily_summary.iterrows():
                    day_no = int(day_row["day_index"])
                    qr_val = int(day_row["qualified_request"])
                    otp_val = int(day_row["otp_verified_qr"])
                    rate_val = float(day_row["otp_to_qualified_rate"])
                    date_val = day_row["date_label"]

                    with day_card_cols[day_no - 1]:
                        html_block(
                            f"""
<div class="week-card day-card">
    <div class="week-top" style="margin-bottom:10px;">
        <div>
            <div class="week-name">Day {day_no}</div>
            <div class="week-date">{date_val}</div>
        </div>
        <div class="week-index">{day_no}</div>
    </div>
    <div class="kpi-box" style="gap:8px;">
        <div class="kpi-line">
            <div class="kpi-label">qualified</div>
            <div class="kpi-value">{format_number(qr_val)}</div>
        </div>
        <div class="kpi-line">
            <div class="kpi-label">OTP verified</div>
            <div class="kpi-value">{format_number(otp_val)}</div>
        </div>
    </div>
    <div class="target-box" style="padding:9px 10px;border-radius:14px;">
        <div class="target-row" style="margin-bottom:0;">
            <div>OTP / QR</div>
            <div>{rate_val}%</div>
        </div>
    </div>
</div>
"""
                        )

                st.divider()

                html_block("""<div class="section-title">Daily <span>Trend Chart</span></div>""")

                daily_trend_choice = st.radio(
                    "Daily trend metric",
                    ["Both", "qualified request", "OTP verified QR"],
                    horizontal=True,
                    key="daily_trend_metric_selector_week04",
                )

                fig_daily = go.Figure()

                if daily_trend_choice in ["Both", "qualified request"]:
                    fig_daily.add_trace(
                        go.Scatter(
                            x=daily_summary["day_title"],
                            y=daily_summary["qualified_request"],
                            mode="lines+markers",
                            name="qualified request",
                            line=dict(color=ORANGE, width=3.5, shape="spline"),
                            marker=dict(
                                size=9,
                                color=ORANGE,
                                line=dict(color="#ffffff", width=1),
                            ),
                            fill="tozeroy" if daily_trend_choice != "Both" else "none",
                            fillcolor="rgba(255,138,0,0.10)",
                            customdata=daily_summary[["date_label"]],
                            hovertemplate=(
                                "<b>%{x}</b><br>"
                                "Date: %{customdata[0]}<br>"
                                "qualified request: %{y:,}<extra></extra>"
                            ),
                        )
                    )

                if daily_trend_choice in ["Both", "OTP verified QR"]:
                    fig_daily.add_trace(
                        go.Scatter(
                            x=daily_summary["day_title"],
                            y=daily_summary["otp_verified_qr"],
                            mode="lines+markers",
                            name="OTP verified QR",
                            line=dict(color=ORANGE_2, width=3.5, shape="spline"),
                            marker=dict(
                                size=9,
                                color=ORANGE_2,
                                line=dict(color="#ffffff", width=1),
                            ),
                            fill="tozeroy" if daily_trend_choice != "Both" else "none",
                            fillcolor="rgba(255,179,71,0.10)",
                            customdata=daily_summary[["date_label"]],
                            hovertemplate=(
                                "<b>%{x}</b><br>"
                                "Date: %{customdata[0]}<br>"
                                "OTP verified QR: %{y:,}<extra></extra>"
                            ),
                        )
                    )

                fig_daily.update_layout(
                    title=f"Week 04 Daily Trend | {daily_trend_choice}",
                    height=430,
                )

                apply_plot_style(fig_daily)
                st.plotly_chart(fig_daily, use_container_width=True)

                st.markdown("#### Combined Daily Trend Table")

                daily_table = daily_summary.copy()
                daily_table["qualified_request_fmt"] = daily_table["qualified_request"].map(format_number)
                daily_table["otp_verified_qr_fmt"] = daily_table["otp_verified_qr"].map(format_number)
                daily_table["otp_to_qualified_rate_fmt"] = daily_table["otp_to_qualified_rate"].astype(str) + "%"

                show_centered_table(
                    daily_table,
                    columns=[
                        "day_title",
                        "date_label",
                        "qualified_request_fmt",
                        "otp_verified_qr_fmt",
                        "otp_to_qualified_rate_fmt",
                    ],
                    rename={
                        "day_title": "day",
                        "date_label": "date",
                        "qualified_request_fmt": "qualified request",
                        "otp_verified_qr_fmt": "OTP verified QR",
                        "otp_to_qualified_rate_fmt": "OTP / qualified %",
                    },
                )

                st.divider()

                html_block("""<div class="section-title">Channel <span>Trend Table</span></div>""")

                trend_metric_choice = st.radio(
                    "Trend table metric",
                    ["OTP verified QR", "qualified request"],
                    horizontal=True,
                    key="week04_channel_trend_metric",
                )

                trend_metric_col = (
                    "otp_verified_qr"
                    if trend_metric_choice == "OTP verified QR"
                    else "qualified_request"
                )

                channel_day_df = daily_week_04_df.copy()
                channel_day_df["day_col"] = channel_day_df["day_index"].apply(lambda x: f"Day {int(x)}")

                pivot_df = channel_day_df.pivot_table(
                    index="attribution_title",
                    columns="day_col",
                    values=trend_metric_col,
                    aggfunc="sum",
                    fill_value=0,
                ).reset_index()

                day_columns = [f"Day {i}" for i in range(1, 8)]

                for col in day_columns:
                    if col not in pivot_df.columns:
                        pivot_df[col] = 0

                pivot_df["Total"] = pivot_df[day_columns].sum(axis=1)
                pivot_df = pivot_df.sort_values("Total", ascending=False)

                total_row = {"attribution_title": "TOTAL"}

                for col in day_columns:
                    total_row[col] = int(pivot_df[col].sum())

                total_row["Total"] = int(pivot_df["Total"].sum())

                pivot_display = pd.concat(
                    [pd.DataFrame([total_row]), pivot_df],
                    ignore_index=True,
                )

                for col in day_columns + ["Total"]:
                    pivot_display[col] = pivot_display[col].map(format_number)

                show_centered_table(
                    pivot_display,
                    columns=["attribution_title"] + day_columns + ["Total"],
                )

                st.markdown("#### Top Channels by Day")

                top_daily = (
                    daily_week_04_df
                    .groupby(["day_index", "date_jalali", "attribution_title"], as_index=False)[
                        ["qualified_request", "otp_verified_qr"]
                    ]
                    .sum()
                )

                top_daily["day_title"] = top_daily["day_index"].apply(lambda x: f"Day {int(x)}")

                top_daily_for_chart = (
                    top_daily
                    .sort_values(["day_index", trend_metric_col], ascending=[True, False])
                    .groupby("day_index")
                    .head(5)
                )

                fig_top_daily = px.bar(
                    top_daily_for_chart,
                    x="day_title",
                    y=trend_metric_col,
                    color="attribution_title",
                    title=f"Top 5 Channels per Day | {trend_metric_choice}",
                    template="plotly_dark",
                    barmode="stack",
                    color_discrete_sequence=STACK_PALETTE,
                )

                fig_top_daily.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="#151519",
                    font=dict(color=TEXT, size=11),
                    title=dict(font=dict(color=ORANGE, size=16)),
                    margin=dict(l=18, r=18, t=55, b=55),
                    legend=dict(
                        orientation="v",
                        yanchor="top",
                        y=1,
                        xanchor="left",
                        x=1.02,
                    ),
                )

                fig_top_daily.update_xaxes(gridcolor="rgba(255,255,255,0.04)")
                fig_top_daily.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
                fig_top_daily.update_traces(
                    marker_line_color="rgba(255,255,255,0.06)",
                    marker_line_width=0.4,
                    opacity=0.94,
                )
                try_apply_rounded_bars(fig_top_daily, radius=7)

                st.plotly_chart(fig_top_daily, use_container_width=True)

                st.divider()

                html_block("""<div class="section-title">Separate <span>Daily Tabs</span></div>""")

                day_tabs = st.tabs(
                    [
                        "Day 1",
                        "Day 2",
                        "Day 3",
                        "Day 4",
                        "Day 5",
                        "Day 6",
                        "Day 7",
                    ]
                )

                for day_no, day_tab in enumerate(day_tabs, start=1):
                    with day_tab:
                        one_day_df = daily_week_04_df[
                            daily_week_04_df["day_index"] == day_no
                        ].copy()

                        if one_day_df.empty:
                            st.warning(f"برای Day {day_no} دیتا پیدا نشد.")
                            continue

                        one_day_date = clean_date(one_day_df["date_jalali"].iloc[0])
                        one_day_qr = int(one_day_df["qualified_request"].sum())
                        one_day_otp = int(one_day_df["otp_verified_qr"].sum())
                        one_day_rate = safe_percent(one_day_otp, one_day_qr)

                        html_block(
                            f"""
<div class="section-title" style="margin-top:8px;">
    Day {day_no} <span>| {one_day_date}</span>
</div>
"""
                        )

                        od1, od2, od3 = st.columns(3)

                        od1.metric("qualified request", format_number(one_day_qr))
                        od2.metric("OTP verified QR", format_number(one_day_otp))
                        od3.metric("OTP / qualified", f"{one_day_rate}%")

                        day_chart_left, day_chart_right = st.columns([1, 1.35])

                        with day_chart_left:
                            day_metric_choice = st.radio(
                                "Daily share based on",
                                ["OTP verified QR", "qualified request"],
                                horizontal=True,
                                key=f"day_{day_no}_share_metric",
                            )

                            day_metric_col = (
                                "otp_verified_qr"
                                if day_metric_choice == "OTP verified QR"
                                else "qualified_request"
                            )

                            fig_day_donut = make_donut_chart(
                                one_day_df,
                                day_metric_col,
                                f"Day {day_no} Channel Share | {day_metric_choice}",
                            )

                            if fig_day_donut is None:
                                st.warning("برای نمودار این روز دیتا وجود ندارد.")
                            else:
                                st.plotly_chart(fig_day_donut, use_container_width=True)

                        with day_chart_right:
                            one_day_top10 = (
                                one_day_df
                                .sort_values("otp_verified_qr", ascending=False)
                                .head(10)
                                .copy()
                            )

                            one_day_long = one_day_top10.melt(
                                id_vars="attribution_title",
                                value_vars=["qualified_request", "otp_verified_qr"],
                                var_name="metric",
                                value_name="value",
                            )

                            fig_day_bar = make_grouped_bar(
                                one_day_long,
                                f"Day {day_no} Top 10 Channels",
                            )

                            st.plotly_chart(fig_day_bar, use_container_width=True)

                        st.markdown(f"#### Day {day_no} Channel Detail")

                        one_day_table = one_day_df.sort_values(
                            "otp_verified_qr",
                            ascending=False,
                        ).copy()

                        one_day_table["qualified_request"] = one_day_table["qualified_request"].map(format_number)
                        one_day_table["otp_verified_qr"] = one_day_table["otp_verified_qr"].map(format_number)

                        show_centered_table(
                            one_day_table,
                            columns=[
                                "attribution_title",
                                "qualified_request",
                                "otp_verified_qr",
                            ],
                            height=420,
                        )

# =========================================================
# Footer
# =========================================================
html_block(
    """
<div class="footer-note">
    Total rows are excluded from channel charts and tables. Weekly totals use total row if available.
    Week 04 daily trend is calculated from the 7 daily CSV files.
</div>
"""
)