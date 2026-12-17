import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import date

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

    /* راست‌چین کردن فقط محتوای اصلی (بدون آسیب به منوی کناری و نمودارها) */
    .main .block-container {
        direction: rtl;
        text-align: right;
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }

    /* هدر سازمانی */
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

    /* کارت‌های KPI */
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

    /* دکمه‌ها */
    .stButton > button, .stDownloadButton > button {
        border-radius: 8px;
        font-weight: 700;
        width: 100%;
    }

    /* اصلاح نمایش نوار کناری در موبایل */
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

    /* جلوگیری از به‌هم‌ریختگی تب‌ها در موبایل */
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

# ------------------ داده‌های پیش‌فرض اولیه ------------------
def get_default_data():
    return pd.DataFrame([
        {
            "تاریخ": "2026-12-10",
            "نوع رویداد": "شبه‌حادثه (Near-Miss)",
            "سطح ریسک": "بالا",
            "بخش / پله": "پله ۱۱۲۰ - جبهه شمالی",
            "پیمانکار / واحد": "ناوگان دامپتراک کوماتسو",
            "شرح رویداد": "خروج جزئی چرخ عقب دامپتراک DT-08 از شانه جاده بر اثر دید کم شبانه",
            "علت ریشه‌ای (RCA)": "خاموشی دو پروژکتور برج نوری رمپ خروجی",
            "اقدام اصلاحی (CAPA)": "تعمیر فوری برج نوری و نصب چشم‌گربه‌ای در مسیر رمپ",
            "مسئول پیگیری": "واحد برق و تاسیسات",
            "وضعیت": "انجام و تایید شده",
        },
        {
            "تاریخ": "2026-12-12",
            "نوع رویداد": "شرایط ناایمن",
            "سطح ریسک": "متوسط",
            "بخش / پله": "رمپ سنگ‌شکن اولیه",
            "پیمانکار / واحد": "پیمانکار استخراج و بارگیری",
            "شرح رویداد": "ارتفاع خاکریز ایمنی (Berm) کمتر از استاندارد نصف قطر چرخ",
            "علت ریشه‌ای (RCA)": "ریزش خاکریز بر اثر تردد و عدم ترمیم شیفت قبل",
            "اقدام اصلاحی (CAPA)": "ترمیم خاکریز تا ارتفاع ۱.۹ متر با بلدوزر",
            "مسئول پیگیری": "سرپرست عملیات معدن",
            "وضعیت": "در حال پیگیری",
        },
        {
            "تاریخ": "2026-12-14",
            "نوع رویداد": "حادثه تجهیزات",
            "سطح ریسک": "بالا",
            "بخش / پله": "تعمیرگاه مرکزی",
            "پیمانکار / واحد": "تعمیر و نگهداری ماشین‌آلات",
            "شرح رویداد": "نشتی روغن هیدرولیک فشار قوی در جک بالابر دامپتراک DT-12",
            "علت ریشه‌ای (RCA)": "فرسودگی شیلنگ در بازرسی پیش از حرکت",
            "اقدام اصلاحی (CAPA)": "توقف دستگاه و تعویض کامل شیلنگ‌های معیوب",
            "مسئول پیگیری": "واحد مکانیک سنگین",
            "وضعیت": "در حال پیگیری",
        },
        {
            "تاریخ": "2026-12-15",
            "نوع رویداد": "عمل ناایمن",
            "سطح ریسک": "متوسط",
            "بخش / پله": "بلوک انفجاری ۳",
            "پیمانکار / واحد": "واحد حفاری و آتشکاری",
            "شرح رویداد": "ورود اپراتور لودر به حریم چال‌های خرج‌گذاری شده بدون هماهنگی",
            "علت ریشه‌ای (RCA)": "نصب ناقص نوار خطر و پرچم‌های هشدار",
            "اقدام اصلاحی (CAPA)": "فنس‌کشی رنگی بلوک آتشکاری و برگزاری TBM مجدد",
            "مسئول پیگیری": "افسر ایمنی شیفت",
            "وضعیت": "انجام و تایید شده",
        },
    ])

if "hse_df" not in st.session_state:
    st.session_state.hse_df = get_default_data()

