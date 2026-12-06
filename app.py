# ============================================================
# SALARY ANALYSIS DASHBOARD
# ============================================================
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from plotly.graph_objects import Figure

st.set_page_config(page_title='Salary Analysis Dashboard', page_icon='📊', layout='wide', initial_sidebar_state='expanded')

# ---------- Settings ----------
compensation_column = 'Converted Total Compensation'
chart_palette = px.colors.qualitative.Set3
horizontal_groups = {'Country', 'Industry', 'Functional area of job', 'State'}
filter_columns = ['Age', 'Gender', 'Race', 'Country', 'State', 'Industry', 'Functional area of job', 'Job title', 'Years of experience', 'Years in field', 'Highest level of education', 'Remote or on-site?']
chart_groups = {
    'Race': 'Race', 'Age': 'Age', 'Gender': 'Gender',
    'Years of Experience': 'Years of experience', 'Country': 'Country',
    'Industry': 'Industry', 'Functional Area of Job': 'Functional area of job',
    'U.S. States': 'State'
}

# ---------- Load and validate data ----------
@st.cache_data
def load_data() -> pd.DataFrame:
    file_path = Path(__file__).parent / 'Final_Salary_Dataset.xlsx'
    data = pd.read_excel(file_path, engine='openpyxl')
    data.columns = data.columns.str.strip()
    if 'Year' not in data.columns:
        data = data.rename(columns={'Year Data Collected': 'Year'})
    for col in ['Year', 'Annual salary', 'Additional monetary compensation', compensation_column]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce')
    # Standardize USA and common variants without changing other countries.
    if 'Country' in data.columns:
        country = data['Country'].astype('string').str.strip()
        aliases = ['usa', 'us', 'u.s.', 'u.s.a.', 'united states of america', 'united states']
        data['Country'] = country.mask(country.str.casefold().isin(aliases), 'United States')
    return data

try:
    df = load_data()
except Exception as error:
    st.error(f'Unable to load dataset: {error}')
    st.stop()

required_columns = ['Year', compensation_column] + filter_columns
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    st.error(f'Missing required columns: {missing_columns}')
    st.stop()
if df.empty or df['Year'].dropna().empty:
    st.error('The dataset is empty or contains no valid survey years.')
    st.stop()

# ---------- Chart preparation ----------
def prepare_chart_data(df: pd.DataFrame, group_by: str) -> pd.DataFrame:
    data = df.copy()
    if group_by == 'State':
        data = data[data['Country'].eq('United States')].copy()
    data = data.dropna(subset=[group_by]).copy()
    data[group_by] = data[group_by].astype(str).str.strip()
    return data[data[group_by].ne('')].copy()

# ---------- Shared bar chart builder ----------
def make_bar(agg: pd.DataFrame, group_by: str, value_col: str, title: str, value_label: str, currency: bool = False) -> Figure:
    agg = agg.sort_values(value_col, ascending=False)
    horizontal = group_by in horizontal_groups
    group_label = 'U.S. State' if group_by == 'State' else group_by
    order = agg[group_by].tolist()
    fig = px.bar(
        agg, x=value_col if horizontal else group_by,
        y=group_by if horizontal else value_col,
        color=group_by, orientation='h' if horizontal else 'v',
        text_auto='.3s' if currency else ',', title=title,
        labels={group_by: group_label, value_col: value_label},
        category_orders={group_by: order}, color_discrete_sequence=chart_palette
    )
    fig.update_layout(showlegend=False)
    if horizontal:
        fig.update_layout(height=max(500, len(agg) * 30 + 100),
            yaxis=dict(type='category', categoryorder='array', categoryarray=order, autorange='reversed', automargin=True),
            xaxis=dict(rangemode='tozero', tickformat=',', tickprefix='$' if currency else ''),
            margin=dict(l=20, r=85, t=60, b=40))
        fig.update_traces(textposition='outside', cliponaxis=False)
        category_axis, value_axis = 'y', 'x'
    else:
        fig.update_layout(height=500, xaxis=dict(type='category', tickangle=-45, categoryorder='array', categoryarray=order, automargin=True),
            yaxis=dict(tickprefix='$' if currency else '', rangemode='tozero'),
            margin=dict(l=20, r=20, t=60, b=100))
        category_axis, value_axis = 'x', 'y'
    number_format = ':,.2f' if currency else ':,d'
    prefix = '$' if currency else ''
    fig.update_traces(hovertemplate=f'%{{{category_axis}}}<br>{value_label}: {prefix}%{{{value_axis}{number_format}}}<extra></extra>')
    return fig

