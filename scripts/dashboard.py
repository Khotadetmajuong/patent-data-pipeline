import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Patent Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("📊 USPTO Patent Data Dashboard")
st.markdown("*Data Pipeline Mini Project - Extra Credit*")
st.markdown(f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

# Create a new connection for each thread
@st.cache_resource
def get_connection():
    return sqlite3.connect('data/patent_db.sqlite', check_same_thread=False)

conn = get_connection()

# Load data with caching
@st.cache_data
def load_patents():
    return pd.read_sql_query("SELECT * FROM patents ORDER BY year", conn)

@st.cache_data
def load_inventors():
    return pd.read_sql_query("SELECT * FROM inventors", conn)

@st.cache_data
def load_companies():
    return pd.read_sql_query("SELECT * FROM companies", conn)

@st.cache_data
def load_patent_counts_by_year():
    return pd.read_sql_query("""
        SELECT year, COUNT(*) as num_patents
        FROM patents
        WHERE year IS NOT NULL
        GROUP BY year
        ORDER BY year
    """, conn)

@st.cache_data
def load_top_inventors(limit=20):
    return pd.read_sql_query(f"""
        SELECT i.name, COUNT(DISTINCT pi.patent_id) as patent_count
        FROM inventors i
        JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
        GROUP BY i.inventor_id
        ORDER BY patent_count DESC
        LIMIT {limit}
    """, conn)

@st.cache_data
def load_top_companies(limit=20):
    return pd.read_sql_query(f"""
        SELECT c.name, COUNT(DISTINCT pc.patent_id) as patent_count
        FROM companies c
        JOIN patent_companies pc ON c.company_id = pc.company_id
        GROUP BY c.company_id
        ORDER BY patent_count DESC
        LIMIT {limit}
    """, conn)

@st.cache_data
def load_top_countries(limit=10):
    return pd.read_sql_query(f"""
        SELECT i.country, COUNT(DISTINCT pi.patent_id) as patents
        FROM inventors i
        JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
        WHERE i.country != 'Unknown'
        GROUP BY i.country
        ORDER BY patents DESC
        LIMIT {limit}
    """, conn)

@st.cache_data
def load_country_trends():
    return pd.read_sql_query("""
        SELECT 
            p.year,
            i.country,
            COUNT(DISTINCT p.patent_id) as patents
        FROM patents p
        JOIN patent_inventors pi ON p.patent_id = pi.patent_id
        JOIN inventors i ON pi.inventor_id = i.inventor_id
        WHERE i.country IN ('US', 'JP', 'DE', 'CN', 'KR', 'GB', 'FR', 'CA')
        GROUP BY p.year, i.country
        ORDER BY p.year, patents DESC
    """, conn)

# Sidebar filters
st.sidebar.header("🔍 Filters")

# Year range filter
year_data = load_patent_counts_by_year()
min_year = int(year_data['year'].min())
max_year = int(year_data['year'].max())

year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Country filter for top countries
country_data = load_top_countries(10)
top_countries_list = country_data['country'].tolist()
selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=top_countries_list,
    default=top_countries_list[:5] if len(top_countries_list) >= 5 else top_countries_list
)

# Main content area
st.markdown("---")