# ------------------ هدر اصلی ------------------
st.markdown("""
<div class="hse-header">
    <h1>🚜 مرکز فرماندهی و تحلیل هوشمند HSE معدن روباز سنگ آهن</h1>
    <p>شرکت معدنی و صنعتی گهر پویش گام (معدن شماره ۲) | پایش اکسل، تحلیل ریسک، گزارش‌دهی مدیریتی و ثبت حوادث</p>
</div>
""", unsafe_allow_html=True)

# ------------------ نوار کناری (Sidebar) ------------------
with st.sidebar:
    st.markdown("### 📂 مدیریت فایل اکسل")
    uploaded_file = st.file_uploader(
        "بارگذاری فایل اکسل یا CSV گزارش‌های HSE",
        type=["xlsx", "csv"],
        help="فایل خود را بارگذاری کنید تا با داده‌های سامانه ترکیب یا جایگزین شود."
    )

    if uploaded_file is not None:
        load_mode = st.radio(
            "نحوه اعمال فایل:",
            ["جایگزینی با داده‌های فعلی", "افزودن به انتهای داده‌های فعلی"]
        )
        if st.button("✅ اعمال فایل بارگذاری‌شده"):
            try:
                new_df = (
                    pd.read_csv(uploaded_file)
                    if uploaded_file.name.endswith(".csv")
                    else pd.read_excel(uploaded_file)
                )
                if load_mode == "جایگزینی با داده‌های فعلی":
                    st.session_state.hse_df = new_df
                else:
                    st.session_state.hse_df = pd.concat(
                        [st.session_state.hse_df, new_df], ignore_index=True
                    )
                st.success(f"فایل «{uploaded_file.name}» با {len(new_df)} ردیف اعمال شد.")
            except Exception as e:
                st.error(f"خطا در خواندن فایل: {e}")

    st.divider()
    st.markdown("### 🔍 فیلترهای تحلیلی")
    df_all = st.session_state.hse_df

    type_options = sorted(df_all["نوع رویداد"].dropna().unique().tolist()) if "نوع رویداد" in df_all.columns else []
    selected_types = st.multiselect("نوع رویداد:", type_options, default=type_options)

    status_options = sorted(df_all["وضعیت"].dropna().unique().tolist()) if "وضعیت" in df_all.columns else []
    selected_status = st.multiselect("وضعیت اقدام اصلاحی:", status_options, default=status_options)

    unit_options = sorted(df_all["پیمانکار / واحد"].dropna().unique().tolist()) if "پیمانکار / واحد" in df_all.columns else []
    selected_units = st.multiselect("پیمانکار / واحد:", unit_options, default=unit_options)

    st.divider()
    # تابع تولید خروجی اکسل
    def to_excel_bytes(dataframe):
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            dataframe.to_excel(writer, index=False, sheet_name="گزارش_HSE")
        return output.getvalue()

    st.download_button(
        label="📥 دانلود فایل اکسل به‌روزشده (.xlsx)",
        data=to_excel_bytes(st.session_state.hse_df),
        file_name=f"HSE_Mining_Report_{date.today().isoformat()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

# اعمال فیلترها
filtered_df = df_all.copy()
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
    "🗂️ جدول جامع، ویرایش و خروجی",
])

