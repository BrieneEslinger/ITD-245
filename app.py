# ============================================================
# SALARY ANALYSIS DASHBOARD
# ============================================================


# ============================================================
# IMPORT LIBRARIES
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from plotly.graph_objects import Figure


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title='Salary Analysis Dashboard',
    page_icon='📊',
    layout='wide',
    initial_sidebar_state='expanded'
)


# ============================================================
# LOAD FINAL PROCESSED DATASET
# ============================================================

@st.cache_data
def load_data() -> pd.DataFrame:

    file_path = (
        Path(__file__).parent / 'Final_Salary_Dataset.xlsx'
    )

    data = pd.read_excel(
        file_path,
        engine='openpyxl'
    )

    # Remove extra spaces from column names
    data.columns = data.columns.str.strip()

    # Standardize year column name
    if 'Year' not in data.columns:
        data = data.rename(
            columns={'Year Data Collected': 'Year'}
        )

    # Identify numeric columns
    numeric_columns = [
        'Year',
        'Annual salary',
        'Additional monetary compensation',
        'Converted Total Compensation'
    ]

    # Convert numeric columns
    for col in numeric_columns:

        if col in data.columns:

            data[col] = pd.to_numeric(
                data[col],
                errors='coerce'
            )

    return data


# ---------- Assign Dataset to DataFrame ----------

try:

    df = load_data()

except Exception as error:

    st.error(f'Unable to load dataset: {error}')

    st.stop()


# ============================================================
# VALIDATE REQUIRED COLUMNS
# ============================================================

