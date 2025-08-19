# src/viz_utils.py
import plotly.express as px
import pandas as pd

def top_countries_bar(df, top_n=15):
    # Exclude 'Unknown' countries
    counts = df[df['birth_country'] != "Unknown"]['birth_country'].value_counts().nlargest(top_n)
    fig = px.bar(
        x=counts.values,
        y=counts.index,
        orientation='h',
        labels={'x': 'Number of Laureates', 'y': 'Country'},
        title=f'Top {top_n} Countries by Nobel Prize Laureates',
        text=counts.values
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(yaxis={'categoryorder': 'total ascending'}, margin=dict(l=150), height=600)
    return fig

def category_pie(df):
    counts = df['category'].value_counts()
    fig = px.pie(
        names=counts.index,
        values=counts.values,
        title='Nobel Prize Share by Category',
        hole=0.0
    )
    return fig

def prizes_per_year_line(df, year_range=None):
    s = df.groupby('year').size().sort_index()
    if year_range:
        s = s.loc[(s.index >= year_range[0]) & (s.index <= year_range[1])]
    fig = px.line(x=s.index, y=s.values, labels={'x': 'Year', 'y': 'Number of Laureates'}, title='Nobel Prizes Awarded per Year')
    fig.update_traces(mode='lines+markers')
    return fig

def category_trends(df, categories=None, year_range=None):
    table = df.groupby(['year', 'category']).size().unstack(fill_value=0).sort_index()
    if categories:
        table = table[categories]
    if year_range:
        table = table.loc[(table.index >= year_range[0]) & (table.index <= year_range[1])]
    fig = px.line(table, x=table.index, y=table.columns, labels={'value': 'Number of Laureates', 'x': 'Year'}, title='Category Trends Over Years')
    fig.update_layout(legend_title_text='Category')
    return fig

def gender_by_category_bar(df):
    table = df.groupby(['category', 'sex']).size().unstack(fill_value=0)
    table = table.sort_values(by=table.columns.tolist(), ascending=False)
    long = table.reset_index().melt(id_vars='category', var_name='gender', value_name='count')
    fig = px.bar(long, x='category', y='count', color='gender', barmode='stack', title='Gender Distribution by Category')
    fig.update_layout(xaxis_tickangle=-45)
    return fig