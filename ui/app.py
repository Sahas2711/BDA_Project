import json, os, csv, collections
import streamlit as st
import pandas as pd
import plotly.express as px

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'outputs')

st.set_page_config(page_title='MovieLens Dashboard', layout='wide')
st.title('MovieLens Big Data Analytics Dashboard')

# Load analytical answers
aa_path = os.path.join(OUT, 'analytical_answers.json')
if os.path.exists(aa_path):
    with open(aa_path) as f:
        aa = json.load(f)
    st.subheader('Top 10 Movies by Rating Count')
    st.dataframe(pd.DataFrame(aa.get('q1_top_10_movies_by_rating_count', []),
                             columns=['movieId','title','rating_count','avg_rating']))
else:
    st.warning('analytical_answers.json not found')

# Genre stats
gs_path = os.path.join(OUT, 'pig_genre_stats.csv')
if os.path.exists(gs_path):
    gdf = pd.read_csv(gs_path)
    st.subheader('Average Rating per Genre')
    fig = px.bar(gdf, x='genre', y='avg_rating', title='Genre Ratings')
    st.plotly_chart(fig, use_container_width=True)

# Hive decade trends
dt_path = os.path.join(OUT, 'hive_decade_trends.csv')
if os.path.exists(dt_path):
    ddf = pd.read_csv(dt_path)
    ddf = ddf[ddf['decade'].notna()]
    st.subheader('Decade Trends')
    fig = px.line(ddf, x='decade', y='avg_rating', title='Avg Rating by Decade')
    st.plotly_chart(fig, use_container_width=True)

# Recommendations
ri_path = os.path.join(OUT, 'recommendations_index.json')
if os.path.exists(ri_path):
    with open(ri_path) as f:
        ri = json.load(f)
    st.subheader('Top Recommendations')
    st.dataframe(pd.DataFrame(ri.get('recommendations', [])[:10]))

st.caption('MovieLens Latest Small - Big Data Pipeline')
PY