# ---------- Chart builder 1: Response counts ----------
def make_filtered_count_bar(df: pd.DataFrame, group_by: str) -> Figure:
    data = prepare_chart_data(df, group_by)
    if data.empty:
        return px.bar(title='No matching records')
    agg = data.groupby(group_by).size().reset_index(name='Count')
    label = 'U.S. State' if group_by == 'State' else group_by
    return make_bar(agg, group_by, 'Count', f'Number of Survey Responses by {label}', 'Number of Responses')

# ---------- Chart builder 2: Response percentages ----------
def make_filtered_count_pie(df: pd.DataFrame, group_by: str) -> Figure:
    data = prepare_chart_data(df, group_by)
    if data.empty:
        return px.pie(title='No matching records')
    agg = data.groupby(group_by).size().reset_index(name='Count').sort_values('Count', ascending=False)
    label = 'U.S. State' if group_by == 'State' else group_by
    fig = px.pie(agg, names=group_by, values='Count', color=group_by,
        title=f'Percentage of Survey Responses by {label}', color_discrete_sequence=chart_palette)
    fig.update_traces(textinfo='percent', marker=dict(line=dict(color='white', width=1)),
        hovertemplate='%{label}<br>Survey Responses: %{value:,}<br>Percentage: %{percent}<extra></extra>')
    fig.update_layout(height=500, legend_title_text=label, margin=dict(l=20, r=20, t=60, b=20))
    return fig

# ---------- Chart builder 3: Average compensation ----------
def make_filtered_compensation_bar(df: pd.DataFrame, group_by: str) -> Figure:
    data = prepare_chart_data(df, group_by).dropna(subset=[compensation_column])
    if data.empty:
        return px.bar(title='No matching compensation records')
    agg = data.groupby(group_by)[compensation_column].mean().reset_index()
    label = 'U.S. State' if group_by == 'State' else group_by
    return make_bar(agg, group_by, compensation_column, f'Average Total Compensation by {label}', 'Average Compensation ($)', currency=True)

# ---------- Summary statistics ----------
def make_summary_table(df: pd.DataFrame, group_by: str) -> pd.DataFrame:
    data = prepare_chart_data(df, group_by)
    summary = data.groupby(group_by)[compensation_column].agg(**{
        'Survey Responses': 'size', 'Valid Compensation Responses': 'count',
        'Total Compensation': 'sum', 'Average Compensation': 'mean',
        'Median Compensation': 'median', 'Minimum Compensation': 'min',
        'Maximum Compensation': 'max'}).reset_index()
    summary['Percentage (%)'] = (summary['Survey Responses'] / summary['Survey Responses'].sum() * 100).round(2)
    summary.loc[summary['Valid Compensation Responses'].eq(0), 'Total Compensation'] = float('nan')
    columns = [group_by, 'Survey Responses', 'Percentage (%)', 'Valid Compensation Responses', 'Total Compensation', 'Average Compensation', 'Median Compensation', 'Minimum Compensation', 'Maximum Compensation']
    return summary[columns].sort_values('Average Compensation', ascending=False).reset_index(drop=True)

# ---------- Sidebar filters ----------
st.sidebar.header('Dashboard Filters')
st.sidebar.caption('Select filters to update all dashboard tabs.')
min_year, max_year = int(df['Year'].min()), int(df['Year'].max())
if min_year == max_year:
    year_range = (min_year, max_year)
    st.sidebar.write(f'Year: {min_year}')
else:
    year_range = st.sidebar.slider('Year Data Collected', min_year, max_year, (min_year, max_year), key='year_filter')
selected_filters = {}
for col in filter_columns:
    filter_data = df[df['Country'].eq('United States')] if col == 'State' else df
    options = sorted(v for v in filter_data[col].dropna().astype(str).str.strip().unique() if v)
    selected_filters[col] = st.sidebar.multiselect(col, options=options, default=[], key=f'filter_{col}', placeholder='All')

