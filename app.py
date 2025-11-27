import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ---------------------------------------------------------
# TITLE
# ---------------------------------------------------------
st.set_page_config(page_title="NRIs per Home Dashboard", layout="wide")
st.title("🏠 India Household Abroad Members Dashboard")

st.write("""
Upload a CSV file containing household-level data to analyze  
**how many people from each home are living abroad.**  
""")

# ---------------------------------------------------------
# FILE UPLOAD
# ---------------------------------------------------------
uploaded = st.file_uploader("📤 Upload your CSV file", type=["csv"])

# ---------------------------------------------------------
# DATA CLEANING FUNCTION
# ---------------------------------------------------------
def clean_data(df):

    # Standardize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Fill missing household_id with unique values
    if "household_id" in df.columns:
        df["household_id"].fillna("HH_" + pd.util.hash_pandas_object(df).astype(str), inplace=True)

    # Replace negative or impossible values
    if "members_in_india" in df.columns:
        df["members_in_india"] = df["members_in_india"].apply(lambda x: np.nan if x < 0 else x)

    if "members_abroad" in df.columns:
        df["members_abroad"] = df["members_abroad"].apply(lambda x: np.nan if x < 0 else x)

    # Fill missing numeric values with median
    num_cols = df.select_dtypes(include=['int64', 'float64']).columns
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    # Remove duplicates
    df.drop_duplicates(inplace=True)

    return df

# ---------------------------------------------------------
# MAIN LOGIC
# ---------------------------------------------------------
if uploaded:
    df = pd.read_csv(uploaded)

    st.subheader("🛠 Raw Uploaded Data")
    st.dataframe(df.head())

    cleaned_df = clean_data(df)

    # Store to local storage (session state)
    st.session_state["cleaned_data"] = cleaned_df

    st.subheader("✨ Cleaned Data")
    st.dataframe(cleaned_df.head())

    # ---------------------------------------------------------
    # KPI CARDS
    # ---------------------------------------------------------
    total_households = cleaned_df["household_id"].nunique()
    total_abroad = cleaned_df["members_abroad"].sum()
    avg_abroad_per_home = cleaned_df["members_abroad"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric("🏘 Total Households", total_households)
    col2.metric("🌍 Total People Abroad", int(total_abroad))
    col3.metric("📊 Avg Abroad per Home", round(avg_abroad_per_home, 2))

    # ---------------------------------------------------------
    # VISUALIZATIONS
    # ---------------------------------------------------------
    st.subheader("📈 Visualizations Dashboard")

    # 1. Histogram of people abroad
    fig1 = px.histogram(cleaned_df, x="members_abroad", nbins=20,
                        title="Distribution of Members Abroad")
    st.plotly_chart(fig1, use_container_width=True)

    # 2. Compare India vs Abroad Members
    fig2 = px.scatter(cleaned_df,
                      x="members_in_india",
                      y="members_abroad",
                      title="Members in India vs Members Abroad")
    st.plotly_chart(fig2, use_container_width=True)

    # 3. State-level aggregation
    if "state" in cleaned_df.columns:
        state_df = cleaned_df.groupby("state")["members_abroad"].sum().reset_index()

        fig3 = px.bar(state_df,
                      x="state",
                      y="members_abroad",
                      title="Total Abroad Members per State")
        st.plotly_chart(fig3, use_container_width=True)
