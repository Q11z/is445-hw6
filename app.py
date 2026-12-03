# put streamlit code here as needed

import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(
    page_title="Bigfoot Sightings Explorer",
    page_icon="🔎",
    layout="wide"
)

DATA_URL = (
    "https://raw.githubusercontent.com/"
    "UIUC-iSchool-DataViz/is445_data/main/"
    "bfro_reports_fall2022.csv"
)

MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_URL, low_memory=False)

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce", format="mixed"
    )

    df = df.dropna(
        subset=["date", "classification", "state"]
    ).copy()

    df["classification"] = (
        df["classification"].astype(str).str.strip()
    )
    df["state"] = df["state"].astype(str).str.strip()

    df = df[
        (df["classification"] != "") &
        (df["state"] != "")
    ].copy()

    df["month_number"] = df["date"].dt.month
    df["Month"] = df["month_number"].apply(
        lambda m: MONTHS[m - 1]
    )

    season_map = {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Fall", 10: "Fall", 11: "Fall"
    }

    df["Season"] = df["month_number"].map(season_map)
    return df


st.title("🔎 Bigfoot Sightings Explorer")
st.write(
    "Exploring seasonal patterns and report "
    "classifications across the United States."
)

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load the dataset: {e}")
    st.stop()

st.metric("Reports with usable data", f"{len(df):,}")

# -------- Visualization 1 --------

st.header("1. Monthly Reports by Classification")

heatmap_data = (
    df.groupby(["Month", "classification"])
      .size()
      .reset_index(name="Reports")
)

chart1 = (
    alt.Chart(heatmap_data)
    .mark_rect(stroke="white", strokeWidth=1)
    .encode(
        x=alt.X("Month:N", sort=MONTHS, title="Month"),
        y=alt.Y(
            "classification:N",
            title="Report Classification"
        ),
        color=alt.Color(
            "Reports:Q",
            scale=alt.Scale(scheme="blues"),
            title="Number of Reports"
        ),
        tooltip=[
            alt.Tooltip("Month:N"),
            alt.Tooltip("classification:N"),
            alt.Tooltip("Reports:Q")
        ]
    )
    .properties(height=260)
)

st.altair_chart(chart1, use_container_width=True)

st.write(
    "This heatmap examines how the number of reported "
    "Bigfoot sightings varies by month and report "
    "classification. Months and classifications use "
    "nominal encodings, while a sequential blue color "
    "scale represents the quantitative report counts. "
    "I converted the date column to datetime, removed "
    "records missing required information, extracted "
    "the month, and grouped the observations. "
    "With more time, I would compare these counts "
    "with reporting exposure and population data."
)

# -------- Visualization 2 --------

st.header("2. Classification Mix Across States")

st.write(
    "Choose a season to explore how the distribution "
    "of report classifications changes across states."
)

selected_season = st.selectbox(
    "Select Season",
    ["All Seasons", "Winter", "Spring", "Summer", "Fall"]
)

if selected_season == "All Seasons":
    filtered = df.copy()
else:
    filtered = df[df["Season"] == selected_season].copy()

top_states = (
    filtered["state"]
    .value_counts()
    .head(12)
    .index
    .tolist()
)

filtered = filtered[filtered["state"].isin(top_states)]

counts = (
    filtered.groupby(["state", "classification"])
    .size()
    .reset_index(name="Reports")
)

counts["Total"] = counts.groupby("state")["Reports"].transform("sum")
counts["Share"] = counts["Reports"] / counts["Total"] * 100

chart2 = (
    alt.Chart(counts)
    .mark_bar()
    .encode(
        x=alt.X(
            "Share:Q",
            stack="zero",
            title="Share of Reports (%)",
            scale=alt.Scale(domain=[0, 100])
        ),
        y=alt.Y(
            "state:N",
            sort=top_states,
            title="State"
        ),
        color=alt.Color(
            "classification:N",
            title="Report Classification"
        ),
        tooltip=[
            alt.Tooltip("state:N", title="State"),
            alt.Tooltip(
                "classification:N",
                title="Classification"
            ),
            alt.Tooltip("Reports:Q"),
            alt.Tooltip(
                "Share:Q",
                title="Share (%)",
                format=".1f"
            )
        ]
    )
    .properties(height=430)
)

st.altair_chart(chart2, use_container_width=True)

st.write(
    "This normalized stacked bar chart compares "
    "the proportion of report classifications across "
    "the twelve states with the most reports in the "
    "selected season. State and classification are "
    "nominal variables, while percentage is "
    "quantitative. Different colors distinguish "
    "classifications, and the normalized scale makes "
    "comparisons possible despite differences in "
    "total report volume. The Streamlit dropdown "
    "filters reports by season and recalculates both "
    "the state ranking and percentages. With more "
    "time, I would add confidence intervals and "
    "account for differences in reporting rates."
)

# -------- Methodology and Academic Integrity --------

st.divider()
st.subheader("Data and Methods")

st.write(
    "Data source: BFRO reports dataset provided for "
    "UIUC IS445. The analysis uses Python, Pandas, "
    "Altair, and Streamlit. Invalid dates and missing "
    "required fields are excluded. Report counts "
    "represent observations in the dataset, not "
    "verified sightings or population-adjusted rates."
)

st.subheader("Relationship to Homework 5")

st.write(
    "This application uses the same BFRO dataset as "
    "my Homework 5 project, but the visualizations "
    "and accompanying explanations are new. "
    "Homework 5 compared total reports by state and "
    "annual trends by classification. Homework 6 "
    "instead examines monthly patterns and "
    "classification percentages, with an interactive "
    "season filter implemented in Streamlit."
)
