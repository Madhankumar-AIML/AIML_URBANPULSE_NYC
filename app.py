import os
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

st.set_page_config(page_title="Urban Pulse NYC 311", page_icon="🏙️", layout="wide")

@st.cache_data
def load_data():
    db_host = os.getenv("DB_HOST", "127.0.0.1")
    db_user = os.getenv("DB_USER", "root")
    db_pass = os.getenv("DB_PASS", "")
    db_name = os.getenv("DB_NAME", "urban_pulse_db")
    try:
        engine = create_engine(f"mysql+pymysql://{db_user}:{db_pass}@{db_host}/{db_name}")
        df = pd.read_sql("SELECT * FROM service_requests", engine)
    except Exception:
        df = pd.read_csv("nyc311_cleaned.csv", low_memory=False)
    df['created_date'] = pd.to_datetime(df['created_date'], errors='coerce')
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load data from MySQL or CSV: {e}")
    st.stop()

st.title("🏙️ Urban Pulse: NYC 311 Citizen Complaint & Resolution Analytics")

# Sidebar Filters
st.sidebar.header("Filter Service Requests")
min_date, max_date = df['created_date'].min().date(), df['created_date'].max().date()
date_range = st.sidebar.date_input("Created Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

boroughs = sorted(df['borough'].dropna().unique().tolist())
selected_boroughs = st.sidebar.multiselect("Borough", options=boroughs, default=boroughs)

top_types = df['complaint_type'].value_counts().head(25).index.tolist()
selected_types = st.sidebar.multiselect("Complaint Type (Top 25)", options=top_types, default=[])

filtered_df = df[df['borough'].isin(selected_boroughs)]
if len(date_range) == 2:
    filtered_df = filtered_df[(filtered_df['created_date'].dt.date >= date_range[0]) & (filtered_df['created_date'].dt.date <= date_range[1])]
if selected_types:
    filtered_df = filtered_df[filtered_df['complaint_type'].isin(selected_types)]

if filtered_df.empty:
    st.warning("No records match your filter selection. Adjust the filters in the sidebar.")
    st.stop()

# Five Required KPIs
total_req = filtered_df['unique_key'].nunique()
closure_pct = filtered_df['is_closed'].mean() * 100
open_req = int((filtered_df['is_closed'] == 0).sum())
valid_dur = filtered_df['resolution_hours'].dropna()
median_res = valid_dur.median() if not valid_dur.empty else 0.0
over_72_pct = ((valid_dur > 72).sum() / len(valid_dur) * 100) if not valid_dur.empty else 0.0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Requests", f"{total_req:,}")
c2.metric("Recorded Closure", f"{closure_pct:.1f}%")
c3.metric("Open Requests", f"{open_req:,}")
c4.metric("Median Resolution", f"{median_res:.2f} hrs")
c5.metric("Over 72 Hours", f"{over_72_pct:.1f}%")

st.markdown("---")

# Analyst Views
tab1, tab2, tab3, tab4 = st.tabs(["📊 Complaints & Agencies", "⏰ Temporal Demand", "🗺️ Geographic Map", "📋 Data Preview"])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        top10 = filtered_df['complaint_type'].value_counts().head(10).reset_index()
        top10.columns = ['Complaint Type', 'Requests']
        fig1 = px.bar(top10, x='Requests', y='Complaint Type', orientation='h', title="Top 10 Complaint Categories")
        fig1.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig1, use_container_width=True)
    with col_b:
        ag = filtered_df['agency'].value_counts().head(10).reset_index()
        ag.columns = ['Agency', 'Requests']
        st.plotly_chart(px.bar(ag, x='Agency', y='Requests', title="Workload by Agency"), use_container_width=True)

with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        hr = filtered_df.groupby('hour')['unique_key'].count().reset_index(name='Requests')
        st.plotly_chart(px.line(hr, x='hour', y='Requests', markers=True, title="Demand by Hour of Day"), use_container_width=True)
    with col_b:
        order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        wk = filtered_df['weekday'].value_counts().reindex(order).fillna(0).reset_index()
        wk.columns = ['Weekday', 'Requests']
        st.plotly_chart(px.bar(wk, x='Weekday', y='Requests', title="Demand by Weekday"), use_container_width=True)

with tab3:
    geo = filtered_df[filtered_df['has_valid_coords'] == 1][['latitude', 'longitude']].dropna()
    if not geo.empty:
        st.map(geo.sample(min(len(geo), 5000), random_state=42))
    else:
        st.info("No valid coordinates for the selected filters.")

with tab4:
    cols = ['unique_key', 'created_date', 'closed_date', 'agency', 'complaint_type', 'borough', 'status', 'resolution_hours']
    st.dataframe(filtered_df[cols].head(100), use_container_width=True)