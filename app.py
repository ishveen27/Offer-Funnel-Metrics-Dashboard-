import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------------------------
# Page Configuration
# -------------------------------------------------
st.set_page_config(
    page_title="Offer Funnel Metrics Dashboard",
    page_icon="📄",
    layout="wide"
)

# -------------------------------------------------
# Load Dataset
# -------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("data/job_applicant_dataset.csv")

df = load_data()

# -------------------------------------------------
# Title
# -------------------------------------------------
st.title("📄 Offer Funnel Metrics Dashboard")

st.markdown("""
This dashboard analyzes recruitment data to measure offer funnel performance,
track offer acceptance, and provide insights into hiring outcomes using
real-world applicant data.
""")


# -------------------------------------------------
# Sidebar
# -------------------------------------------------
st.sidebar.header("🔎 Filters")

roles = sorted(df["Job Roles"].dropna().unique())

selected_roles = st.sidebar.multiselect(
    "Job Role",
    roles,
    default=roles
)

genders = sorted(df["Gender"].dropna().unique())

selected_gender = st.sidebar.multiselect(
    "Gender",
    genders,
    default=genders
)

age_range = st.sidebar.slider(
    "Age",
    int(df["Age"].min()),
    int(df["Age"].max()),
    (
        int(df["Age"].min()),
        int(df["Age"].max())
    )
)

filtered_df = df[
    (df["Job Roles"].isin(selected_roles)) &
    (df["Gender"].isin(selected_gender)) &
    (df["Age"].between(age_range[0], age_range[1]))
]

# -------------------------------------------------
# KPI Metrics
# -------------------------------------------------
total = len(filtered_df)

generated = total

accepted = len(
    filtered_df[
        filtered_df["Best Match"] == 1
    ]
)

rejected = len(
    filtered_df[
        filtered_df["Best Match"] == 0
    ]
)

acceptance_rate = (
    accepted / generated * 100
    if generated > 0 else 0
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("👥 Total Applicants", f"{total:,}")
c2.metric("📄 Offers Generated", f"{generated:,}")
c3.metric("✅ Offers Accepted", f"{accepted:,}")
c4.metric("❌ Offers Rejected", f"{rejected:,}")
c5.metric("📈 Acceptance Rate", f"{acceptance_rate:.1f}%")

st.divider()

# -------------------------------------------------
# Dashboard Summary
# -------------------------------------------------
st.info(f"""
### Dashboard Summary

• **Total Applicants:** {total:,}

• **Offers Generated:** {generated:,}

• **Offers Accepted:** {accepted:,}

• **Offers Rejected:** {rejected:,}

• **Acceptance Rate:** {acceptance_rate:.1f}%
""")

# -------------------------------------------------
# Offer Funnel
# -------------------------------------------------
st.subheader("📊 Offer Funnel")

funnel_df = pd.DataFrame({
    "Stage": [
        "Applicants",
        "Offers Generated",
        "Offers Accepted"
    ],
    "Count": [
        total,
        generated,
        accepted
    ]
})

fig_funnel = px.funnel(
    funnel_df,
    x="Count",
    y="Stage"
)

st.plotly_chart(fig_funnel, use_container_width=True)

# -------------------------------------------------
# Offer Status + Gender
# -------------------------------------------------
status_df = pd.DataFrame({
    "Status": ["Accepted", "Rejected"],
    "Count": [accepted, rejected]
})

fig_status = px.pie(
    status_df,
    names="Status",
    values="Count",
    hole=0.45
)

gender_df = (
    filtered_df["Gender"]
    .value_counts()
    .reset_index()
)

gender_df.columns = ["Gender", "Count"]

fig_gender = px.pie(
    gender_df,
    names="Gender",
    values="Count",
    hole=0.45
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("📌 Offer Status")
    st.plotly_chart(fig_status, use_container_width=True)

with col2:
    st.subheader("👥 Gender Distribution")
    st.plotly_chart(fig_gender, use_container_width=True)

# -------------------------------------------------
# Job Role Charts
# -------------------------------------------------
top_roles = (
    filtered_df["Job Roles"]
    .value_counts()
    .head(10)
)

role_df = top_roles.reset_index()
role_df.columns = ["Job Role", "Applicants"]

fig_role = px.bar(
    role_df,
    x="Job Role",
    y="Applicants",
    text="Applicants"
)

role_accept = (
    filtered_df[
        filtered_df["Job Roles"].isin(top_roles.index)
    ]
    .groupby("Job Roles")["Best Match"]
    .mean()
    .reset_index()
)

role_accept["Acceptance Rate"] = (
    role_accept["Best Match"] * 100
)

fig_accept = px.bar(
    role_accept,
    x="Job Roles",
    y="Acceptance Rate",
    text="Acceptance Rate"
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("💼 Top 10 Job Roles")
    st.plotly_chart(fig_role, use_container_width=True)

with col2:
    st.subheader("✅ Acceptance Rate by Job Role")
    st.plotly_chart(fig_accept, use_container_width=True)

# -------------------------------------------------
# Age Distribution
# -------------------------------------------------
st.subheader("📈 Age Distribution")

fig_age = px.histogram(
    filtered_df,
    x="Age",
    nbins=15
)

st.plotly_chart(fig_age, use_container_width=True)

# -------------------------------------------------
# Data Quality
# -------------------------------------------------
st.subheader("🛡️ Data Quality Check")

dq1, dq2, dq3 = st.columns(3)

dq1.metric(
    "Total Rows",
    len(filtered_df)
)

dq2.metric(
    "Missing Values",
    filtered_df.isnull().sum().sum()
)

dq3.metric(
    "Duplicate Rows",
    filtered_df.duplicated().sum()
)

# -------------------------------------------------
# Key Insights
# -------------------------------------------------
st.subheader("📌 Key Insights")

st.success(f"""
✔ Total Applicants: {total:,}

✔ Offers Generated: {generated:,}

✔ Offers Accepted: {accepted:,}

✔ Offers Rejected: {rejected:,}

✔ Overall Acceptance Rate: {acceptance_rate:.1f}%
""")

# -------------------------------------------------
# Download CSV
# -------------------------------------------------
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="filtered_offer_data.csv",
    mime="text/csv"
)

# -------------------------------------------------
# Applicant Records
# -------------------------------------------------
st.subheader("📄 Applicant Records")

st.dataframe(
    filtered_df,
    use_container_width=True,
    height=450
)