# ============================================================
# SALARY ANALYSIS DASHBOARD
# ============================================================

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


# ============================================================
# LOAD FINAL PROCESSED DATASET
# ============================================================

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
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col],
                errors='coerce'
            )

    return data


# Assign final dataset to df
df = load_data()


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
    st.error(f'Missing required columns: {missing_columns}')
    st.stop()

if df.empty:
    st.error('The dataset does not contain any records.')
    st.stop()

if df['Year'].dropna().empty:
    st.error('The Year column does not contain valid years.')
    st.stop()


# ============================================================
# CHART BUILDERS
# ============================================================

# ---------- Prepare Chart Data ----------

def prepare_chart_data(
    df: pd.DataFrame,
    group_by: str
) -> pd.DataFrame:

    data = df.copy()

    # Restrict State analysis to the United States
    if group_by == 'State':

        data = data[
            data['Country']
            .astype(str)
            .str.strip()
            .str.lower()
            .eq('united states')
        ]

    # Remove missing grouping values
    data = data.dropna(subset=[group_by])

    # Remove blank grouping values
    data = data[
        data[group_by].astype(str).str.strip().ne('')
    ]

    return data


# ---------- Bar Chart: Count of Survey Responses ----------

def make_filtered_count_bar(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    df = prepare_chart_data(df, group_by)

    if df.empty:
        return px.bar(title='No matching records')

    agg = (
        df.groupby(group_by)
        .size()
        .reset_index(name='Count')
    )

    agg = agg.sort_values(
        'Count',
        ascending=False
    )

    # Display appropriate grouping label
    group_label = (
        'U.S. State' if group_by == 'State' else group_by
    )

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
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_layout(
        showlegend=False,
        xaxis_type='category',
        xaxis_tickangle=-45
    )

    return fig


# ---------- Pie Chart: Count of Survey Responses ----------

def make_filtered_count_pie(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    df = prepare_chart_data(df, group_by)

    if df.empty:
        return px.pie(title='No matching records')

    agg = (
        df.groupby(group_by)
        .size()
        .reset_index(name='Count')
    )

    agg = agg.sort_values(
        'Count',
        ascending=False
    )

    group_label = (
        'U.S. State' if group_by == 'State' else group_by
    )

    fig = px.pie(
        agg,
        names=group_by,
        values='Count',
        color=group_by,
        title=f'Percentage of Survey Responses by {group_label}',
        color_discrete_sequence=px.colors.qualitative.Set3
    )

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
            'Responses: %{value:,}<br>'
            'Percentage: %{percent}'
            '<extra></extra>'
        )
    )

    return fig


# ---------- Bar Chart: Average Total Compensation ----------

def make_filtered_compensation_bar(
    df: pd.DataFrame,
    group_by: str
) -> Figure:

    df = prepare_chart_data(df, group_by)

    # Remove missing compensation values
    df = df.dropna(
        subset=['Converted Total Compensation']
    )

    if df.empty:
        return px.bar(title='No matching compensation records')

    agg = (
        df.groupby(group_by)['Converted Total Compensation']
        .mean()
        .reset_index()
    )

    agg = agg.sort_values(
        'Converted Total Compensation',
        ascending=False
    )

    group_label = (
        'U.S. State' if group_by == 'State' else group_by
    )

    fig = px.bar(
        agg,
        x=group_by,
        y='Converted Total Compensation',
        color=group_by,
        text_auto='.3s',
        title=f'Average Total Compensation by {group_label}',
        labels={
            'Converted Total Compensation':
                'Average Compensation ($)',
            group_by: group_label
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_layout(
        showlegend=False,
        yaxis_tickprefix='$',
        xaxis_type='category',
        xaxis_tickangle=-45
    )

    fig.update_traces(
        hovertemplate=(
            '%{x}<br>'
            'Average Compensation: $%{y:,.2f}'
            '<extra></extra>'
        )
    )

    return fig


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.header('Dashboard Filters')


# ---------- Year Range ----------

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
        value=(min_year, max_year),
        key='year_filter'
    )


# ---------- Categorical Filter Columns ----------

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


# ---------- Store User Selections ----------

selected_filters = {}


# ---------- Create Multiselect Filters ----------

for col in filter_columns:

    # Restrict State options to United States only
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
        .unique()
        .tolist()
    )

    selected_filters[col] = st.sidebar.multiselect(
        label=col,
        options=options,
        default=[],
        key=f'filter_{col}',
        placeholder='All'
    )


# ============================================================
# CHART GROUPING SELECTOR
# ============================================================

st.sidebar.divider()

st.sidebar.header('Chart Settings')

group_options = ['Year'] + filter_columns

group_by = st.sidebar.selectbox(
    'Group Charts By',
    options=group_options,
    index=group_options.index('Race'),
    key='chart_grouping'
)

# Display appropriate grouping label
group_label = (
    'U.S. State' if group_by == 'State' else group_by
)

if group_by == 'State':

    st.sidebar.info(
        'State charts include United States records only.'
    )


# ============================================================
# FILTER DATAFRAME
# ============================================================

# Create a copy of the original DataFrame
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

        filtered_df = filtered_df[
            filtered_df[col]
            .astype(str)
            .isin(selected_values)
        ]


