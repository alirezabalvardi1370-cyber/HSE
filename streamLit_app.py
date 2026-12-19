import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import base64
import json
import os
from io import BytesIO
from datetime import date, datetime
from supabase import create_client, Client

# ---------------- تنظیمات صفحه ----------------
st.set_page_config(
    page_title="مرکز فرماندهی HSE معدن روباز سنگ آهن",
    page_icon="🚜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- بارگذاری پس‌زمینه معدن (اگر فایل محلی موجود باشد) ----------------
def get_bg_base64(path: str = "mine_bg.jpg") -> str:
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

bg_b64 = get_bg_base64("mine_bg.jpg")
bg_css = (
    f'background-image: linear-gradient(135deg, rgba(11,18,32,0.86) 0%, rgba(15,23,42,0.80) 55%, rgba(66,43,36,0.72) 100%), url("data:image/jpeg;base64,{bg_b64}");'
    if bg_b64
    else "background: linear-gradient(135deg, #0B1220 0%, #111C2D 55%, #1F1B18 100%);"
)

# ---------------- استایل صنعتی و سازمانی (Dark Navy / Glassmorphic / Amber) ----------------
st.markdown(f"""
<style>
    @import url('https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css');

    html, body, [class*="css"], .stApp {{
        font-family: 'Vazirmatn', sans-serif !important;
        direction: rtl !important;
        text-align: right !important;
        color: #E2E8F0 !important;
    }}

    .stApp {{
        {bg_css}
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }}

    /* سایدبار تاریک صنعتی */
    section[data-testid="stSidebar"] {{
        background-color: rgba(11, 18, 32, 0.96) !important;
        border-left: 1px solid rgba(212, 150, 42, 0.25) !important;
    }}
    section[data-testid="stSidebar"] * {{
        color: #E2E8F0 !important;
    }}
    .brand-box {{
        padding: 14px;
        border-radius: 12px;
        background: linear-gradient(135deg, rgba(212,150,42,0.18), rgba(15,23,42,0.9));
        border: 1px solid rgba(245,158,11,0.45);
        margin-bottom: 14px;
        text-align: center;
    }}
    .brand-title {{
        font-size: 16px;
        font-weight: 800;
        color: #FBBF24 !important;
        margin: 0;
    }}
    .brand-sub {{
        font-size: 11px;
        color: #94A3B8 !important;
        margin-top: 4px;
    }}

    /* نوار فرماندهی بالا */
    .topbar {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        background: rgba(15, 23, 42, 0.85);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-right: 5px solid #F59E0B;
        padding: 12px 18px;
        border-radius: 12px;
        margin-bottom: 18px;
    }}
    .topbar-title {{
        font-size: 17px;
        font-weight: 800;
        color: #F8FAFC;
    }}
    .status-online {{
        display: inline-block;
        background: rgba(16, 185, 129, 0.16);
        color: #34D399;
        border: 1px solid rgba(16, 185, 129, 0.4);
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 12px;
        margin-right: 8px;
    }}
    .status-offline {{
        display: inline-block;
        background: rgba(239, 68, 68, 0.16);
        color: #F87171;
        border: 1px solid rgba(239, 68, 68, 0.4);
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 12px;
        margin-right: 8px;
    }}

    /* کارت‌های شیشه‌ای KPI */
    .kpi-card {{
        background: rgba(17, 28, 45, 0.80);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-top: 3px solid #F59E0B;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }}
    .kpi-card.emerald {{ border-top-color: #10B981; }}
    .kpi-card.cyan {{ border-top-color: #06B6D4; }}
    .kpi-card.red {{ border-top-color: #EF4444; }}
    .kpi-label {{
        font-size: 12px;
        color: #94A3B8;
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-size: 26px;
        font-weight: 800;
        color: #F8FAFC;
    }}
    .kpi-sub {{
        font-size: 11px;
        color: #34D399;
        margin-top: 4px;
    }}

    /* نوار لاگ زنده پایین */
    .live-logs {{
        background: rgba(11, 18, 32, 0.90);
        border: 1px solid rgba(245, 158, 11, 0.35);
        border-radius: 10px;
        padding: 10px 16px;
        margin-top: 18px;
        font-size: 12px;
        color: #CBD5E1;
    }}
    .live-logs b {{
        color: #F59E0B;
    }}

    /* فرم‌ها و دکمه‌ها */
    div[data-testid="stForm"], div.stExpander {{
        background: rgba(15, 23, 42, 0.78) !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 12px !important;
    }}
    .stButton > button, .stDownloadButton > button {{
        background: linear-gradient(90deg, #D97706, #F59E0B) !important;
        color: #0B1220 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
    }}

    /* تنظیمات چاپ */
    @media print {{
        section[data-testid="stSidebar"], .no-print, .stButton, .stDownloadButton {{
            display: none !important;
        }}
        .stApp {{
            background: #FFFFFF !important;
            color: #000000 !important;
        }}
        .kpi-card, .topbar {{
            background: #F8FAFC !important;
            color: #000000 !important;
            border: 1px solid #CBD5E1 !important;
        }}
    }}
</style>
""", unsafe_allow_html=True)

# ---------------- اتصال زنده به Supabase ----------------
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
    except Exception:
        return pd.DataFrame()

def upload_to_supabase(uploaded_file, folder: str = "general") -> str | None:
    if not supabase or uploaded_file is None:
        return None
    safe_name = f"{folder}/{date.today().isoformat()}_{int(datetime.now().timestamp())}_{uploaded_file.name}"
    try:
        supabase.storage.from_("hse-files").upload(
            path=safe_name,
            file=uploaded_file.getvalue(),
            file_options={"content-type": uploaded_file.type or "application/octet-stream"}
        )
        return supabase.storage.from_("hse-files").get_public_url(safe_name)
    except Exception as e:
        st.warning(f"آپلود فایل انجام نشد (مطمئن شوید Bucket `hse-files` در Supabase Storage ساخته شده است): {e}")
        return None

def to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Report") -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    return output.getvalue()

def print_button(label: str = "🖨️ چاپ رسمی صفحه"):
    if st.button(label, key=f"print_{label}"):
        st.components.v1.html("<script>window.parent.print();</script>", height=0)

# ---------------- دریافت زنده جداول ----------------
df_inc = fetch_table("hse_incidents")
df_mo = fetch_table("hse_mine_ops")
df_bt = fetch_table("hse_bowtie")
df_ptw = fetch_table("hse_ptw")
df_hl = fetch_table("hse_health")
df_em = fetch_table("hse_emergency")
df_con = fetch_table("hse_contractors")
df_anom = fetch_table("anomalies")
df_chk = fetch_table("checklists")

# ---------------- سایدبار ناوبری صنعتی ----------------
with st.sidebar:
    st.markdown("""
    <div class="brand-box">
        <p class="brand-title">⛨ GOHAR POOYESH HSE</p>
        <p class="brand-sub">معدن روباز سنگ آهن • شماره ۲</p>
    </div>
    """, unsafe_allow_html=True)

    menu = st.radio(
        "منوی فرماندهی",
        [
            "📊 داشبورد تحلیلی",
            "⚠️ آنومالی‌ها (جدید)",
            "✅ چک‌لیست‌ها (جدید)",
            "🚨 حوادث و RCA",
            "📋 مجوز کار (PTW/LOTO)",
            "🏔️ خاکریز و جاده معدنی",
            "🎀 ارزیابی ریسک (Bow Tie)",
            "🩺 طب کار",
            "🚒 واکنش اضطراری",
            "🚜 دامپتراک و پیمانکاران",
            "🖨️ چاپ و خروجی‌ها"
        ],
        label_visibility="collapsed"
    )

    st.divider()
    st.caption("نسخه عملیاتی • متصل به Supabase")
    if not bg_b64:
        st.caption("💡 برای نمایش عکس دامپتراک در پس‌زمینه، آن را با نام `mine_bg.jpg` کنار فایل کد بگذارید.")

# ---------------- نوار فرماندهی بالا ----------------
status_html = (
    '<span class="status-online">● ONLINE • RLS CONNECTED</span>'
    if supabase
    else '<span class="status-offline">● OFFLINE</span>'
)
now_str = datetime.now().strftime("%Y-%m-%d | %H:%M")

st.markdown(f"""
<div class="topbar">
    <div>
        <span class="topbar-title">🚜 مرکز فرماندهی HSE — شرکت معدنی و صنعتی گهر پویش گام (معدن شماره ۲)</span>
        {status_html}
    </div>
    <div style="font-size:12px; color:#CBD5E1;">{now_str}</div>
</div>
""", unsafe_allow_html=True)

# ============== صفحه ۱: داشبورد تحلیلی ==============
if menu == "📊 داشبورد تحلیلی":
    total_inc = len(df_inc)
    open_capa = len(df_inc[df_inc["status"] != "انجام و تایید شده"]) if not df_inc.empty and "status" in df_inc.columns else 0
    active_ptw = len(df_ptw[df_ptw["status"] == "فعال"]) if not df_ptw.empty and "status" in df_ptw.columns else 0
    open_anom = len(df_anom[df_anom["status"] != "بسته شده"]) if not df_anom.empty and "status" in df_anom.columns else 0
    avg_chk = round(df_chk["score_percent"].astype(float).mean(), 1) if not df_chk.empty and "score_percent" in df_chk.columns else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">کل رویدادها و شبه‌حوادث</div>
            <div class="kpi-value">{total_inc}</div>
            <div class="kpi-sub">CAPA باز: {open_capa} مورد</div>
        </div>
    """, unsafe_allow_html=True)
    k2.markdown(f"""
        <div class="kpi-card red">
            <div class="kpi-label">آنومالی‌های باز</div>
            <div class="kpi-value">{open_anom}</div>
            <div class="kpi-sub">نیازمند پیگیری میدانی</div>
        </div>
    """, unsafe_allow_html=True)
    k3.markdown(f"""
        <div class="kpi-card cyan">
            <div class="kpi-label">مجوزهای کار فعال (PTW)</div>
            <div class="kpi-value">{active_ptw}</div>
            <div class="kpi-sub">کنترل‌شده در شیفت جاری</div>
        </div>
    """, unsafe_allow_html=True)
    k4.markdown(f"""
        <div class="kpi-card emerald">
            <div class="kpi-label">میانگین انطباق چک‌لیست‌ها</div>
            <div class="kpi-value">{avg_chk}%</div>
            <div class="kpi-sub">{len(df_chk)} بازرسی ثبت‌شده</div>
        </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🎯 توزیع نوع حوادث و شبه‌حوادث")
        if not df_inc.empty and "event_type" in df_inc.columns:
            fig = px.pie(
                df_inc,
                names="event_type",
                hole=0.52,
                color_discrete_sequence=["#F59E0B", "#EF4444", "#06B6D4", "#10B981", "#D97706"]
            )
            fig.update_layout(paper_bgcolor="rgba(17,28,45,0.75)", font_color="#F8FAFC")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("هنوز گزارشی در جدول حوادث ثبت نشده است.")

    with c2:
        st.subheader("🎀 توزیع سطح ریسک (Bow Tie)")
        if not df_bt.empty and "risk_level" in df_bt.columns:
            vc = df_bt["risk_level"].value_counts().reset_index()
            fig2 = px.bar(
                vc, x="risk_level", y="count",
                labels={"risk_level": "سطح ریسک", "count": "تعداد"},
                color="risk_level",
                color_discrete_map={"بالا": "#EF4444", "متوسط": "#F59E0B", "پایین": "#10B981"}
            )
            fig2.update_layout(paper_bgcolor="rgba(17,28,45,0.75)", plot_bgcolor="rgba(0,0,0,0)", font_color="#F8FAFC")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("هنوز ارزیابی ریسکی در جدول Bow Tie ثبت نشده است.")

    # نوار لاگ زنده
    last_anom_txt = df_anom.iloc[0]["description"][:70] if not df_anom.empty and "description" in df_anom.columns else "آنومالی جدیدی ثبت نشده"
    st.markdown(f"""
    <div class="live-logs">
        <b>LIVE LOGS:</b> &nbsp; آخرین آنومالی: {last_anom_txt} &nbsp; | &nbsp; مجوزهای فعال: {active_ptw} &nbsp; | &nbsp; بازرسی‌های چک‌لیست: {len(df_chk)}
    </div>
    """, unsafe_allow_html=True)

# ============== صفحه ۲: آنومالی‌ها و آپلود ==============
elif menu == "⚠️ آنومالی‌ها (جدید)":
    st.subheader("⚠️ ثبت و پیگیری آنومالی‌ها (شرایط و اعمال ناایمن)")
    with st.expander("➕ ثبت آنومالی جدید", expanded=True):
        with st.form("form_anom", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            obs_date = c1.date_input("تاریخ", value=date.today())
            shift = c2.selectbox("شیفت", ["روز", "عصر", "شب"])
            obs_type = c3.selectbox("نوع آنومالی", ["شرایط ناایمن", "عمل ناایمن"])

            c4, c5, c6 = st.columns(3)
            location = c4.text_input("محدوده / پیت / جاده")
            contractor = c5.text_input("پیمانکار")
            risk_level = c6.selectbox("سطح ریسک", ["بحرانی", "بالا", "متوسط", "پایین"], index=2)

            desc = st.text_area("شرح آنومالی")
            action = st.text_area("اقدام اصلاحی فوری")
            up_file = st.file_uploader("آپلود عکس یا مستندات (JPG, PNG, PDF)", type=["jpg", "jpeg", "png", "pdf"])

            if st.form_submit_button("💾 ثبت آنومالی در Supabase"):
                if not desc.strip():
                    st.warning("لطفاً شرح آنومالی را وارد کنید.")
                else:
                    file_url = upload_to_supabase(up_file, folder="anomalies")
                    supabase.table("anomalies").insert({
                        "obs_date": str(obs_date), "shift": shift, "location": location,
                        "contractor": contractor, "obs_type": obs_type, "risk_level": risk_level,
                        "description": desc, "immediate_action": action, "status": "باز",
                        "attachment_url": file_url
                    }).execute()
                    st.success("✅ آنومالی ثبت شد.")
                    st.rerun()

    if not df_anom.empty:
        st.dataframe(df_anom, use_container_width=True)
        col_a, col_b = st.columns(2)
        col_a.download_button("📥 دانلود اکسل آنومالی‌ها", to_excel_bytes(df_anom, "Anomalies"), "hse_anomalies.xlsx")
        with col_b:
            print_button("🖨️ چاپ لیست آنومالی‌ها")
    else:
        st.info("هنوز آنومالی ثبت نشده است (اگر جدول `anomalies` در Supabase ساخته نشده، اسکریپت SQL را اجرا کنید).")

# ============== صفحه ۳: چک‌لیست‌های بازرسی ==============
elif menu == "✅ چک‌لیست‌ها (جدید)":
    st.subheader("✅ چک‌لیست‌های تخصصی بازرسی HSE معدن")
    questions_map = {
        "پیش‌ازکار دامپتراک و ماشین‌آلات": [
            "سالم بودن ترمز سرویس و ترمز پارکینگ",
            "عملکرد بوق دنده‌عقب و چراغ گردان",
            "وضعیت لاستیک‌ها و آج تایر",
            "کپسول آتش‌نشانی معتبر و در دسترس",
            "سالم بودن آینه‌ها و دوربین دید عقب"
        ],
        "بازرسی جاده و خاکریز ایمنی (Berm)": [
            "ارتفاع استاندارد خاکریز ایمنی (حداقل نصف قطر تایر بزرگ‌ترین دامپتراک)",
            "نبود ترک یا ریزش در لبه‌ی دیواره و رمپ",
            "آب‌پاشی مناسب و کنترل گردوغبار",
            "نصب علائم هشدار و تابلوهای محدودیت سرعت"
        ],
        "تجهیزات اضطراری و کارگاه": [
            "دسترسی آزاد به کپسول‌های اطفا حریق",
            "شارژ و تاریخ اعتبار جعبه کمک‌های اولیه",
            "کابل‌کشی ایمن و ارتینگ تجهیزات برقی",
            "استفاده صحیح پرسنل از PPE"
        ]
    }

    category = st.selectbox("نوع چک‌لیست", list(questions_map.keys()))
    c1, c2, c3 = st.columns(3)
    insp_date = c1.date_input("تاریخ بازرسی", value=date.today())
    area = c2.text_input("شماره دستگاه / محدوده")
    inspector = c3.text_input("نام بازرس")

    answers = {}
    ok_cnt = total_cnt = 0
    for q in questions_map[category]:
        ans = st.radio(q, ["OK", "NOK", "N/A"], horizontal=True, key=f"{category}_{q}")
        answers[q] = ans
        if ans in ["OK", "NOK"]:
            total_cnt += 1
            if ans == "OK":
                ok_cnt += 1

    score = round((ok_cnt / total_cnt) * 100, 1) if total_cnt else 0.0
    st.metric("درصد انطباق چک‌لیست", f"{score}%")
    notes = st.text_area("یادداشت / موارد عدم انطباق (NOK)")
    chk_file = st.file_uploader("آپلود عکس یا مستند چک‌لیست", type=["jpg", "jpeg", "png", "pdf"], key="chk_file")

    if st.button("💾 ذخیره چک‌لیست در Supabase"):
        file_url = upload_to_supabase(chk_file, folder="checklists")
        supabase.table("checklists").insert({
            "insp_date": str(insp_date), "category": category,
            "equipment_or_area": area, "inspector": inspector,
            "score_percent": score, "items": json.dumps(answers, ensure_ascii=False),
            "notes": notes, "attachment_url": file_url
        }).execute()
        st.success("✅ چک‌لیست ذخیره شد.")
        st.rerun()

    if not df_chk.empty:
        st.dataframe(df_chk, use_container_width=True)
        col_a, col_b = st.columns(2)
        col_a.download_button("📥 دانلود اکسل چک‌لیست‌ها", to_excel_bytes(df_chk, "Checklists"), "hse_checklists.xlsx")
        with col_b:
            print_button("🖨️ چاپ گزارش چک‌لیست")

# ============== صفحه ۴: حوادث و RCA ==============
elif menu == "🚨 حوادث و RCA":
    with st.expander("➕ ثبت حادثه / شبه‌حادثه جدید", expanded=False):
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

# ============== سایر ماژول‌های موجود ==============
elif menu == "📋 مجوز کار (PTW/LOTO)":
    st.subheader("📋 دفتر ثبت مجوزهای کار (PTW / LOTO) و جلسات TBM")
    if not df_ptw.empty:
        st.dataframe(df_ptw, use_container_width=True)
        st.download_button("📥 دانلود اکسل مجوزهای کار (.xlsx)", to_excel_bytes(df_ptw, "PTW"), "hse_ptw.xlsx")
    else:
        st.info("هنوز مجوز کاری ثبت نشده است.")

elif menu == "🏔️ خاکریز و جاده معدنی":
    st.subheader("🏔️ پایش خاکریزها (Berms)، جاده‌های معدنی و روشنایی شب")
    if not df_mo.empty:
        st.dataframe(df_mo, use_container_width=True)
        st.download_button("📥 دانلود اکسل پایش معدن (.xlsx)", to_excel_bytes(df_mo, "MineOps"), "hse_mine_ops.xlsx")
    else:
        st.info("هنوز گزارش پایش میدانی ثبت نشده است.")

elif menu == "🎀 ارزیابی ریسک (Bow Tie)":
    st.subheader("🎀 ماتریس ارزیابی ریسک فرآیندی به روش Bow Tie")
    if not df_bt.empty:
        st.dataframe(df_bt, use_container_width=True)
        st.download_button("📥 دانلود اکسل Bow Tie (.xlsx)", to_excel_bytes(df_bt, "BowTie"), "hse_bowtie.xlsx")
    else:
        st.info("هنوز ارزیابی ریسکی ثبت نشده است.")

elif menu == "🩺 طب کار":
    st.subheader("🩺 پایش معاینات طب کار و عوامل زیان‌آور")
    if not df_hl.empty:
        st.dataframe(df_hl, use_container_width=True)
        st.download_button("📥 دانلود اکسل طب کار (.xlsx)", to_excel_bytes(df_hl, "Health"), "hse_health.xlsx")
    else:
        st.info("هنوز پرونده طب کاری ثبت نشده است.")

elif menu == "🚒 واکنش اضطراری":
    st.subheader("🚒 سوابق مانورها و آمادگی واکنش اضطراری")
    if not df_em.empty:
        st.dataframe(df_em, use_container_width=True)
        st.download_button("📥 دانلود اکسل مانورها (.xlsx)", to_excel_bytes(df_em, "Emergency"), "hse_emergency.xlsx")
    else:
        st.info("هنوز گزارش مانوری ثبت نشده است.")

elif menu == "🚜 دامپتراک و پیمانکاران":
    st.subheader("🚜 ارزیابی فنی ناوگان دامپتراک کوماتسو و پیمانکاران")
    if not df_con.empty:
        st.dataframe(df_con, use_container_width=True)
        st.download_button("📥 دانلود اکسل پیمانکاران (.xlsx)", to_excel_bytes(df_con, "Contractors"), "hse_contractors.xlsx")
    else:
        st.info("هنوز ارزیابی پیمانکار/ماشین‌آلاتی ثبت نشده است.")

# ============== صفحه آخر: مرکز چاپ و خروجی‌ها ==============
elif menu == "🖨️ چاپ و خروجی‌ها":
    st.subheader("🖨️ مرکز چاپ رسمی و خروجی اکسل")
    st.write("می‌توانید گزارش فعلی را مستقیم چاپ کنید یا به‌صورت **PDF** ذخیره نمایید:")
    print_button("🖨️ چاپ گزارش / ذخیره PDF")
    st.divider()
    c1, c2, c3 = st.columns(3)
    if not df_inc.empty:
        c1.download_button("📥 اکسل حوادث", to_excel_bytes(df_inc, "Incidents"), "hse_incidents.xlsx")
    if not df_anom.empty:
        c2.download_button("📥 اکسل آنومالی‌ها", to_excel_bytes(df_anom, "Anomalies"), "hse_anomalies.xlsx")
    if not df_chk.empty:
        c3.download_button("📥 اکسل چک‌لیست‌ها", to_excel_bytes(df_chk, "Checklists"), "hse_checklists.xlsx")
