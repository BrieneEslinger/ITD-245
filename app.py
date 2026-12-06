# ---------- Import Libraries ----------

import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from plotly.graph_objects import Figure


# ---------- Page Configuration ----------

st.set_page_config(
    page_title='Salary Analysis Dashboard',
    page_icon='📊',
    layout='wide'
)

'''
Changes to original file




'''
# ---------- Load Final Processed Dataset ----------

@st.cache_data
def load_data() -> pd.DataFrame:

    file_path = Path(__file__).parent / 'Final_Salary_Dataset.xlsx'

    data = pd.read_excel(
        file_path,
        engine='openpyxl'
    )

    # Remove extra spaces from column names
    data.columns = data.columns.str.strip()

    # Standardize year column name
    data = data.rename(
        columns={'Year Data Collected': 'Year'}
    )

    # Ensure numeric columns have correct data types
    numeric_columns = [
        'Year',
        'Annual salary',
        'Additional monetary compensation',
        'Converted Total Compensation'
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col],
            errors='coerce'
        )

    return data


# Assign final dataset to df
df = load_data()



st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Race
def make_race_count_bar(df: pd.DataFrame) -> Figure:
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
def make_race_count_pie(df: pd.DataFrame) -> Figure:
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

# Bar Chart: Average Total Compensation by Race
def make_race_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Race')['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Race',
        y='Converted Total Compensation',
        color='Race',
        text_auto='.3s',
        title='Average Total Compensation by Race',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by age
def make_age_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Age').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Age',
        y='Count',
        color='Age',
        text_auto=',',
        title='Number of Survey Responses by Age',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Age
def make_age_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Age').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Age',
        values='Count',
        color='Age',
        title='Percentage of Survey Responses by Age',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Average Total Compensation by Age
def make_age_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Age')['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Age',
        y='Converted Total Compensation',
        color='Age',
        text_auto='.3s',
        title='Average Total Compensation by Age',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Gender
def make_gender_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Gender').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Gender',
        y='Count',
        color='Gender',
        text_auto=',',
        title='Number of Survey Responses by Gender',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Gender
def make_gender_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Gender').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Gender',
        values='Count',
        color='Gender',
        title='Percentage of Survey Responses by Gender',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Average Total Compensation by Gender
def make_gender_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Gender')['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Gender',
        y='Converted Total Compensation',
        color='Gender',
        text_auto='.3s',
        title='Average Total Compensation by Gender',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Years of Experience
def make_experience_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Years of experience').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Years of experience',
        y='Count',
        color='Years of experience',
        text_auto=',',
        title='Number of Survey Responses by Years of experience',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Years of experience
def make_experience_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Years of experience').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Years of experience',
        values='Count',
        color='Years of experience',
        title='Percentage of Survey Responses by Years of experience',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Average Total Compensation by Years of experience
def make_experience_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Years of experience')['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Years of experience',
        y='Converted Total Compensation',
        color='Years of experience',
        text_auto='.3s',
        title='Average Total Compensation by Years of experience',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Country
def make_country_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Country').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Country',
        y='Count',
        color='Country',
        text_auto=',',
        title='Number of Survey Responses by Country',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Country
def make_country_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Country').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Country',
        values='Count',
        color='Country',
        title='Percentage of Survey Responses by Country',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Average Total Compensation by Country
def make_country_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Country')['Converted Total Compensation']
        .mean()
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
        title='Average Total Compensation by Country',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Industry
def make_industry_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Industry').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Industry',
        y='Count',
        color='Industry',
        text_auto=',',
        title='Number of Survey Responses by Industry',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Industry
def make_industry_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Industry').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Industry',
        values='Count',
        color='Industry',
        title='Percentage of Survey Responses by Industry',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Average Total Compensation by Industry
def make_industry_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Industry')['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Industry',
        y='Converted Total Compensation',
        color='Industry',
        text_auto='.3s',
        title='Average Total Compensation by Industry',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )


st.set_page_config(
    page_title='Salary Analysis Dashboard',
    layout='wide'
)

# ---------- Chart Builders ----------

# Bar Chart: Count of Records by Functional area of job
def make_function_count_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = df.groupby('Functional area of job').size().reset_index(name='Count')
    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='Functional area of job',
        y='Count',
        color='Functional area of job',
        text_auto=',',
        title='Number of Survey Responses by Functional area of job',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )


