import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import date
from supabase import create_client, Client

# ------------------ تنظیمات صفحه و استایل سازمانی RTL ------------------
st.set_page_config(
    page_title="سامانه تحلیلی HSE معدن روباز سنگ آهن",
    page_icon="🚜",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css');

    html, body, [class*="css"] {
        font-family: 'Vazirmatn', sans-serif !important;
    }

    .main .block-container {
        direction: rtl;
        text-align: right;
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }

    .hse-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #b45309 100%);
        color: #f8fafc;
        padding: 1.3rem 1.5rem;
        border-radius: 14px;
        border-right: 6px solid #f59e0b;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
    }
    .hse-header h1 {
        color: #ffffff;
        font-size: 1.35rem;
        margin: 0 0 0.35rem 0;
        font-weight: 800;
        line-height: 1.6;
    }
    .hse-header p {
        color: #e2e8f0;
        font-size: 0.85rem;
        margin: 0;
        line-height: 1.6;
    }

    div[data-testid="metric-container"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-right: 5px solid #f59e0b;
        padding: 14px 16px;
        border-radius: 10px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        direction: rtl;
        text-align: right;
    }

    .stButton > button, .stDownloadButton > button {
        border-radius: 8px;
        font-weight: 700;
        width: 100%;
    }

    section[data-testid="stSidebar"] {
        direction: ltr;
    }
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stRadio,
    section[data-testid="stSidebar"] .stMultiSelect {
        direction: rtl;
        text-align: right;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        overflow-x: auto;
        flex-wrap: nowrap;
    }
    .stTabs [data-baseweb="tab"] {
        white-space: nowrap;
    }
</style>
""", unsafe_allow_html=True)

# ------------------ اتصال به Supabase ------------------
@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

try:
    supabase = init_supabase()
    db_connected = True
except Exception as e:
    supabase = None
    db_connected = False
    st.error(f"خطا در اتصال به دیتابیس ابری Supabase: {e}")

# نگاشت نام ستون‌های دیتابیس (انگلیسی) به فارسی
COL_MAP = {
    "id": "شناسه",
    "event_date": "تاریخ",
    "event_type": "نوع رویداد",
    "risk_level": "سطح ریسک",
    "zone": "بخش / پله",
    "unit": "پیمانکار / واحد",
    "description": "شرح رویداد",
    "rca": "علت ریشه‌ای (RCA)",
    "capa": "اقدام اصلاحی (CAPA)",
    "owner": "مسئول پیگیری",
    "status": "وضعیت",
}

def load_data_from_db():
    if not db_connected:
        return pd.DataFrame(columns=list(COL_MAP.values()))
    try:
        res = supabase.table("hse_incidents").select("*").order("id", desc=True).execute()
        if res.data:
            df = pd.DataFrame(res.data)
            keep_cols = [c for c in COL_MAP.keys() if c in df.columns]
            df = df[keep_cols].rename(columns=COL_MAP)
            return df
        return pd.DataFrame(columns=list(COL_MAP.values()))
    except Exception as e:
        st.warning(f"خطا در دریافت اطلاعات از دیتابیس: {e}")
        return pd.DataFrame(columns=list(COL_MAP.values()))

# ------------------ هدر اصلی ------------------
status_badge = "🟢 متصل به دیتابیس زنده" if db_connected else "🔴 آفلاین"
st.markdown(f"""
<div class="hse-header">
    <h1>🚜 مرکز فرماندهی و تحلیل هوشمند HSE معدن روباز سنگ آهن</h1>
    <p>شرکت معدنی و صنعتی گهر پویش گام (معدن شماره ۲) | {status_badge}</p>