required_columns = [
    'Year',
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
    'Race',
    'Converted Total Compensation'
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    st.error(
        f'Missing required columns: {missing_columns}'
    )

    st.stop()


# Check for empty dataset
if df.empty:

    st.error('The dataset does not contain any records.')

    st.stop()


# Check for valid year values
if df['Year'].dropna().empty:

    st.error('The Year column does not contain valid years.')

    st.stop()


# ============================================================
# CHART SETTINGS
# ============================================================

# Compensation column
compensation_column = 'Converted Total Compensation'

# Chart color palette
chart_palette = px.colors.qualitative.Set3


# ============================================================
# PREPARE CHART DATA
# ============================================================

def prepare_chart_data(
    df: pd.DataFrame,
    group_by: str
) -> pd.DataFrame:

    data = df.copy()

    # Restrict State analysis to United States only
    if group_by == 'State':

        data = data[
            data['Country']
            .astype(str)
            .str.strip()
            .str.lower()
            .eq('united states')
        ]

    # Remove missing grouping values
    data = data.dropna(
        subset=[group_by]
    )

    # Remove blank grouping values
    data = data[
        data[group_by]
        .astype(str)
        .str.strip()
        .ne('')
    ]

    # Standardize grouping values
    data[group_by] = (
        data[group_by]
        .astype(str)
        .str.strip()
    )

    return data


# ============================================================
# CHART BUILDER 1
# BAR CHART: COUNT OF SURVEY RESPONSES
# ============================================================

def make_filtered_count_bar(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    df = prepare_chart_data(
        df,
        group_by
    )

    if df.empty:

        return px.bar(
            title='No matching records'
        )

    # Group records and calculate counts
    agg = (
        df.groupby(group_by)
        .size()
        .reset_index(name='Count')
    )

    # Sort counts
    agg = agg.sort_values(
        'Count',
        ascending=False
    )

    # Assign chart label
    group_label = (
        'U.S. State'
        if group_by == 'State'
        else group_by
    )

    # Create bar chart
    fig = px.bar(
        agg,
        x=group_by,
        y='Count',
        color=group_by,
        text_auto=',',
        title=f'Number of Survey Responses by {group_label}',
        labels={
            'Count': 'Number of Responses',
            group_by: group_label
        },
        color_discrete_sequence=chart_palette
    )

    # Format chart layout
    fig.update_layout(
        showlegend=False,
        xaxis_type='category',
        xaxis_tickangle=-45,
        height=500,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=100
        )
    )

    # Format hover information
    fig.update_traces(
        hovertemplate=(
            '%{x}<br>'
            'Survey Responses: %{y:,}'
            '<extra></extra>'
        )
    )

    return fig


# ============================================================
# CHART BUILDER 2
# PIE CHART: PERCENTAGE OF SURVEY RESPONSES
# ============================================================

def make_filtered_count_pie(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    df = prepare_chart_data(
        df,
        group_by
    )

    if df.empty:

        return px.pie(
            title='No matching records'
        )

    # Group records and calculate counts
    agg = (
        df.groupby(group_by)
        .size()
        .reset_index(name='Count')
    )

    # Sort counts
    agg = agg.sort_values(
        'Count',
        ascending=False
    )

    # Assign chart label
    group_label = (
        'U.S. State'
        if group_by == 'State'
        else group_by
    )

    # Create pie chart
    fig = px.pie(
        agg,
        names=group_by,
        values='Count',
        color=group_by,
        title=f'Percentage of Survey Responses by {group_label}',
        color_discrete_sequence=chart_palette
    )

    # Format pie chart
    fig.update_traces(
        textinfo='percent',
        marker=dict(
            line=dict(
                color='white',
                width=1
            )
        ),
        hovertemplate=(
            '%{label}<br>'
            'Survey Responses: %{value:,}<br>'
            'Percentage: %{percent}'
            '<extra></extra>'
        )
    )

    # Format chart layout
    fig.update_layout(
        height=500,
        legend_title_text=group_label,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    return fig


# ============================================================
# CHART BUILDER 3
# BAR CHART: AVERAGE TOTAL COMPENSATION
# ============================================================

def make_filtered_compensation_bar(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    df = prepare_chart_data(
        df,
        group_by
    )

    # Remove missing compensation values
    df = df.dropna(
        subset=[compensation_column]
    )

    if df.empty:

        return px.bar(
            title='No matching compensation records'
        )

    # Group records and calculate average compensation
    agg = (
        df.groupby(group_by)[compensation_column]
        .mean()
        .reset_index()
    )

    # Sort average compensation
    agg = agg.sort_values(
        compensation_column,
        ascending=False
    )

    # Assign chart label
    group_label = (
        'U.S. State'
        if group_by == 'State'
        else group_by
    )

    # Create bar chart
    fig = px.bar(
        agg,
        x=group_by,
        y=compensation_column,
        color=group_by,
        text_auto='.3s',
        title=f'Average Total Compensation by {group_label}',
        labels={
            compensation_column:
                'Average Compensation ($)',
            group_by:
                group_label
        },
        color_discrete_sequence=chart_palette
    )

    # Format chart layout
    fig.update_layout(
        showlegend=False,
        yaxis_tickprefix='$',
        xaxis_type='category',
        xaxis_tickangle=-45,
        height=500,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=100
        )
    )

    # Format hover information
    fig.update_traces(
        hovertemplate=(
            '%{x}<br>'
            'Average Compensation: $%{y:,.2f}'
            '<extra></extra>'
        )
    )

    return fig


# ============================================================
# SUMMARY STATISTICS BUILDER
# ============================================================

def make_summary_table(
    df: pd.DataFrame,
    group_by: str
) -> pd.DataFrame:

    df = prepare_chart_data(
        df,
        group_by
    )

    # Calculate summary statistics
    summary = (
        df.groupby(group_by)[compensation_column]
        .agg(
            Survey_Responses='size',
            Valid_Compensation_Responses='count',
            Total_Compensation='sum',
            Average_Compensation='mean',
            Median_Compensation='median',
            Minimum_Compensation='min',
            Maximum_Compensation='max'
        )
        .reset_index()
    )

    # Calculate percentage of survey responses
    summary['Percentage (%)'] = (
        summary['Survey_Responses']
        / summary['Survey_Responses'].sum()
        * 100
    ).round(2)

    # Prevent reporting zero when compensation is missing
    summary.loc[
        summary['Valid_Compensation_Responses'].eq(0),
        'Total_Compensation'
    ] = float('nan')

    # Rename summary columns
    summary = summary.rename(
        columns={
            'Survey_Responses':
                'Survey Responses',

            'Valid_Compensation_Responses':
                'Valid Compensation Responses',

            'Total_Compensation':
                'Total Compensation',

            'Average_Compensation':
                'Average Compensation',

            'Median_Compensation':
                'Median Compensation',

            'Minimum_Compensation':
                'Minimum Compensation',

            'Maximum_Compensation':
                'Maximum Compensation'
        }
    )

    # Reorder summary columns
    summary = summary[
        [
            group_by,
            'Survey Responses',
            'Percentage (%)',
            'Valid Compensation Responses',
            'Total Compensation',
            'Average Compensation',
            'Median Compensation',
            'Minimum Compensation',
            'Maximum Compensation'
        ]
    ]

    # Sort by average compensation
    summary = summary.sort_values(
        'Average Compensation',
        ascending=False
    )

    return summary.reset_index(drop=True)


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.header('Dashboard Filters')

st.sidebar.caption(
    'Select filters to update all dashboard tabs.'
)


# ============================================================
# YEAR RANGE FILTER
# ============================================================

min_year = int(df['Year'].min())
max_year = int(df['Year'].max())

if min_year == max_year:

    year_range = (
        min_year,
        max_year
    )

    st.sidebar.write(
        f'Year: {min_year}'
    )

else:

    year_range = st.sidebar.slider(
        'Year Data Collected',
        min_value=min_year,
        max_value=max_year,
        value=(
            min_year,
            max_year
        ),
        key='year_filter'
    )


# ============================================================
# CATEGORICAL FILTER COLUMNS
# ============================================================

filter_columns = [
    'Age',
    'Gender',
    'Race',
    'Country',
    'State',
    'Industry',
    'Functional area of job',
    'Job title',
    'Years of experience',
    'Years in field',
    'Highest level of education',
    'Remote or on-site?'
]


# Store user selections
selected_filters = {}


# ============================================================
# CREATE MULTISELECT FILTERS
# ============================================================

for col in filter_columns:

    # Restrict State filter options to United States
    if col == 'State':

        filter_data = df[
            df['Country']
            .astype(str)
            .str.strip()
            .str.lower()
            .eq('united states')
        ]

    else:

        filter_data = df

    # Convert values to strings before sorting
    options = sorted(
        filter_data[col]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    # Remove blank options
    options = [
        option for option in options
        if option != ''
    ]

    # Create sidebar multiselect
    selected_filters[col] = st.sidebar.multiselect(
        label=col,
        options=options,
        default=[],
        key=f'filter_{col}',
        placeholder='All'
    )


# ============================================================
# FILTER DATAFRAME
# ============================================================

# Create copy of original dataset
filtered_df = df.copy()


# ---------- Apply Year Range Filter ----------

filtered_df = filtered_df[
    filtered_df['Year'].between(
        year_range[0],
        year_range[1]
    )
]


# ---------- Apply Categorical Filters ----------

for col, selected_values in selected_filters.items():

    if selected_values:

        # Restrict selected State filters to United States
        if col == 'State':

            filtered_df = filtered_df[
                filtered_df['Country']
                .astype(str)
                .str.strip()
                .str.lower()
                .eq('united states')
            ]

        # Apply selected values
        filtered_df = filtered_df[
            filtered_df[col]
            .astype(str)
            .str.strip()
            .isin(selected_values)
        ]


# Reset index
filtered_df = filtered_df.reset_index(
    drop=True
)


# ============================================================
# MAIN DASHBOARD TITLE
# ============================================================

st.title('Salary Analysis Dashboard')

st.write(
    'Explore salary survey responses, compensation, '
    'demographics, geographic locations, experience, '
    'industries, and employment characteristics.'
)

st.caption(
    f'Displaying {len(filtered_df):,} '
    f'of {len(df):,} survey responses.'
)

# ============================================================
# CHART SETTINGS
# ============================================================

# Compensation column
compensation_column = 'Converted Total Compensation'

# Chart color palette
chart_palette = px.colors.qualitative.Set3

# Categories that require horizontal bar charts
horizontal_groups = [
    'Country',
    'Industry',
    'Functional area of job',
    'State'
]

# ============================================================
# KPI STRIP
# ============================================================

comp = filtered_df[compensation_column]

c1, c2, c3, c4, c5 = st.columns(5)


# ---------- KPI 1: Survey Responses ----------

c1.metric(
    'Survey Responses',
    f'{len(filtered_df):,}'
)


# ---------- KPI 2: Total Compensation ----------

c2.metric(
    'Total Compensation',
    f'${comp.sum():,.0f}'
    if comp.notna().any()
    else 'N/A'
)


# ---------- KPI 3: Average Compensation ----------

c3.metric(
    'Average Compensation',
    f'${comp.mean():,.0f}'
    if comp.notna().any()
    else 'N/A'
)


# ---------- KPI 4: Median Compensation ----------

c4.metric(
    'Median Compensation',
    f'${comp.median():,.0f}'
    if comp.notna().any()
    else 'N/A'
)


# ---------- KPI 5: Maximum Compensation ----------

c5.metric(
    'Maximum Compensation',
    f'${comp.max():,.0f}'
    if comp.notna().any()
    else 'N/A'
)

st.divider()


# ============================================================
# DEFINE DASHBOARD TABS
# ============================================================

chart_groups = {
    'Race': 'Race',

    'Age': 'Age',

    'Gender': 'Gender',

    'Years of Experience': 'Years of experience',

    'Country': 'Country',

    'Industry': 'Industry',

    'Functional Area of Job': 'Functional area of job',

    'U.S. States': 'State'
}


# Create eight separate dashboard tabs
tabs = st.tabs(
    list(chart_groups.keys())
)


# ============================================================
# GENERATE CHARTS FOR EACH DASHBOARD TAB
# ============================================================

for tab, (tab_name, group_by) in zip(
    tabs,
    chart_groups.items()
):

    with tab:

        # ---------- Tab Header ----------

        st.header(
            f'{tab_name} Analysis'
        )


        # ---------- Prepare Tab Dataset ----------

        chart_df = prepare_chart_data(
            filtered_df,
            group_by
        )


        # ---------- United States Information ----------

        if group_by == 'State':

            st.info(
                'This tab includes survey responses '
                'from the United States only.'
            )


        # ---------- Check for Empty Dataset ----------

        if chart_df.empty:

            st.warning(
                'No records match the selected filters.'
            )

            continue


        # ---------- Tab Response Count ----------

        st.caption(
            f'Survey Responses: {len(chart_df):,}'
        )


        # ====================================================
        # TAB KPI STRIP
        # ====================================================

        tab_comp = chart_df[compensation_column]

        k1, k2, k3 = st.columns(3)

        k1.metric(
            'Survey Responses',
            f'{len(chart_df):,}'
        )

        k2.metric(
            'Average Compensation',
            f'${tab_comp.mean():,.0f}'
            if tab_comp.notna().any()
            else 'N/A'
        )

        k3.metric(
            'Median Compensation',
            f'${tab_comp.median():,.0f}'
            if tab_comp.notna().any()
            else 'N/A'
        )

        st.divider()


        # ====================================================
        # SURVEY RESPONSE DISTRIBUTION
        # ====================================================

        st.subheader(
            f'Survey Response Distribution by {tab_name}'
        )

        col1, col2 = st.columns(2)


        # ---------- Count Bar Chart ----------

        with col1:

            st.plotly_chart(
                make_filtered_count_bar(
                    chart_df,
                    group_by
                ),
                width='stretch',
                key=f'{group_by}_count_bar'
            )


        # ---------- Count Pie Chart ----------

        with col2:

            st.plotly_chart(
                make_filtered_count_pie(
                    chart_df,
                    group_by
                ),
                width='stretch',
                key=f'{group_by}_count_pie'
            )

        st.divider()


        # ====================================================
        # AVERAGE TOTAL COMPENSATION
        # ====================================================

        st.subheader(
            f'Average Total Compensation by {tab_name}'
        )

        st.plotly_chart(
            make_filtered_compensation_bar(
                chart_df,
                group_by
            ),
            width='stretch',
            key=f'{group_by}_compensation_bar'
        )

        st.divider()


        # ====================================================
        # SUMMARY STATISTICS TABLE
        # ====================================================

        with st.expander(
            f'View {tab_name} Summary Statistics'
        ):

            # Generate summary statistics
            summary = make_summary_table(
                chart_df,
                group_by
            )

            # Display summary statistics
            st.dataframe(
                summary,
                width='stretch',
                hide_index=True,
                column_config={

                    'Survey Responses':
                        st.column_config.NumberColumn(
                            format='%d'
                        ),

                    'Percentage (%)':
                        st.column_config.NumberColumn(
                            format='%.2f%%'
                        ),

                    'Valid Compensation Responses':
                        st.column_config.NumberColumn(
                            format='%d'
                        ),

                    'Total Compensation':
                        st.column_config.NumberColumn(
                            format='dollar'
                        ),

                    'Average Compensation':
                        st.column_config.NumberColumn(
                            format='dollar'
                        ),

                    'Median Compensation':
                        st.column_config.NumberColumn(
                            format='dollar'
                        ),

                    'Minimum Compensation':
                        st.column_config.NumberColumn(
                            format='dollar'
                        ),

                    'Maximum Compensation':
                        st.column_config.NumberColumn(
                            format='dollar'
                        )
                }
            )


            # ---------- Download Summary Statistics ----------

            st.download_button(
                label=f'Download {tab_name} Summary (CSV)',
                data=summary.to_csv(
                    index=False
                ).encode('utf-8'),
                file_name=(
                    f'{group_by.replace(" ", "_")}'
                    '_Summary.csv'
                ),
                mime='text/csv',
                key=f'{group_by}_summary_download'
            )


# ============================================================
# RAW FILTERED DATA
# ============================================================

st.divider()

with st.expander('View Filtered Raw Data'):

    st.write(
        f'Total records: {len(filtered_df):,}'
    )

    st.dataframe(
        filtered_df,
        width='stretch',
        hide_index=True
    )


    # ---------- Download Filtered Dataset ----------

    st.download_button(
        label='Download Filtered Data (CSV)',
        data=filtered_df.to_csv(
            index=False
        ).encode('utf-8'),
        file_name='Filtered_Salary_Data.csv',
        mime='text/csv',
        key='download_filtered_data'
    )


# ============================================================
# DASHBOARD FOOTER
# ============================================================

st.divider()

st.caption(
    'Salary Analysis Dashboard | '
    'Interactive Survey and Compensation Analysis'
)


# ============================================================
# END OF APPLICATION
# ============================================================