# Pie Chart: Count of Records by Functional area of job
def make_function_count_pie(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.pie()

    agg = df.groupby('Functional area of job').size().reset_index(name='Count')

    return px.pie(
        agg,
        names='Functional area of job',
        values='Count',
        color='Functional area of job',
        title='Percentage of Survey Responses by Functional area of job',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Average Total Compensation by Functional area of job
def make_function_compensation_bar(df: pd.DataFrame) -> Figure:
    if df.empty:
        return px.bar()

    agg = (
        df.groupby('Functional area of job')['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    return px.bar(
        agg,
        x='Functional area of job',
        y='Converted Total Compensation',
        color='Functional area of job',
        text_auto='.3s',
        title='Average Total Compensation by Functional area of job',
        labels={
            'Converted Total Compensation': 'Average Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )

# Bar Chart: Count of Records by U.S. State
def make_state_count_bar(df: pd.DataFrame) -> Figure:

    # Filter for United States only
    df = df[df['Country'] == 'United States']

    if df.empty:
        return px.bar()

    agg = (
        df.groupby('State')
        .size()
        .reset_index(name='Count')
    )

    agg = agg.sort_values('Count', ascending=False)

    return px.bar(
        agg,
        x='State',
        y='Count',
        color='State',
        text_auto=',',
        title='Number of Survey Responses by U.S. State',
        labels={
            'Count': 'Number of Responses',
            'State': 'U.S. State'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )







# ---------- Sidebar Filters ----------

st.sidebar.header('Dashboard Filters')

# Year range
min_year = int(df['Year'].min())
max_year = int(df['Year'].max())

if min_year == max_year:
    year_range = (min_year, max_year)
    st.sidebar.write(f'Year: {min_year}')
else:
    year_range = st.sidebar.slider(
        'Year Data Collected',
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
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

# Create multiselect filters
for col in filter_columns:

    selected_filters[col] = st.sidebar.multiselect(
        label=col,
        options=sorted(
            df[col].dropna().astype(str).unique().tolist()
        ),
        default=[],
        key=f'filter_{col}',
        placeholder='All'
    )


# ---------- Chart Grouping Selector ----------

st.sidebar.header('Chart Settings')

group_by = st.sidebar.selectbox(
    'Group Charts By',
    options=['Year'] + filter_columns,
    index=(['Year'] + filter_columns).index('Race')
)


# ---------- Filter DataFrame ----------

filtered_df = df.copy()

# Apply year range filter
filtered_df = filtered_df[
    filtered_df['Year'].between(
        year_range[0],
        year_range[1]
    )
]

# Apply categorical filters
for col, selected_values in selected_filters.items():

    if selected_values:

        filtered_df = filtered_df[
            filtered_df[col].astype(str).isin(
                selected_values
            )
        ]

# Reset index
filtered_df = filtered_df.reset_index(drop=True)


# ---------- Main Dashboard ----------

st.title('Salary Analysis Dashboard')

st.write(
    'Explore survey responses, compensation, '
    'demographics, and employment characteristics.'
)

st.caption(
    f'Displaying {len(filtered_df):,} '
    f'of {len(df):,} survey responses.'
)


# ---------- KPI Strip ----------

comp = filtered_df['Converted Total Compensation']

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    'Survey Responses',
    f'{len(filtered_df):,}'
)

c2.metric(
    'Total Compensation',
    f'${comp.sum():,.0f}'
)

c3.metric(
    'Average Compensation',
    f'${comp.mean():,.0f}'
    if comp.notna().any() else 'N/A'
)

c4.metric(
    'Median Compensation',
    f'${comp.median():,.0f}'
    if comp.notna().any() else 'N/A'
)

c5.metric(
    'Maximum Compensation',
    f'${comp.max():,.0f}'
    if comp.notna().any() else 'N/A'
)

st.divider()


# ---------- Tabs for Different Views ----------

tab1, tab2 = st.tabs([
    'Survey Response Distribution',
    'Total Compensation Distribution'
])


# Tab 1: Count of Records
with tab1:

    st.subheader(f'Survey Responses by {group_by}')

    if filtered_df.empty:

        st.warning('No records match the selected filters.')

    else:

        col1, col2 = st.columns(2)

        with col1:

            st.plotly_chart(
                make_filtered_count_bar(
                    filtered_df,
                    group_by
                ),
                width='stretch',
                key='count_bar'
            )

        with col2:

            st.plotly_chart(
                make_filtered_count_pie(
                    filtered_df,
                    group_by
                ),
                width='stretch',
                key='count_pie'
            )


# Tab 2: Total Compensation
with tab2:

    st.subheader(f'Total Compensation by {group_by}')

    if filtered_df.empty:

        st.warning('No records match the selected filters.')

    else:

        col1, col2 = st.columns(2)

        with col1:

            st.plotly_chart(
                make_filtered_compensation_bar(
                    filtered_df,
                    group_by
                ),
                width='stretch',
                key='compensation_bar'
            )

        with col2:

            st.plotly_chart(
                make_filtered_compensation_pie(
                    filtered_df,
                    group_by
                ),
                width='stretch',
                key='compensation_pie'
            )


# ---------- Raw Data ----------

with st.expander('View Filtered Raw Data'):

    st.write(
        f'Total records: {len(filtered_df):,}'
    )

    st.dataframe(
        filtered_df,
        width='stretch',
        hide_index=True
    )

    # Download filtered records
    st.download_button(
        label='Download Filtered Data (CSV)',
        data=filtered_df.to_csv(index=False).encode('utf-8'),
        file_name='Filtered_Salary_Data.csv',
        mime='text/csv'
    )