# === تب ۱: داشبورد تحلیلی ===
with tab_dash:
    total_events = len(filtered_df)
    open_events = len(filtered_df[filtered_df["وضعیت"] == "در حال پیگیری"]) if "وضعیت" in filtered_df.columns else 0
    closed_events = len(filtered_df[filtered_df["وضعیت"] == "انجام و تایید شده"]) if "وضعیت" in filtered_df.columns else 0
    high_risk = len(filtered_df[filtered_df["سطح ریسک"] == "بالا"]) if "سطح ریسک" in filtered_df.columns else 0
    capa_rate = round((closed_events / total_events) * 100) if total_events > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("کل رویدادهای ثبت‌شده", f"{total_events} مورد")
    c2.metric("اقدامات اصلاحی باز", f"{open_events} مورد", delta_color="inverse")
    c3.metric("نرخ بسته‌شدن CAPA", f"{capa_rate}%")
    c4.metric("رویدادهای با ریسک بالا", f"{high_risk} مورد", delta_color="inverse")

    st.markdown("---")

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.subheader("📌 تفکیک بر اساس نوع رویداد")
        if "نوع رویداد" in filtered_df.columns and not filtered_df.empty:
            st.bar_chart(filtered_df["نوع رویداد"].value_counts(), color="#f59e0b")
        else:
            st.info("داده‌ای برای نمایش وجود ندارد.")

    with col_chart2:
        st.subheader("🚦 وضعیت اقدامات اصلاحی (CAPA)")
        if "وضعیت" in filtered_df.columns and not filtered_df.empty:
            st.bar_chart(filtered_df["وضعیت"].value_counts(), color="#10b981")
        else:
            st.info("داده‌ای برای نمایش وجود ندارد.")

    col_chart3, col_chart4 = st.columns(2)
    with col_chart3:
        st.subheader("🚜 عملکرد و توزیع بر اساس پیمانکار / واحد")
        if "پیمانکار / واحد" in filtered_df.columns and not filtered_df.empty:
            st.bar_chart(filtered_df["پیمانکار / واحد"].value_counts(), color="#06b6d4")
        else:
            st.info("داده‌ای برای نمایش وجود ندارد.")

    with col_chart4:
        st.subheader("⚠️ توزیع سطح ریسک رویدادها")
        if "سطح ریسک" in filtered_df.columns and not filtered_df.empty:
            st.bar_chart(filtered_df["سطح ریسک"].value_counts(), color="#ef4444")
        else:
            st.info("داده‌ای برای نمایش وجود ندارد.")

# === تب ۲: فرم تعاملی ثبت حادثه جدید ===
with tab_add:
    st.subheader("📝 ثبت حادثه، شبه‌حادثه یا شرایط ناایمن جدید")
    st.caption("با ثبت هر گزارش، ردیف جدید بلافاصله به جدول، نمودارها و فایل اکسل قابل دانلود اضافه می‌شود.")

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

        submitted = st.form_submit_button("💾 ثبت در سامانه و به‌روزرسانی اکسل")
        if submitted:
            if not inc_desc.strip():
                st.warning("لطفاً شرح رویداد را وارد کنید.")
            else:
                new_row = pd.DataFrame([{
                    "تاریخ": inc_date.isoformat(),
                    "نوع رویداد": inc_type,
                    "سطح ریسک": inc_risk,
                    "بخش / پله": inc_zone or "ثبت نشده",
                    "پیمانکار / واحد": inc_unit or "عمومی",
                    "شرح رویداد": inc_desc,
                    "علت ریشه‌ای (RCA)": inc_rca or "در دست بررسی",
                    "اقدام اصلاحی (CAPA)": inc_capa or "تعریف نشده",
                    "مسئول پیگیری": inc_owner or "واحد HSE",
                    "وضعیت": inc_status,
                }])
                st.session_state.hse_df = pd.concat(
                    [new_row, st.session_state.hse_df], ignore_index=True
                )
                st.success("✅ گزارش جدید با موفقیت ثبت شد! می‌توانید از منوی کناری اکسل به‌روزشده را دانلود کنید.")
                st.rerun()

# === تب ۳: جدول جامع و ویرایش ===
with tab_table:
    st.subheader("🗂️ جدول جامع و قابل ویرایش گزارش‌های HSE")
    st.caption("می‌توانید مقادیر هر سلول (مثلاً تغییر وضعیت از «در حال پیگیری» به «انجام و تایید شده») را مستقیم ویرایش کنید.")

    edited_df = st.data_editor(
        filtered_df,
        use_container_width=True,
        num_rows="dynamic",
        key="hse_data_editor",
    )

    col_save, col_dl = st.columns(2)
    with col_save:
        if st.button("💾 ذخیره تغییرات ویرایش‌شده جدول"):
            st.session_state.hse_df = edited_df.copy()
            st.success("تغییرات جدول ذخیره شد.")
    with col_dl:
        st.download_button(
            label="📥 دانلود همین جدول به صورت اکسل (.xlsx)",
            data=to_excel_bytes(edited_df),
            file_name=f"HSE_Filtered_{date.today().isoformat()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