# ---------- Filter dataset ----------
filtered_df = df[df['Year'].between(*year_range)].copy()
for col, selected_values in selected_filters.items():
    if selected_values:
        if col == 'State':
            filtered_df = filtered_df[filtered_df['Country'].eq('United States')]
        filtered_df = filtered_df[filtered_df[col].astype(str).str.strip().isin(selected_values)]
filtered_df = filtered_df.reset_index(drop=True)

# ---------- Main dashboard and KPIs ----------
st.title('Salary Analysis Dashboard')
st.write('Explore salary survey responses, compensation, demographics, geographic locations, experience, industries, and employment characteristics.')
st.caption(f'Displaying {len(filtered_df):,} of {len(df):,} survey responses.')

def money(value):
    return f'${value:,.0f}' if pd.notna(value) else 'N/A'

comp = filtered_df[compensation_column]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric('Survey Responses', f'{len(filtered_df):,}')
c2.metric('Total Compensation', money(comp.sum(min_count=1)))
c3.metric('Average Compensation', money(comp.mean()))
c4.metric('Median Compensation', money(comp.median()))
c5.metric('Maximum Compensation', money(comp.max()))
st.divider()

# ---------- Eight independent dashboard tabs ----------
tabs = st.tabs(list(chart_groups.keys()))
for tab, (tab_name, group_by) in zip(tabs, chart_groups.items()):
    with tab:
        st.header(f'{tab_name} Analysis')
        chart_df = prepare_chart_data(filtered_df, group_by)
        if group_by == 'State':
            st.info('This tab includes survey responses from the United States only.')
        if chart_df.empty:
            st.warning('No records match the selected filters.')
            continue
        tab_comp = chart_df[compensation_column]
        k1, k2, k3 = st.columns(3)
        k1.metric('Survey Responses', f'{len(chart_df):,}')
        k2.metric('Average Compensation', money(tab_comp.mean()))
        k3.metric('Median Compensation', money(tab_comp.median()))
        st.divider()
        st.subheader(f'Survey Response Distribution by {tab_name}')
        # Full-width horizontal charts; side-by-side charts otherwise.
        if group_by in horizontal_groups:
            st.plotly_chart(make_filtered_count_bar(chart_df, group_by), width='stretch', key=f'{group_by}_count_bar')
            st.plotly_chart(make_filtered_count_pie(chart_df, group_by), width='stretch', key=f'{group_by}_count_pie')
        else:
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(make_filtered_count_bar(chart_df, group_by), width='stretch', key=f'{group_by}_count_bar')
            with col2:
                st.plotly_chart(make_filtered_count_pie(chart_df, group_by), width='stretch', key=f'{group_by}_count_pie')
        st.divider()
        st.subheader(f'Average Total Compensation by {tab_name}')
        st.plotly_chart(make_filtered_compensation_bar(chart_df, group_by), width='stretch', key=f'{group_by}_compensation_bar')
        st.divider()
        with st.expander(f'View {tab_name} Summary Statistics'):
            summary = make_summary_table(chart_df, group_by)
            config = {col: st.column_config.NumberColumn(format='dollar') for col in ['Total Compensation', 'Average Compensation', 'Median Compensation', 'Minimum Compensation', 'Maximum Compensation']}
            config['Percentage (%)'] = st.column_config.NumberColumn(format='%.2f%%')
            st.dataframe(summary, width='stretch', hide_index=True, column_config=config)
            st.download_button(f'Download {tab_name} Summary (CSV)', data=summary.to_csv(index=False).encode('utf-8'), file_name=f'{group_by.replace(" ", "_")}_Summary.csv', mime='text/csv', key=f'{group_by}_summary_download')

# ---------- Raw filtered data ----------
st.divider()
with st.expander('View Filtered Raw Data'):
    st.write(f'Total records: {len(filtered_df):,}')
    st.dataframe(filtered_df, width='stretch', hide_index=True)
    st.download_button('Download Filtered Data (CSV)', data=filtered_df.to_csv(index=False).encode('utf-8'), file_name='Filtered_Salary_Data.csv', mime='text/csv', key='download_filtered_data')
st.divider()
st.caption('Salary Analysis Dashboard | Interactive Survey and Compensation Analysis')
