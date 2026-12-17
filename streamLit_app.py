import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
from datetime import date
from supabase import create_client, Client

# ---------------- تنظیمات صفحه و استایل راست‌به‌چپ (RTL) ----------------
st.set_page_config(
    page_title="مرکز فرماندهی HSE معدن روباز سنگ آهن",
    page_icon="🚜",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css');
    html, body, [class*="css"] {
        font-family: 'Vazirmatn', sans-serif !important;
        direction: rtl !important;
        text-align: right !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        flex-wrap: wrap;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(30, 41, 59, 0.08);
        border-radius: 8px 8px 0 0;
        padding: 8px 14px;
        font-weight: 600;
    }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #b45309 100%);
        padding: 22px 26px;
        border-radius: 14px;
        border-right: 6px solid #f59e0b;
        color: #f8fafc;
        margin-bottom: 20px;
    }
    .hero-banner h2 {
        margin: 0 0 6px 0;
        color: #fbbf24;
        font-size: 22px;
    }
    .hero-banner p {
        margin: 0;
        color: #e2e8f0;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- اتصال زنده به دیتابیس ابری Supabase ----------------
@st.cache_resource
def init_supabase() -> Client | None:
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception as e:
        st.error(f"خطا در اتصال به دیتابیس ابری Supabase: {e}")
        return None

supabase = init_supabase()

def fetch_table(table_name: str) -> pd.DataFrame:
    if not supabase:
        return pd.DataFrame()
    try:
        res = supabase.table(table_name).select("*").order("id", desc=True).execute()
        return pd.DataFrame(res.data) if res.data else pd.DataFrame()
    except Exception as e:
        st.warning(f"خطا در دریافت جدول `{table_name}`: {e}")
        return pd.DataFrame()

def to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Report") -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    return output.getvalue()

# ---------------- هدر اصلی ----------------
status_badge = "🟢 متصل به دیتابیس زنده" if supabase else "🔴 آفلاین"
st.markdown(f"""
<div class="hero-banner">
    <h2>🚜 مرکز فرماندهی و تحلیل HSE معدن روباز سنگ آهن</h2>
    <p>شرکت معدنی و صنعتی گهر پویش گام (معدن شماره ۲) | {status_badge}</p>
</div>
""", unsafe_allow_html=True)

# دریافت زنده همه ۷ جدول از Supabase
df_inc = fetch_table("hse_incidents")
df_mo = fetch_table("hse_mine_ops")
df_bt = fetch_table("hse_bowtie")
df_ptw = fetch_table("hse_ptw")
df_hl = fetch_table("hse_health")
df_em = fetch_table("hse_emergency")
df_con = fetch_table("hse_contractors")

# ---------------- تب‌های ۷ ماژول + داشبورد ----------------
tabs = st.tabs([
    "📊 داشبورد تحلیلی و KPI",
    "⚠️ حوادث و RCA",
    "📋 مجوز کار (PTW/LOTO)",
    "🏔️ خاکریز و جاده معدنی",
    "🎀 ارزیابی ریسک (Bow Tie)",
    "🩺 طب کار",
    "🚒 واکنش اضطراری و مانور",
    "🚜 دامپتراک و پیمانکاران"
])

# ============== تب ۱: داشبورد تحلیلی و KPI ==============
with tabs[0]:
    col1, col2, col3, col4 = st.columns(4)
    total_inc = len(df_inc)
    open_capa = len(df_inc[df_inc["status"] != "انجام و تایید شده"]) if not df_inc.empty and "status" in df_inc.columns else 0
    active_ptw = len(df_ptw[df_ptw["status"] == "فعال"]) if not df_ptw.empty and "status" in df_ptw.columns else 0
    open_mo = len(df_mo[df_mo["status"] != "ایمن و مطابق استاندارد"]) if not df_mo.empty and "status" in df_mo.columns else 0

    col1.metric("کل رویدادهای ثبت‌شده", f"{total_inc} مورد")
    col2.metric("اقدامات اصلاحی باز (CAPA)", f"{open_capa} مورد")
    col3.metric("مجوزهای کار فعال (PTW)", f"{active_ptw} مورد")
    col4.metric("نواقص باز جاده و خاکریز", f"{open_mo} مورد")

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🎯 توزیع نوع حوادث و شبه‌حوادث")
        if not df_inc.empty and "event_type" in df_inc.columns:
            fig = px.pie(
                df_inc,
                names="event_type",
                hole=0.45,
                color_discrete_sequence=["#f59e0b", "#d97706", "#fbbf24", "#10b981", "#06b6d4"]
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("هنوز گزارشی در جدول حوادث ثبت نشده است.")

    with c2:
        st.subheader("🎀 توزیع سطح ریسک (Bow Tie)")
        if not df_bt.empty and "risk_level" in df_bt.columns:
            fig2 = px.bar(
                df_bt["risk_level"].value_counts().reset_index(),
                x="risk_level",
                y="count",
                labels={"risk_level": "سطح ریسک", "count": "تعداد"},
                color="risk_level",
                color_discrete_map={"بالا": "#ef4444", "متوسط": "#f59e0b", "پایین": "#10b981"}
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("هنوز ارزیابی ریسکی در جدول Bow Tie ثبت نشده است.")

# ============== تب ۲: حوادث، شبه‌حادثه و RCA ==============
with tabs[1]:
    with st.expander("➕ ثبت حادثه / شبه‌حادثه جدید در Supabase", expanded=False):
        with st.form("form_inc", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns(3)
            ev_date = fc1.date_input("تاریخ رویداد", value=date.today())
            ev_type = fc2.selectbox("نوع رویداد", ["شبه‌حادثه (Near-Miss)", "ناهنجاری / شرایط ناایمن", "عمل ناایمن (Unsafe Act)", "حادثه خسارتی تجهیزات", "حادثه انسانی"])
            risk = fc3.selectbox("سطح ریسک", ["بالا", "متوسط", "پایین"], index=1)
            zone = fc1.text_input("بخش / پله استخراجی", placeholder="مثلاً: رمپ خروجی")
            unit = fc2.text_input("واحد / ناوگان", placeholder="مثلاً: دامپتراک کوماتسو")
            status = fc3.selectbox("وضعیت", ["در حال پیگیری", "انجام و تایید شده"])
            desc = st.text_area("شرح رویداد")
            rca = st.text_input("علت ریشه‌ای (RCA)")
            capa = st.text_input("اقدام اصلاحی (CAPA) و درس‌آموخته")
            if st.form_submit_button("💾 ثبت زنده در Supabase"):
                supabase.table("hse_incidents").insert({
                    "event_date": str(ev_date), "event_type": ev_type, "risk_level": risk,
                    "zone": zone, "unit": unit, "description": desc, "rca": rca,
                    "capa": capa, "owner": "واحد HSE", "status": status
                }).execute()
                st.success("✅ گزارش با موفقیت ثبت شد!")
                st.rerun()

    st.subheader("📂 جدول جامع حوادث و شبه‌حوادث")
    if not df_inc.empty:
        st.dataframe(df_inc, use_container_width=True)
        st.download_button("📥 دانلود اکسل حوادث (.xlsx)", to_excel_bytes(df_inc, "Incidents"), "hse_incidents.xlsx")
    else:
        st.info("داده‌ای موجود نیست.")

# ============== تب ۳: مجوز کار (PTW / LOTO) ==============
with tabs[2]:
    st.subheader("📋 دفتر ثبت مجوزهای کار (PTW / LOTO) و جلسات TBM")
    if not df_ptw.empty:
        st.dataframe(df_ptw, use_container_width=True)
        st.download_button("📥 دانلود اکسل مجوزهای کار (.xlsx)", to_excel_bytes(df_ptw, "PTW"), "hse_ptw.xlsx")
    else:
        st.info("هنوز مجوز کاری در دیتابیس ابری ثبت نشده است.")

# ============== تب ۴: خاکریز، جاده معدنی و شب‌کاری ==============
with tabs[3]:
    st.subheader("🏔️ پایش خاکریزها (Berms)، جاده‌های معدنی و روشنایی شب")
    if not df_mo.empty:
        st.dataframe(df_mo, use_container_width=True)
        st.download_button("📥 دانلود اکسل پایش معدن (.xlsx)", to_excel_bytes(df_mo, "MineOps"), "hse_mine_ops.xlsx")
    else:
        st.info("هنوز گزارش پایش میدانی ثبت نشده است.")

# ============== تب ۵: ارزیابی ریسک (Bow Tie) ==============
with tabs[4]:
    st.subheader("🎀 ماتریس ارزیابی ریسک فرآیندی به روش Bow Tie")
    if not df_bt.empty:
        st.dataframe(df_bt, use_container_width=True)
        st.download_button("📥 دانلود اکسل Bow Tie (.xlsx)", to_excel_bytes(df_bt, "BowTie"), "hse_bowtie.xlsx")
    else:
        st.info("هنوز ارزیابی ریسکی ثبت نشده است.")

# ============== تب ۶: طب کار ==============
with tabs[5]:
    st.subheader("🩺 پایش معاینات طب کار و عوامل زیان‌آور")
    if not df_hl.empty:
        st.dataframe(df_hl, use_container_width=True)
        st.download_button("📥 دانلود اکسل طب کار (.xlsx)", to_excel_bytes(df_hl, "Health"), "hse_health.xlsx")
    else:
        st.info("هنوز پرونده طب کاری ثبت نشده است.")

# ============== تب ۷: واکنش اضطراری و مانور ==============
with tabs[6]:
    st.subheader("🚒 سوابق مانورها و آمادگی واکنش اضطراری")
    if not df_em.empty:
        st.dataframe(df_em, use_container_width=True)
        st.download_button("📥 دانلود اکسل مانورها (.xlsx)", to_excel_bytes(df_em, "Emergency"), "hse_emergency.xlsx")
    else:
        st.info("هنوز گزارش مانوری ثبت نشده است.")

# ============== تب ۸: دامپتراک کوماتسو و پیمانکاران ==============
with tabs[7]:
    st.subheader("🚜 ارزیابی فنی ناوگان دامپتراک کوماتسو و پیمانکاران")
    if not df_con.empty:
        st.dataframe(df_con, use_container_width=True)
        st.download_button("📥 دانلود اکسل پیمانکاران (.xlsx)", to_excel_bytes(df_con, "Contractors"), "hse_contractors.xlsx")
    else:
        st.info("هنوز ارزیابی پیمانکار/ماشین‌آلاتی ثبت نشده است.")
