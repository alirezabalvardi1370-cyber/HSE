import streamlit as st
import pandas as pd

st.set_page_config(page_title="داشبورد HSE معدن سنگ آهن", layout="wide")
st.title("🚜 داشبورد تحلیلی HSE معدن روباز (Streamlit)")

# ۱. بخش آپلود و تحلیل اکسل
st.header("۱. بارگذاری فایل اکسل / CSV")
uploaded = st.file_uploader("فایل اکسل یا CSV گزارش‌های HSE را انتخاب کنید", type=["xlsx", "csv"])

if uploaded:
    df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
    st.dataframe(df, use_container_width=True)
    if "وضعیت" in df.columns:
        st.bar_chart(df["وضعیت"].value_counts())

# ۲. فرم تعاملی ثبت حادثه جدید
st.header("۲. ثبت حادثه / شبه‌حادثه جدید")
with st.form("incident_form", clear_on_submit=True):
    inc_type = st.selectbox("نوع رویداد", ["شبه‌حادثه (Near-Miss)", "شرایط ناایمن", "عمل ناایمن", "حادثه تجهیزات", "حادثه انسانی"])
    desc = st.text_area("شرح رویداد")
    rca = st.text_input("علت ریشه‌ای (RCA)")
    capa = st.text_input("اقدام اصلاحی (CAPA)")
    submitted = st.form_submit_button("ثبت گزارش")

    if submitted and desc:
        st.success(f"گزارش «{inc_type}» با موفقیت ثبت شد!")
