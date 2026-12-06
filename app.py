#import streamlit as st
#import pandas as pd
#import numpy as np
#import plotly.express as px
#import datetime as dt
#import openpyxl
#from google.colab import files
#import matplotlib.pyplot as plt
#import seaborn as sns
#from plotly.graph_objects import Figure

# Load final processed dataset
@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv('Final_Salary_Dataset.csv')

# Assign final dataset to df
df = load_data()

def load_and_filter(
    Year_collected: tuple[int, int],
    Age: str,
    Gender: str,
    Race: str,
    Education: str,
    Country: str,
    State: str,
    Industry: str,
    Functional_area: str,
    Experience: str,
    Years_field: str,
    Remote: str
) -> pd.DataFrame:

    df = load_data()

    # Filter by year range
    df = df[
        (df['Year'] >= Year_collected[0]) &
        (df['Year'] <= Year_collected[1])
    ]

    # Filter by age
    if Age != 'All':
        df = df[df['Age'] == Age]
        
    # Filter by gender
    if Gender != 'All':
        df = df[df['Gender'] == Gender]

    # Filter by race
    if Race != 'All':
        df = df[df['Race'] == Race]

    # Filter by state
    if State != 'All':
        df = df[df['State'] == State]

    # Filter by industry
    if Industry != 'All':
        df = df[df['Industry'] == Industry]

    # Filter by functional area
    if Functional_area != 'All':
        df = df[df['Functional area of job'] == Functional_area]

    # Filter by experience
    if Experience != 'All':
        df = df[df['Years of experience'] == Experience]

    # Filter by Years_field
    if Years_field != 'All':
        df = df[df['Years in field'] == Years_field]

    # Filter by remote
    if Remote != 'All':
        df = df[df['Remote or on-site?'] == Remote]
    
    # Filter by education
    if Education != 'All':
        df = df[df['Highest level of education'] == Education]

    return df


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Race
def make_filtered_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Race').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Race',
        y='Count',
        color='Race',
        text_auto=',',
        title='Number of Survey Responses by Race',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Race
def make_filtered_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Race').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Race',
        values='Count',
        color='Race',
        title='Percentage of Survey Responses by Race',
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Bar Chart: Sum of Total Compensation by Filter
def make_filtered_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Country')['Converted Total Compensation']
        .sum()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Country',
        y='Converted Total Compensation',
        color='Country',
        text_auto='.3s',
        title='Sum of Total Compensation by Country',
        labels={
            'Converted Total Compensation': 'Total Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Sum of Total Compensation by Filter
def make_filtered_compensation_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = (
        df.groupby('Country')['Converted Total Compensation']
        .sum()
        .reset_index()
    )

    return px.pie(
        agg,
        names='Country',
        values='Converted Total Compensation',
        color='Country',
        title='Percentage of Total Compensation by Race',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# ---------- Sidebar Filters ----------

st.sidebar.header('Dashboard Filters')

# Year range
year_range = st.sidebar.slider(
    'Year_collected',
    min_value=int(df['Year Data Collected'].min()),
    max_value=int(df['Year Data Collected'].max()),
    value=(int(df['Year Data Collected'].min()), int(df['Year Data Collected'].max()))
)

# Categorical filter columns
filter_columns = [
    'Age',
    'Country',
    'State',
    'Industry',
    'Functional area of job',
    'Job title',
    'Remote or on-site?',
    'Years of experience',
    'Years in field',
    'Highest level of education',
    'Gender',
    'Race'
]

# Store user selections
selected_filters = {}

# Create a multiselect filter for each column
for col in filter_columns:
    selected_filters[col] = st.sidebar.multiselect(
        label=col,
        options=sorted(df[col].dropna().astype(str).unique().tolist()),
        default=[],
        key=f'filter_{col}',
        placeholder='All'
    )

# ---------- Filter DataFrame ----------

# Create a copy of the original DataFrame
filtered_df = df.copy()

# Apply year range filter
filtered_df = filtered_df[
    filtered_df['Year Data Collected'].between(
        year_range[0],
        year_range[1]
    )
]

# Apply selected categorical filters
for col, selected_values in selected_filters.items():
    if selected_values:
        filtered_df = filtered_df[
            filtered_df[col].astype(str).isin(selected_values)
        ]

# Reset index
filtered_df = filtered_df.reset_index(drop=True)

# Main area
st.title('Salary dashboard')

# Identify columns containing mixed data types
for col in filter_columns:
    types = df[col].dropna().apply(type).value_counts()

    if len(types) > 1:
        print(f'\nColumn: {col}')
        print(types)

# Identify columns containing mixed data types
for col in filter_columns:
    types = df[col].dropna().apply(type).value_counts()

    if len(types) > 1:
        print(f'\nColumn: {col}')
        print(types)

st.plotly_chart(make_filtered_count_bar(filtered_df))
st.plotly_chart(make_filtered_count_pie(filtered_df))
st.plotly_chart(make_filtered_compensation_bar(filtered_df))
st.plotly_chart(make_filtered_compensation_pie(filtered_df))

# ---------- KPI Strip ----------

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    'Survey Responses',
    f'{len(filtered_df):,}'
)

c2.metric(
    'Total Compensation',
    f"${filtered_df['Converted Total Compensation'].sum():,.0f}"
)

c3.metric(
    'Average Compensation',
    f"${filtered_df['Converted Total Compensation'].mean():,.0f}"
)

c4.metric(
    'Median Compensation',
    f"${filtered_df['Converted Total Compensation'].median():,.0f}"
)

c5.metric(
    'Maximum Compensation',
    f"${filtered_df['Converted Total Compensation'].max():,.0f}"
)

# ---------- Tabs for Different Views ----------

tab1, tab2 = st.tabs([
    'Survey Response Distribution',
    'Total Compensation Distribution'
])

# Tab 1: Count of records by race
with tab1:
    st.subheader('Survey Responses by Race')

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            make_filtered_count_bar(filtered_df),
            width='stretch',
            key='race_count_bar'
        )

    with col2:
        st.plotly_chart(
            make_filtered_count_pie(filtered_df),
            width='stretch',
            key='race_count_pie'
        )

# Tab 2: Sum of total compensation by race
with tab2:
    st.subheader('Total Compensation by Race')

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            make_filtered_compensation_bar(filtered_df),
            width='stretch',
            key='race_compensation_bar'
        )

    with col2:
        st.plotly_chart(
            make_filtered_compensation_pie(filtered_df),
            width='stretch',
            key='race_compensation_pie'
        )

# ---------- Raw Data ----------

with st.expander('View Filtered Raw Data'):
    st.write(f'Total records: {len(filtered_df):,}')
    st.dataframe(filtered_df, width='stretch', hide_index=True)

    
