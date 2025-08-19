# src/app.py
import streamlit as st
import pandas as pd
import os
from data_cleaning import standardize_dataframe
from viz_utils import (
    top_countries_bar, category_pie, prizes_per_year_line,
    category_trends, gender_by_category_bar
)

st.set_page_config(layout='wide', page_title='Nobel Prize Explorer')

st.title("🎖️ Nobel Prize Explorer — Interactive Dashboard")
st.write("Upload a Nobel Prize CSV or use a local file at `data/raw/nobel_prize.csv` (project root).")

# Sidebar: upload or use local
st.sidebar.header("Data input")
uploaded_file = st.sidebar.file_uploader("Upload CSV file (optional)", type=['csv'])
use_local = False
local_path = "data/nobel_laureates_data.csv"
if uploaded_file is None:
    if os.path.exists(local_path):
        use_local = st.sidebar.checkbox(f"Use local CSV: {local_path}", value=True)
    else:
        st.sidebar.info("No local CSV found. Please upload a CSV or place it at data/raw/nobel_prize.csv")

@st.cache_data
def load_and_clean(uploaded):
    if uploaded is not None:
        df_raw = pd.read_csv(uploaded, low_memory=False)
    else:
        df_raw = pd.read_csv(local_path, low_memory=False)
    df_clean = standardize_dataframe(df_raw)
    return df_clean

if uploaded_file is not None:
    df = load_and_clean(uploaded_file)
elif use_local:
    df = load_and_clean(None)
else:
    st.stop()

st.sidebar.success(f"Data loaded: {len(df)} rows")

# Filters - get unique values
years = sorted(df['year'].unique())
min_year, max_year = min(years), max(years)
st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_year, max_year, (min_year, max_year), step=1)
categories = sorted(df['category'].unique())
chosen_categories = st.sidebar.multiselect("Categories (empty = all)", options=categories, default=[])
countries = sorted(df['birth_country'].unique())
chosen_countries = st.sidebar.multiselect("Countries (empty = all)", options=countries, default=[])
genders = sorted(df['sex'].unique())
chosen_genders = st.sidebar.multiselect("Genders (empty = all)", options=genders, default=[])

# apply filters
df_filt = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]
if chosen_categories:
    df_filt = df_filt[df_filt['category'].isin(chosen_categories)]
if chosen_countries:
    df_filt = df_filt[df_filt['birth_country'].isin(chosen_countries)]
if chosen_genders:
    df_filt = df_filt[df_filt['sex'].isin(chosen_genders)]

st.sidebar.write(f"Filtered rows: {len(df_filt)}")

# Tabs for analyses
tab1, tab2, tab3, tab4 = st.tabs(["Country & Category", "Yearly Trends", "Gender", "Data & Export"])

with tab1:
    st.header("Top Countries & Category Share")
    c1, c2 = st.columns((1,1))
    with c1:
        topn = st.slider("Top N countries (bar chart)", 5, 30, 15)
        fig1 = top_countries_bar(df_filt, top_n=topn)
        st.plotly_chart(fig1, use_container_width=True)
    with c2:
        fig2 = category_pie(df_filt)
        st.plotly_chart(fig2, use_container_width=True)

with tab2:
    st.header("Prizes Per Year & Category Trends")
    st.markdown("Use the year-range filter on the left to zoom on a period.")
    fig3 = prizes_per_year_line(df_filt, year_range=year_range)
    st.plotly_chart(fig3, use_container_width=True)
    st.write("Category trends (select categories below to show specific ones):")
    cats_for_trend = st.multiselect("Pick categories for trend (empty = all)", options=categories, default=[])
    chosen_for_trend = cats_for_trend if cats_for_trend else None
    fig4 = category_trends(df_filt, categories=chosen_for_trend, year_range=year_range)
    st.plotly_chart(fig4, use_container_width=True)

with tab3:
    st.header("Gender Distribution by Category")
    fig5 = gender_by_category_bar(df_filt)
    st.plotly_chart(fig5, use_container_width=True)

with tab4:
    st.header("Cleaned data & Export")
    st.write("Preview of cleaned & filtered data (first 200 rows):")
    st.dataframe(df_filt.head(200))
    csv = df_filt.to_csv(index=False).encode('utf-8')
    st.download_button("Download cleaned & filtered CSV", data=csv, file_name='cleaned_nobel_filtered.csv', mime='text/csv')

st.sidebar.markdown("---")
st.sidebar.write("Built with ❤️ — modify `src/` to adapt cleaning and visuals.")