</div>
""", unsafe_allow_html=True)

# بارگذاری داده‌ها از Supabase
df_all = load_data_from_db()

# ------------------ نوار کناری (Sidebar) ------------------
with st.sidebar:
    st.markdown("### 🔄 همگام‌سازی زنده")
    if st.button("🔄 دریافت آخرین داده‌ها از دیتابیس"):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown("### 🔍 فیلترهای تحلیلی")
    type_options = sorted(df_all["نوع رویداد"].dropna().unique().tolist()) if "نوع رویداد" in df_all.columns and not df_all.empty else []
    selected_types = st.multiselect("نوع رویداد:", type_options, default=type_options)

    status_options = sorted(df_all["وضعیت"].dropna().unique().tolist()) if "وضعیت" in df_all.columns and not df_all.empty else []
    selected_status = st.multiselect("وضعیت اقدام اصلاحی:", status_options, default=status_options)

    unit_options = sorted(df_all["پیمانکار / واحد"].dropna().unique().tolist()) if "پیمانکار / واحد" in df_all.columns and not df_all.empty else []
    selected_units = st.multiselect("پیمانکار / واحد:", unit_options, default=unit_options)

    st.divider()
    def to_excel_bytes(dataframe):
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            dataframe.to_excel(writer, index=False, sheet_name="گزارش_HSE")
        return output.getvalue()

    st.download_button(
        label="📥 دانلود گزارش کامل اکسل (.xlsx)",
        data=to_excel_bytes(df_all),
        file_name=f"HSE_Mining_Cloud_{date.today().isoformat()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

# اعمال فیلترها
filtered_df = df_all.copy()
if not filtered_df.empty:
    if "نوع رویداد" in filtered_df.columns and selected_types:
        filtered_df = filtered_df[filtered_df["نوع رویداد"].isin(selected_types)]
    if "وضعیت" in filtered_df.columns and selected_status:
        filtered_df = filtered_df[filtered_df["وضعیت"].isin(selected_status)]
    if "پیمانکار / واحد" in filtered_df.columns and selected_units:
        filtered_df = filtered_df[filtered_df["پیمانکار / واحد"].isin(selected_units)]

# ------------------ تب‌های اصلی نرم‌افزار ------------------
tab_dash, tab_add, tab_table = st.tabs([
    "📊 داشبورد تحلیلی و KPI",
    "➕ ثبت حادثه / شبه‌حادثه جدید",
    "🗂️ جدول جامع و خروجی",
])

# === تب ۱: داشبورد تحلیلی ===
with tab_dash:
    total_events = len(filtered_df)
    open_events = len(filtered_df[filtered_df["وضعیت"] == "در حال پیگیری"]) if "وضعیت" in filtered_df.columns and not filtered_df.empty else 0
    closed_events = len(filtered_df[filtered_df["وضعیت"] == "انجام و تایید شده"]) if "وضعیت" in filtered_df.columns and not filtered_df.empty else 0
    high_risk = len(filtered_df[filtered_df["سطح ریسک"] == "بالا"]) if "سطح ریسک" in filtered_df.columns and not filtered_df.empty else 0
    capa_rate = round((closed_events / total_events) * 100) if total_events > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("کل رویدادهای ثبت‌شده", f"{total_events} مورد")
    c2.metric("اقدامات اصلاحی باز", f"{open_events} مورد", delta_color="inverse")
    c3.metric("نرخ بسته‌شدن CAPA", f"{capa_rate}%")
    c4.metric("رویدادهای با ریسک بالا", f"{high_risk} مورد", delta_color="inverse")

    st.markdown("---")

    if filtered_df.empty:
        st.info("هنوز هیچ گزارشی در دیتابیس ابری ثبت نشده است. از تب «ثبت حادثه جدید» اولین گزارش را اضافه کنید تا هم در اینجا و هم در نسخه HTML نمایش داده شود.")
    else:
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.subheader("📌 تفکیک بر اساس نوع رویداد")
            st.bar_chart(filtered_df["نوع رویداد"].value_counts(), color="#f59e0b")

        with col_chart2:
            st.subheader("🚦 وضعیت اقدامات اصلاحی (CAPA)")
            st.bar_chart(filtered_df["وضعیت"].value_counts(), color="#10b981")

        col_chart3, col_chart4 = st.columns(2)
        with col_chart3:
            st.subheader("🚜 عملکرد و توزیع بر اساس پیمانکار / واحد")
            st.bar_chart(filtered_df["پیمانکار / واحد"].value_counts(), color="#06b6d4")

        with col_chart4:
            st.subheader("⚠️ توزیع سطح ریسک رویدادها")
            st.bar_chart(filtered_df["سطح ریسک"].value_counts(), color="#ef4444")

# === تب ۲: فرم ثبت حادثه مستقیم در دیتابیس مرکزی ===
with tab_add:
    st.subheader("📝 ثبت حادثه، شبه‌حادثه یا شرایط ناایمن جدید در دیتابیس مرکزی")
    st.caption("گزارش‌های ثبت‌شده در اینجا بلافاصله در Supabase ذخیره شده و در داشبورد HTML هم در دسترس خواهند بود.")

    with st.form("enterprise_incident_form", clear_on_submit=True):
        f1, f2, f3 = st.columns(3)
        with f1:
            inc_date = st.date_input("تاریخ وقوع", value=date.today())
            inc_type = st.selectbox(
                "نوع رویداد",
                ["شبه‌حادثه (Near-Miss)", "شرایط ناایمن", "عمل ناایمن", "حادثه تجهیزات", "حادثه انسانی"],
            )
        with f2:
            inc_risk = st.selectbox("سطح ریسک", ["بالا", "متوسط", "پایین"], index=1)
            inc_zone = st.text_input("بخش / پله استخراجی", placeholder="مثلاً: پله ۱۱۴۰ - رمپ خروجی")
        with f3:
            inc_unit = st.text_input("پیمانکار / واحد", placeholder="مثلاً: ناوگان دامپتراک کوماتسو")
            inc_status = st.selectbox("وضعیت اقدام اصلاحی", ["در حال پیگیری", "انجام و تایید شده"])

        inc_desc = st.text_area("شرح دقیق رویداد")
        f4, f5, f6 = st.columns(3)
        with f4:
            inc_rca = st.text_input("علت ریشه‌ای (RCA)", placeholder="تحلیل ۵ چرا / علت سیستمی")
        with f5:
            inc_capa = st.text_input("اقدام اصلاحی (CAPA)", placeholder="اقدام پیشگیرانه ابلاغ‌شده")
        with f6:
            inc_owner = st.text_input("مسئول پیگیری", placeholder="نام واحد یا سرپرست")

        submitted = st.form_submit_button("💾 ثبت زنده در دیتابیس مرکزی")
        if submitted:
            if not db_connected:
                st.error("اتصال به دیتابیس برقرار نیست.")
            elif not inc_desc.strip():
                st.warning("لطفاً شرح رویداد را وارد کنید.")
            else:
                try:
                    payload = {
                        "event_date": inc_date.isoformat(),
                        "event_type": inc_type,
                        "risk_level": inc_risk,
                        "zone": inc_zone or "ثبت نشده",
                        "unit": inc_unit or "عمومی",
                        "description": inc_desc,
                        "rca": inc_rca or "در دست بررسی",
                        "capa": inc_capa or "تعریف نشده",
                        "owner": inc_owner or "واحد HSE",
                        "status": inc_status,
                    }
                    supabase.table("hse_incidents").insert(payload).execute()
                    st.success("✅ گزارش با موفقیت در دیتابیس ابری ذخیره شد!")
                    st.rerun()
                except Exception as e:
                    st.error(f"خطا در ثبت اطلاعات: {e}")

# === تب ۳: جدول جامع ===
with tab_table:
    st.subheader("🗂️ جدول جامع گزارش‌های زنده از Supabase")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    st.download_button(
        label="📥 دانلود همین جدول به صورت اکسل (.xlsx)",
        data=to_excel_bytes(filtered_df),
        file_name=f"HSE_Filtered_{date.today().isoformat()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