# Key Metrics
st.subheader("📈 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

total_patents = pd.read_sql_query("SELECT COUNT(*) as total FROM patents", conn)['total'][0]
total_inventors = pd.read_sql_query("SELECT COUNT(*) as total FROM inventors", conn)['total'][0]
total_companies = pd.read_sql_query("SELECT COUNT(*) as total FROM companies", conn)['total'][0]
total_countries = pd.read_sql_query("SELECT COUNT(DISTINCT country) as total FROM inventors WHERE country != 'Unknown'", conn)['total'][0]

col1.metric("Total Patents", f"{total_patents:,}")
col2.metric("Total Inventors", f"{total_inventors:,}")
col3.metric("Total Companies", f"{total_companies:,}")
col4.metric("Countries", f"{total_countries:,}")

st.markdown("---")

# Visualization 1: Patents Over Time (Line Chart)
st.subheader("📅 Patent Trends Over Time")

# Filter by year range
filtered_yearly = year_data[(year_data['year'] >= year_range[0]) & (year_data['year'] <= year_range[1])]

fig1 = px.line(
    filtered_yearly, 
    x='year', 
    y='num_patents',
    title=f'Patents Granted ({year_range[0]} - {year_range[1]})',
    labels={'year': 'Year', 'num_patents': 'Number of Patents'},
    markers=True
)
fig1.update_layout(height=500)
st.plotly_chart(fig1, use_container_width=True)

st.markdown("---")

# Visualization 2: Top 10 Inventors (Bar Chart)
st.subheader("🏆 Top Inventors")

col_left, col_right = st.columns(2)

with col_left:
    limit_inventors = st.slider("Number of Top Inventors", 5, 30, 10)
    
top_inventors = load_top_inventors(limit_inventors)

fig2 = px.bar(
    top_inventors,
    x='patent_count',
    y='name',
    orientation='h',
    title=f'Top {limit_inventors} Inventors by Patent Count',
    labels={'patent_count': 'Number of Patents', 'name': 'Inventor Name'},
    color='patent_count',
    color_continuous_scale='Viridis'
)
fig2.update_layout(height=500)
st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# Visualization 3: Top Companies (Bar Chart)
st.subheader("🏢 Top Companies")

limit_companies = st.slider("Number of Top Companies", 5, 30, 10)

top_companies = load_top_companies(limit_companies)

fig3 = px.bar(
    top_companies,
    x='patent_count',
    y='name',
    orientation='h',
    title=f'Top {limit_companies} Companies by Patent Count',
    labels={'patent_count': 'Number of Patents', 'name': 'Company Name'},
    color='patent_count',
    color_continuous_scale='Plasma'
)
fig3.update_layout(height=600)
st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")

# Visualization 4: Top Countries (Pie Chart & Bar Chart)
st.subheader("🌍 Patents by Country")

top_countries_data = load_top_countries(10)

col_left2, col_right2 = st.columns(2)

with col_left2:
    fig4_pie = px.pie(
        top_countries_data,
        values='patents',
        names='country',
        title='Top 10 Countries Patent Distribution',
        hole=0.3
    )
    st.plotly_chart(fig4_pie, use_container_width=True)

with col_right2:
    fig4_bar = px.bar(
        top_countries_data,
        x='country',
        y='patents',
        title='Top 10 Countries by Patent Count',
        labels={'country': 'Country', 'patents': 'Number of Patents'},
        color='patents',
        color_continuous_scale='Cividis'
    )
    st.plotly_chart(fig4_bar, use_container_width=True)

st.markdown("---")

# Visualization 5: Country Trends Over Time (Line Chart)
st.subheader("📊 Country Patent Trends Over Time")

if selected_countries:
    country_trends = load_country_trends()
    filtered_trends = country_trends[
        (country_trends['country'].isin(selected_countries)) &
        (country_trends['year'] >= year_range[0]) &
        (country_trends['year'] <= year_range[1])
    ]
    
    fig5 = px.line(
        filtered_trends,
        x='year',
        y='patents',
        color='country',
        title=f'Patent Trends by Country ({year_range[0]} - {year_range[1]})',
        labels={'year': 'Year', 'patents': 'Number of Patents', 'country': 'Country'},
        markers=True
    )
    fig5.update_layout(height=500)
    st.plotly_chart(fig5, use_container_width=True)
else:
    st.warning("Please select at least one country from the sidebar.")

st.markdown("---")

# Visualization 6: Year-over-Year Growth
st.subheader("📈 Year-over-Year Patent Growth")

yearly_data = load_patent_counts_by_year()
yearly_data['year'] = yearly_data['year'].astype(int)
yearly_data['yoy_growth'] = yearly_data['num_patents'].pct_change() * 100

filtered_growth = yearly_data[(yearly_data['year'] >= year_range[0]) & (yearly_data['year'] <= year_range[1])]

fig6 = go.Figure()
fig6.add_trace(go.Bar(
    x=filtered_growth['year'],
    y=filtered_growth['yoy_growth'],
    marker_color=filtered_growth['yoy_growth'],
    marker_colorscale='RdYlGn',
    name='YoY Growth %'
))
fig6.add_hline(y=0, line_dash="dash", line_color="gray")
fig6.update_layout(
    title='Year-over-Year Patent Growth (%)',
    xaxis_title='Year',
    yaxis_title='Growth (%)',
    height=400
)
st.plotly_chart(fig6, use_container_width=True)

st.markdown("---")

# Raw Data Viewer
st.subheader("📄 Raw Data Viewer")

data_option = st.selectbox(
    "Select data to view",
    ["Patents", "Top Inventors", "Top Companies", "Top Countries"]
)

if data_option == "Patents":
    st.dataframe(load_patents().head(100))
elif data_option == "Top Inventors":
    st.dataframe(load_top_inventors(50))
elif data_option == "Top Companies":
    st.dataframe(load_top_companies(50))
elif data_option == "Top Countries":
    st.dataframe(load_top_countries(20))

st.markdown("---")
st.info(f"📊 Dashboard built with Streamlit | Data source: USPTO PatentsView | Total records: {total_patents:,} patents, {total_inventors:,} inventors")