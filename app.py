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


# ---------- Chart Builders ----------

# Bar Chart: Count of Records
def make_filtered_count_bar(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    if df.empty:
        return px.bar()

    agg = (
        df.groupby(group_by)
        .size()
        .reset_index(name='Count')
        .sort_values('Count', ascending=False)
    )

    fig = px.bar(
        agg,
        x=group_by,
        y='Count',
        color=group_by,
        text_auto=',',
        title=f'Number of Survey Responses by {group_by}',
        labels={'Count': 'Number of Responses'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_layout(showlegend=False)

    return fig


# Pie Chart: Count of Records
def make_filtered_count_pie(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    if df.empty:
        return px.pie()

    agg = (
        df.groupby(group_by)
        .size()
        .reset_index(name='Count')
    )

    fig = px.pie(
        agg,
        names=group_by,
        values='Count',
        color=group_by,
        title=f'Percentage of Survey Responses by {group_by}',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_traces(
        textinfo='percent',
        hovertemplate=(
            '%{label}<br>'
            'Responses: %{value:,}<br>'
            'Percentage: %{percent}'
        )
    )

    return fig


# Bar Chart: Sum of Total Compensation
def make_filtered_compensation_bar(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    if df.empty:
        return px.bar()

    agg = (
        df.groupby(group_by)['Converted Total Compensation']
        .sum()
        .reset_index()
        .sort_values(
            'Converted Total Compensation',
            ascending=False
        )
    )

    fig = px.bar(
        agg,
        x=group_by,
        y='Converted Total Compensation',
        color=group_by,
        text_auto='.3s',
        title=f'Sum of Total Compensation by {group_by}',
        labels={
            'Converted Total Compensation':
            'Total Compensation ($)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_layout(
        showlegend=False,
        yaxis_tickprefix='$'
    )

    return fig


# Pie Chart: Sum of Total Compensation
def make_filtered_compensation_pie(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    if df.empty:
        return px.pie()

    agg = (
        df.groupby(group_by)['Converted Total Compensation']
        .sum()
        .reset_index()
    )

    fig = px.pie(
        agg,
        names=group_by,
        values='Converted Total Compensation',
        color=group_by,
        title=f'Percentage of Total Compensation by {group_by}',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_traces(
        textinfo='percent',
        hovertemplate=(
            '%{label}<br>'
            'Compensation: $%{value:,.2f}<br>'
            'Percentage: %{percent}'
        )
    )

    return fig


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