# Restrict entire dashboard to United States when
# grouping charts by State
if group_by == 'State':

    filtered_df = filtered_df[
        filtered_df['Country']
        .astype(str)
        .str.strip()
        .str.lower()
        .eq('united states')
    ]


# Reset index
filtered_df = filtered_df.reset_index(drop=True)


# ============================================================
# MAIN DASHBOARD
# ============================================================

st.title('Salary Analysis Dashboard')

st.write(
    'Explore survey responses, compensation, demographics, '
    'geographic locations, education, experience, and '
    'employment characteristics.'
)

st.caption(
    f'Displaying {len(filtered_df):,} '
    f'of {len(df):,} survey responses.'
)

if group_by == 'State':

    st.info(
        'Geographic analysis is restricted to the United States.'
    )


# ============================================================
# KPI STRIP
# ============================================================

comp = filtered_df['Converted Total Compensation']

c1, c2, c3, c4, c5 = st.columns(5)


# ---------- Survey Responses ----------

c1.metric(
    'Survey Responses',
    f'{len(filtered_df):,}'
)


# ---------- Total Compensation ----------

c2.metric(
    'Total Compensation',
    f'${comp.sum():,.0f}'
    if comp.notna().any() else 'N/A'
)


# ---------- Average Compensation ----------

c3.metric(
    'Average Compensation',
    f'${comp.mean():,.0f}'
    if comp.notna().any() else 'N/A'
)


# ---------- Median Compensation ----------

c4.metric(
    'Median Compensation',
    f'${comp.median():,.0f}'
    if comp.notna().any() else 'N/A'
)


# ---------- Maximum Compensation ----------

c5.metric(
    'Maximum Compensation',
    f'${comp.max():,.0f}'
    if comp.notna().any() else 'N/A'
)

st.divider()


# ============================================================
# TABS FOR DIFFERENT VIEWS
# ============================================================

tab1, tab2 = st.tabs([
    'Survey Response Distribution',
    'Average Compensation Distribution'
])


# ============================================================
# TAB 1: SURVEY RESPONSE DISTRIBUTION
# ============================================================

with tab1:

    st.subheader(
        f'Survey Responses by {group_label}'
    )

    if filtered_df.empty:

        st.warning(
            'No records match the selected filters.'
        )

    else:

        col1, col2 = st.columns(2)

        # ---------- Count Bar Chart ----------

        with col1:

            st.plotly_chart(
                make_filtered_count_bar(
                    filtered_df,
                    group_by
                ),
                width='stretch',
                key='count_bar'
            )

        # ---------- Count Pie Chart ----------

        with col2:

            st.plotly_chart(
                make_filtered_count_pie(
                    filtered_df,
                    group_by
                ),
                width='stretch',
                key='count_pie'
            )


        # ---------- Survey Response Summary Table ----------

        st.subheader(
            f'Survey Response Summary by {group_label}'
        )

        summary_data = prepare_chart_data(
            filtered_df,
            group_by
        )

        count_summary = (
            summary_data.groupby(group_by)
            .size()
            .reset_index(name='Survey Responses')
        )

        count_summary['Percentage (%)'] = (
            count_summary['Survey Responses']
            / count_summary['Survey Responses'].sum()
            * 100
        ).round(2)

        count_summary = count_summary.sort_values(
            'Survey Responses',
            ascending=False
        )

        st.dataframe(
            count_summary,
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
                    )
            }
        )


# ============================================================
# TAB 2: AVERAGE COMPENSATION DISTRIBUTION
# ============================================================

with tab2:

    st.subheader(
        f'Average Total Compensation by {group_label}'
    )

    if filtered_df.empty:

        st.warning(
            'No records match the selected filters.'
        )

    else:

        # ---------- Average Compensation Bar Chart ----------

        st.plotly_chart(
            make_filtered_compensation_bar(
                filtered_df,
                group_by
            ),
            width='stretch',
            key='compensation_bar'
        )


        # ---------- Compensation Summary Table ----------

        st.subheader(
            f'Compensation Summary by {group_label}'
        )

        summary_data = prepare_chart_data(
            filtered_df,
            group_by
        )

        compensation_summary = (
            summary_data.groupby(group_by)
            ['Converted Total Compensation']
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

        compensation_summary = compensation_summary.rename(
            columns={
                'Survey_Responses': 'Survey Responses',
                'Valid_Compensation_Responses':
                    'Valid Compensation Responses',
                'Total_Compensation': 'Total Compensation',
                'Average_Compensation': 'Average Compensation',
                'Median_Compensation': 'Median Compensation',
                'Minimum_Compensation': 'Minimum Compensation',
                'Maximum_Compensation': 'Maximum Compensation'
            }
        )

        # Do not report zero compensation when all values
        # in a group are missing
        compensation_summary.loc[
            compensation_summary[
                'Valid Compensation Responses'
            ].eq(0),
            'Total Compensation'
        ] = float('nan')

        compensation_summary = (
            compensation_summary.sort_values(
                'Average Compensation',
                ascending=False
            )
        )

        st.dataframe(
            compensation_summary,
            width='stretch',
            hide_index=True,
            column_config={
                'Survey Responses':
                    st.column_config.NumberColumn(
                        format='%d'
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


# ============================================================
# RAW DATA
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


    # ---------- Download Filtered Records ----------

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
# END OF DASHBOARD
# ============================================================
