import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI_DIR = os.path.dirname(os.path.abspath(__file__))
if UI_DIR not in sys.path:
    sys.path.insert(0, UI_DIR)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

import styles
import components as C
import charts

OUT = os.path.join(ROOT, 'outputs')
CHARTS_DIR = os.path.join(ROOT, 'charts')
EXEC_LOGS = os.path.join(OUT, 'execution_logs')

st.set_page_config(page_title='MovieLens Big Data Analytics', layout='wide',
                   page_icon='🎬', initial_sidebar_state='expanded')
styles.inject()

NAV = {
    'OVERVIEW': ['🏠 Dashboard Overview', '🏗️ System Architecture'],
    'DATA ENGINEERING': ['🔄 Data Processing', '📦 HDFS & MapReduce', '🐷 Apache Pig', '🐝 Apache Hive'],
    'ANALYTICS': ['📊 Analytical Insights', '🤝 Recommendations', '📈 Visualization Gallery'],
    'PROJECT EVIDENCE': ['📁 Output Explorer', '✅ Execution Modes'],
}

if 'page' not in st.session_state:
    st.session_state.page = '🏠 Dashboard Overview'

# ---------- helpers ----------
@st.cache_data(show_spinner=False)
def load_json(name):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return None

@st.cache_data(show_spinner=False)
def load_csv(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        return None
    try:
        if name in ('mr_movie_stats.csv', 'streaming_movie_stats.csv'):
            return pd.read_csv(p, header=None,
                               names=['movieId', 'title', 'genres', 'count', 'sum', 'avg'])
        if name in ('mr_movie_pairs.csv', 'streaming_movie_pairs.csv'):
            return pd.read_csv(p, header=None, names=['movieA', 'movieB', 'count'])
        return pd.read_csv(p)
    except Exception:
        return None

def show_img(name, caption=None):
    p = os.path.join(CHARTS_DIR, name)
    if os.path.exists(p):
        st.image(p, caption=caption, width="stretch")
    else:
        C.empty_state('Missing chart', f'{name} was not found in charts/.')

def style(fig, title=None, height=420):
    return charts.style_fig(fig, title=title, height=height)

# ---------- sidebar ----------
with st.sidebar:
    st.markdown(
        '<div style="padding:0.4rem 0 0.8rem;">'
        '<div style="font-size:1.15rem;font-weight:800;color:#e5e7eb;">🎬 MovieLens BDA</div>'
        '<div style="color:#9ca3af;font-size:0.8rem;margin-top:0.15rem;">Big Data Analytics Pipeline</div>'
        '</div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="background:#1a2233;border:1px solid #2a3347;border-radius:8px;'
        'padding:0.7rem 0.8rem;margin-bottom:0.9rem;font-size:0.8rem;color:#9ca3af;">'
        '<div style="color:#e5e7eb;font-weight:600;margin-bottom:0.25rem;">Dataset</div>'
        'MovieLens Latest Small<br/>100,836 ratings · 610 users · 9,742 movies<br/>9,742 titles · 3,683 tags'
        '</div>', unsafe_allow_html=True)

    for group, pages in NAV.items():
        st.markdown(f'<div class="nav-group" style="color:#6b7280;font-size:0.7rem;font-weight:700;'
                    f'letter-spacing:1px;margin:0.9rem 0 0.3rem;">{group}</div>',
                    unsafe_allow_html=True)
        for p in pages:
            if st.session_state.page == p:
                st.markdown(f'<div class="nav-active">{p}</div>', unsafe_allow_html=True)
            else:
                if st.button(p, key=f'nav_{p}', width="stretch"):
                    st.session_state.page = p
                    st.rerun()

    st.markdown('<div style="height:0.6rem;"></div>', unsafe_allow_html=True)
    st.markdown('---')
    st.markdown('<a href="https://github.com/Sahas2711/BDA_Project" target="_blank" '
                'style="color:#9ca3af;font-size:0.85rem;text-decoration:none;">↗ GitHub Repository</a>',
                unsafe_allow_html=True)
    st.markdown('<div style="color:#6b7280;font-size:0.72rem;margin-top:0.6rem;">Streamlit Cloud deployment</div>',
                unsafe_allow_html=True)

page = st.session_state.page

# ---------- global header ----------
titles = {
    '🏠 Dashboard Overview': ('Dashboard Overview', 'Project scale, purpose and capabilities'),
    '🏗️ System Architecture': ('System Architecture', 'Layered view of the MovieLens big-data pipeline'),
    '🔄 Data Processing': ('Data Processing', 'End-to-end pipeline from raw CSVs to dashboard outputs'),
    '📦 HDFS & MapReduce': ('HDFS & MapReduce', 'Block experiment and movie statistics'),
    '🐷 Apache Pig': ('Apache Pig', 'Top movies and genre statistics'),
    '🐝 Apache Hive': ('Apache Hive', 'Real run in local mode under JDK 8'),
    '📊 Analytical Insights': ('Analytical Insights', 'Five exam questions answered from actual data'),
    '🤝 Recommendations': ('Recommendations', 'Top 50 movie pairs with Jaccard and lift'),
    '📈 Visualization Gallery': ('Visualization Gallery', 'Publication-ready charts at 300 DPI'),
    '📁 Output Explorer': ('Output Explorer', 'All generated files and execution evidence'),
    '✅ Execution Modes': ('Execution Modes', 'Transparent classification of every component'),
}
t, sub = titles.get(page, (page, ''))
C.page_header(t, sub, breadcrumb='MovieLens Big Data Analytics')

# ============================================================
# Dashboard Overview
# ============================================================
if page == '🏠 Dashboard Overview':
    C.hero('MovieLens Big Data Analytics',
           'A streaming service wants popular movies and "people who liked this also liked" lists. '
           'This project implements the full big-data pipeline on the MovieLens Latest Small dataset '
           'using Hadoop, MapReduce, Pig, Hive and an interactive Streamlit dashboard.',
           chips=['Hadoop 3.4.2', 'MapReduce', 'Hadoop Streaming', 'Apache Pig 0.17.0',
                  'Apache Hive 3.1.3', 'Plotly', 'Streamlit'])

    C.kpi_row([
        ('Total Ratings', '100,836', '⭐'),
        ('Total Users', '610', '👥'),
        ('Total Movies', '9,742', '🎬'),
        ('Total Tags', '3,683', '🏷️'),
    ])

    C.section('Project Capabilities', 'What this pipeline delivers')
    C.capability_grid([
        ('🗄️', 'Distributed Storage', 'HDFS single-node, block-size experiment'),
        ('⚙️', 'MapReduce Processing', 'Java on YARN, 1 vs 3 mappers'),
        ('🐍', 'Hadoop Streaming', 'Python mapper and reducer'),
        ('🐷', 'Apache Pig', 'Top movies and genre statistics'),
        ('🐝', 'Apache Hive', 'Partitioning, decades, window functions'),
        ('📈', 'Analytical Processing', 'Five exam questions answered'),
        ('🤝', 'Recommendation Engine', 'Jaccard and lift on 50 pairs'),
        ('📊', 'Interactive Visualization', 'Plotly charts and Streamlit UI'),
    ])

    aa = load_json('analytical_answers.json')
    if aa and 'q5_dataset_summary' in aa:
        C.section('Dataset Summary', 'From analytical_answers.json')
        ds = aa['q5_dataset_summary']
        C.kpi_row([
            ('Ratings', f"{ds.get('num_ratings', 0):,}", '⭐'),
            ('Users', f"{ds.get('num_users', 0):,}", '👥'),
            ('Movies', f"{ds.get('num_movies', 0):,}", '🎬'),
            ('Movies Rated', f"{ds.get('num_movies_rated', 0):,}", '🎞️'),
        ])
        rr = ds.get('rating_range', [])
        if rr:
            C.card('Rating Range', f"{rr[0]} – {rr[1]} stars")

    ps = load_json('pipeline_summary.json')
    if ps:
        C.section('Pipeline Summary', 'From pipeline_summary.json')
        tabs = st.tabs(['Dataset', 'HDFS', 'MapReduce', 'Hive', 'Pig', 'Analytics'])
        with tabs[0]:
            st.json(ps.get('dataset', {}))
        with tabs[1]:
            st.json(ps.get('hdfs', {}))
        with tabs[2]:
            st.json(ps.get('mapreduce', {}))
        with tabs[3]:
            st.json(ps.get('hive', {}))
        with tabs[4]:
            st.json(ps.get('pig', {}))
        with tabs[5]:
            st.json(ps.get('analytics', {}))

# ============================================================
# System Architecture
# ============================================================
elif page == '🏗️ System Architecture':
    C.section('Layered Architecture', 'Top-to-bottom data flow')
    layers = [
        ('1. Data Source', 'Hadoop 3.4.2 HDFS', 'MovieLens Latest Small CSVs (ratings, movies, tags, links). Stored locally, never committed.'),
        ('2. Distributed Storage', 'Hadoop 3.4.2 HDFS', 'Single-node (NameNode + DataNode), replication 1. Block-size experiment: 128 MB vs 1 MB.'),
        ('3. Processing Layer', 'Java MapReduce · Streaming · Pig · Hive',
         'Java MapReduce on YARN; Hadoop Streaming (Python); Apache Pig 0.17.0; Apache Hive 3.1.3 (local mode).'),
        ('4. Analytics Layer', 'Python 3.14 + pandas + numpy', 'Exam answers, Jaccard and lift recommendations.'),
        ('5. Visualization Layer', 'matplotlib 300 DPI + Streamlit + Plotly', 'Charts and interactive dashboard.'),
        ('6. Output Layer', 'CSV · JSON · logs · PNGs', 'Tables, indices, progress log, execution logs, chart images.'),
    ]
    for i, (name, tech, desc) in enumerate(layers):
        C.layer_block(name, tech, desc)
        if i < len(layers) - 1:
            st.markdown('<div class="layer-arrow">↓</div>', unsafe_allow_html=True)

    C.section('Architecture Diagram (supplementary)', 'Generated by charts/make_architecture.py')
    show_img('architecture.png', caption='System architecture')

# ============================================================
# Data Processing
# ============================================================
elif page == '🔄 Data Processing':
    C.section('Pipeline Phases', 'Ten phases from raw data to dashboard')
    phases = [
        ('Environment and Dataset Audit', 'Verified OS, WSL, RAM, disk. Validated all 5 CSVs: headers, row counts, types, rating range, referential integrity.', 'Audit'),
        ('Repository Initialization', 'Git repo, .gitignore, README, and directory tree created.', 'Git'),
        ('HDFS', 'Started 5 daemons (NameNode, DataNode, RM, NM, JobHistory) via daemon mode. Uploaded dataset to /user/p4/raw/. Block-size experiment: ratings.csv at 128 MB (1 block) and 1 MB (3 blocks).', 'Hadoop HDFS'),
        ('Java MapReduce', 'MovieStats: average rating plus count per movie, joined with movies metadata. MoviePairs: two-stage co-occurrence (rating >= 4, per-user pairs, aggregate). Mapper comparison: 1 map at 128 MB (51.7 s) vs 3 maps at 1 MB (93.2 s).', 'MapReduce'),
        ('Python Streaming', 'Hadoop Streaming with Python mapper and reducer for movie stats. Real distributed run.', 'Streaming'),
        ('Apache Pig', 'top20_and_genres.pig: join ratings and movies, top 20 with at least 500 ratings, average per genre. SplitToBag UDF built. Outputs validated against a reference implementation.', 'Pig'),
        ('Apache Hive', 'Staging tables, partition by rating year (from_unixtime), decade trends, top movie per decade (window functions). Runs under JDK 8, local mode, HADOOP_HEAPSIZE 2048.', 'Hive'),
        ('Analytics', 'analytical_answers.py: 5 exam questions. recommendations.py: top 50 pairs with Jaccard and lift.', 'Python'),
        ('Charts', 'make_charts.py: 4 PNGs at 300 DPI.', 'matplotlib'),
        ('Dashboard', 'This Streamlit app: interactive charts, tables, architecture, evidence.', 'Streamlit'),
    ]
    for i, (title, desc, tech) in enumerate(phases, 1):
        C.phase_block(i, f'Phase {i} — {title}', desc, tech)

    C.section('Data Flow', 'Input to output mapping')
    flow = pd.DataFrame([
        ['ratings.csv', 'HDFS /user/p4/raw', 'Java MapReduce + Streaming', 'mr_movie_stats.csv'],
        ['ratings.csv (>= 4)', 'HDFS', 'MoviePairs (2-stage)', 'mr_movie_pairs.csv'],
        ['ratings + movies', 'Apache Pig', 'top20 + genre stats', 'pig_*.csv'],
        ['ratings + movies', 'Apache Hive (local)', 'partitions + decades', 'hive_*.csv'],
        ['pairs + movies', 'Python analytics', 'Jaccard + lift', 'recommendations_index.json'],
    ], columns=['Input', 'Engine', 'Operation', 'Output'])
    st.dataframe(flow, width="stretch", hide_index=True)

# ============================================================
# HDFS & MapReduce
# ============================================================
elif page == '📦 HDFS & MapReduce':
    C.section('Block Size vs Mapper Count', 'Real run, same 2,483,723-byte ratings.csv')
    bmc = load_json('block_mapper_comparison.json')
    if bmc:
        df = pd.DataFrame([
            {'block_size': bmc['default_block']['block_size'],
             'hdfs_blocks': bmc['default_block']['hdfs_blocks'],
             'launched_maps': bmc['default_block']['launched_maps'],
             'elapsed_ms': bmc['default_block']['elapsed_ms']},
            {'block_size': bmc['small_block']['block_size'],
             'hdfs_blocks': bmc['small_block']['hdfs_blocks'],
             'launched_maps': bmc['small_block']['launched_maps'],
             'elapsed_ms': bmc['small_block']['elapsed_ms']},
        ])
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            C.kpi_card('Default Block', bmc['default_block']['block_size'], '📦')
        with c2:
            C.kpi_card('Default Maps', bmc['default_block']['launched_maps'], '⚙️')
        with c3:
            C.kpi_card('Small Block', bmc['small_block']['block_size'], '📦')
        with c4:
            C.kpi_card('Small Maps', bmc['small_block']['launched_maps'], '⚙️')
        st.dataframe(df, width="stretch", hide_index=True,
                     column_config={'elapsed_ms': st.column_config.NumberColumn('Elapsed (ms)', format='%d')})

        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(df, x='block_size', y='launched_maps', color='block_size',
                         title='Launched Mappers by Block Size', text='launched_maps',
                         color_discrete_sequence=charts.PALETTE)
            fig.update_traces(textposition='outside')
            st.plotly_chart(style(fig, height=360), width="stretch")
        with c2:
            fig = px.bar(df, x='block_size', y='elapsed_ms', color='block_size',
                         title='Elapsed Time (ms) by Block Size',
                         color_discrete_sequence=charts.PALETTE)
            fig.update_traces(texttemplate='%{y:,.0f}', textposition='outside')
            st.plotly_chart(style(fig, height=360), width="stretch")
    else:
        C.empty_state('Missing data', 'block_mapper_comparison.json not found.')

    C.section('MovieStats Output', 'Top 15 by rating count (MapReduce)')
    mdf = load_csv('mr_movie_stats.csv')
    if mdf is not None:
        top15 = mdf.sort_values('count', ascending=False).head(15)
        st.dataframe(top15, width="stretch", hide_index=True,
                     column_config={
                         'movieId': st.column_config.NumberColumn('Movie ID'),
                         'title': st.column_config.TextColumn('Title', width='large'),
                         'genres': st.column_config.TextColumn('Genres', width='medium'),
                         'count': st.column_config.NumberColumn('Ratings', format='%d'),
                         'sum': st.column_config.NumberColumn('Sum', format='%.2f'),
                         'avg': st.column_config.NumberColumn('Avg Rating', format='%.4f'),
                     })
        top10 = mdf.sort_values('count', ascending=False).head(10)
        fig = px.bar(top10, x='title', y='count', color='avg',
                     title='Top 10 Movies by Rating Count (MapReduce)',
                     color_continuous_scale='Blues',
                     hover_data=['genres', 'avg'])
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(style(fig, height=420), width="stretch")
    else:
        C.empty_state('Missing data', 'mr_movie_stats.csv not found.')

# ============================================================
# Apache Pig
# ============================================================
elif page == '🐷 Apache Pig':
    C.section('Top 20 Movies (supplementary)', 'Pig output, supplementary ranking')
    pdf = load_csv('pig_top20_supplementary.csv')
    if pdf is not None:
        st.dataframe(pdf, width="stretch", hide_index=True)
        fig = px.bar(pdf.head(10), x='title', y='rating_count', color='avg_rating',
                     title='Top 10 by Rating Count (Pig)', color_continuous_scale='Oranges',
                     hover_data=['avg_rating'])
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(style(fig, height=400), width="stretch")
    else:
        C.empty_state('Missing data', 'pig_top20_supplementary.csv not found.')

    C.section('Genre Statistics', 'Average rating per genre')
    gdf = load_csv('pig_genre_stats.csv')
    if gdf is not None:
        st.dataframe(gdf, width="stretch", hide_index=True)
        fig = px.bar(gdf, x='genre', y='avg_rating', color='rating_count',
                     title='Average Rating per Genre (Pig)', color_continuous_scale='Greens',
                     hover_data=['rating_count', 'movie_count'] if 'movie_count' in gdf.columns else None)
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(style(fig, height=420), width="stretch")
    else:
        C.empty_state('Missing data', 'pig_genre_stats.csv not found.')

    C.section('Official Threshold (>= 500 ratings)', 'Pig top 20 with minimum 500 ratings')
    p500 = load_csv('pig_top20_500.csv')
    if p500 is not None and len(p500) > 0:
        st.dataframe(p500, width="stretch", hide_index=True)
    else:
        C.empty_state('Empty result',
                      'No movie reaches the 500-rating threshold in this subset. '
                      'This is the official Pig result and is shown as-is (not replaced with supplementary data).')

# ============================================================
# Apache Hive
# ============================================================
elif page == '🐝 Apache Hive':
    C.section('Rating-Year Partition Summary', 'Partitioned by rating year')
    hp = load_csv('hive_partition_summary.csv')
    if hp is not None:
        st.dataframe(hp, width="stretch", hide_index=True)
        if 'rating_year' in hp.columns and 'avg_rating' in hp.columns:
            fig = px.line(hp, x='rating_year', y='avg_rating', markers=True,
                          title='Average Rating by Rating Year (Hive)',
                          color_discrete_sequence=charts.PALETTE,
                          hover_data=hp.columns.tolist())
            st.plotly_chart(style(fig, height=380), width="stretch")
    else:
        C.empty_state('Missing data', 'hive_partition_summary.csv not found.')

    C.section('Top Movie per Decade', 'Window function result')
    htd = load_csv('hive_top_movie_per_decade.csv')
    if htd is not None:
        st.dataframe(htd, width="stretch", hide_index=True)
    else:
        C.empty_state('Missing data', 'hive_top_movie_per_decade.csv not found.')

    C.section('Decade Trends', 'Number of ratings and average rating')
    hdt = load_csv('hive_decade_trends.csv')
    if hdt is not None:
        if 'decade' in hdt.columns:
            hdt = hdt[hdt['decade'].notna()]
            hdt = hdt[hdt['decade'].astype(str).str.upper() != 'NULL']
        st.dataframe(hdt, width="stretch", hide_index=True)
        if 'decade' in hdt.columns and 'avg_rating' in hdt.columns and 'num_ratings' in hdt.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=hdt['decade'], y=hdt['num_ratings'], name='Number of ratings',
                                 marker_color=charts.PALETTE[0],
                                 hovertemplate='Decade: %{x}<br>Ratings: %{y:,}<extra></extra>'))
            fig.add_trace(go.Scatter(x=hdt['decade'], y=hdt['avg_rating'], name='Average rating',
                                     yaxis='y2', mode='lines+markers',
                                     marker=dict(color=charts.PALETTE[1], size=8),
                                     line=dict(color=charts.PALETTE[1], width=2),
                                     hovertemplate='Decade: %{x}<br>Avg rating: %{y:.4f}<extra></extra>'))
            fig.update_layout(title='Decade Trends (Hive)',
                              yaxis=dict(title='Number of ratings'),
                              yaxis2=dict(title='Average rating', overlaying='y', side='right'))
            st.plotly_chart(style(fig, height=420), width="stretch")
    else:
        C.empty_state('Missing data', 'hive_decade_trends.csv not found.')

# ============================================================
# Analytical Insights
# ============================================================
elif page == '📊 Analytical Insights':
    aa = load_json('analytical_answers.json')
    if not aa:
        C.empty_state('Missing data', 'analytical_answers.json not found.')
    else:
        C.section('Q1: Top 10 Movies by Rating Count', 'Existing exam question')
        q1 = aa.get('q1_top_10_movies_by_rating_count', [])
        if q1:
            df = pd.DataFrame(q1, columns=['movieId', 'title', 'rating_count', 'avg_rating'])
            st.dataframe(df, width="stretch", hide_index=True,
                         column_config={
                             'movieId': st.column_config.NumberColumn('Movie ID'),
                             'title': st.column_config.TextColumn('Title', width='large'),
                             'rating_count': st.column_config.NumberColumn('Ratings', format='%d'),
                             'avg_rating': st.column_config.NumberColumn('Avg Rating', format='%.4f'),
                         })
            fig = px.bar(df, x='title', y='rating_count', color='avg_rating',
                         title='Top 10 by Rating Count', color_continuous_scale='Blues',
                         hover_data=['movieId', 'avg_rating'])
            fig.update_xaxes(tickangle=35)
            st.plotly_chart(style(fig, height=400), width="stretch")

        C.section('Q2: Top 10 by Average Rating (min 50 ratings)', 'Existing exam question')
        q2 = aa.get('q2_top_10_movies_by_avg_rating_min50', [])
        if q2:
            df = pd.DataFrame(q2, columns=['movieId', 'title', 'rating_count', 'avg_rating'])
            st.dataframe(df, width="stretch", hide_index=True,
                         column_config={
                             'movieId': st.column_config.NumberColumn('Movie ID'),
                             'title': st.column_config.TextColumn('Title', width='large'),
                             'rating_count': st.column_config.NumberColumn('Ratings', format='%d'),
                             'avg_rating': st.column_config.NumberColumn('Avg Rating', format='%.4f'),
                         })

        C.section('Q3: Genre Statistics', 'Existing exam question')
        q3 = aa.get('q3_genre_stats', [])
        if q3:
            df = pd.DataFrame(q3)
            st.dataframe(df, width="stretch", hide_index=True)
            fig = px.bar(df, x='genre', y='avg_rating', color='rating_count',
                         title='Average Rating per Genre', color_continuous_scale='Oranges',
                         hover_data=['movie_count', 'rating_count'])
            fig.update_xaxes(tickangle=35)
            st.plotly_chart(style(fig, height=440), width="stretch")

        C.section('Q4: Ratings by Year', 'Existing exam question')
        q4 = aa.get('q4_ratings_by_year', [])
        if q4:
            df = pd.DataFrame(q4)
            st.dataframe(df, width="stretch", hide_index=True)
            fig = px.line(df, x='year', y='num_ratings', markers=True,
                          title='Ratings per Year', color_discrete_sequence=charts.PALETTE,
                          hover_data=['avg_rating'])
            st.plotly_chart(style(fig, height=380), width="stretch")

        C.section('Q5: Dataset Summary', 'Existing exam question')
        ds = aa.get('q5_dataset_summary', {})
        if ds:
            C.kpi_row([
                ('Ratings', f"{ds.get('num_ratings', 0):,}", '⭐'),
                ('Users', f"{ds.get('num_users', 0):,}", '👥'),
                ('Movies', f"{ds.get('num_movies', 0):,}", '🎬'),
                ('Movies Rated', f"{ds.get('num_movies_rated', 0):,}", '🎞️'),
            ])
            rr = ds.get('rating_range', [])
            if rr:
                C.card('Rating Range', f"{rr[0]} – {rr[1]} stars")
            with st.expander('Raw JSON (reference)'):
                st.json(ds)

        if 'q6_top_cooccurrence_pairs' in aa:
            C.section('Q6: Top Co-occurrence Pairs', 'Existing exam question')
            st.dataframe(pd.DataFrame(aa['q6_top_cooccurrence_pairs']), width="stretch", hide_index=True)

# ============================================================
# Recommendations
# ============================================================
elif page == '🤝 Recommendations':
    ri = load_json('recommendations_index.json')
    if not ri:
        C.empty_state('Missing data', 'recommendations_index.json not found.')
    else:
        C.kpi_row([
            ('Users (liked set)', f"{ri.get('num_users', 0):,}", '👥'),
            ('Recommendations', f"{len(ri.get('recommendations', []))}", '🤝'),
        ])
        recs = ri.get('recommendations', [])
        df = pd.DataFrame(recs)
        if not df.empty:
            C.section('Recommendation Table', 'Top 50 movie pairs')
            st.dataframe(df, width="stretch", hide_index=True,
                         column_config={
                             'movieA': st.column_config.NumberColumn('ID A'),
                             'titleA': st.column_config.TextColumn('Movie A', width='large'),
                             'movieB': st.column_config.NumberColumn('ID B'),
                             'titleB': st.column_config.TextColumn('Movie B', width='large'),
                             'co_count': st.column_config.NumberColumn('Co-count', format='%d'),
                             'countA': st.column_config.NumberColumn('Count A', format='%d'),
                             'countB': st.column_config.NumberColumn('Count B', format='%d'),
                             'jaccard': st.column_config.NumberColumn('Jaccard', format='%.6f'),
                             'lift': st.column_config.NumberColumn('Lift', format='%.6f'),
                             'confidence': st.column_config.NumberColumn('Confidence', format='%.6f'),
                         })
            if 'jaccard' in df.columns:
                fig = px.scatter(df, x='jaccard', y='lift', size='co_count',
                                 hover_data=['titleA', 'titleB', 'co_count', 'countA', 'countB'],
                                 title='Jaccard vs Lift (top 50 pairs)',
                                 color_discrete_sequence=charts.PALETTE)
                st.plotly_chart(style(fig, height=440), width="stretch")
            C.section('Top 10 by Co-count', 'Highest co-occurrence pairs')
            st.dataframe(df.head(10), width="stretch", hide_index=True)

# ============================================================
# Visualization Gallery
# ============================================================
elif page == '📈 Visualization Gallery':
    C.section('Generated Charts', 'Publication-ready PNGs at 300 DPI')
    chart_files = [
        ('top10_movies.png', 'Top 10 Movies by Rating Count', 'MapReduce movie statistics'),
        ('genre_ratings.png', 'Average Rating per Genre', 'Genre-level analytics'),
        ('ratings_by_year.png', 'Ratings per Year', 'Time-series of ratings'),
        ('decade_trends.png', 'Decade Trends', 'Ratings and average rating by decade'),
        ('architecture.png', 'System Architecture', 'Layered pipeline architecture'),
    ]
    for name, title, desc in chart_files:
        C.card(title, desc)
        show_img(name, caption=title)

# ============================================================
# Output Explorer
# ============================================================
elif page == '📁 Output Explorer':
    C.section('Output Files', 'All generated artifacts')
    files = sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []
    st.dataframe(pd.DataFrame({'file': files}), width="stretch", hide_index=True)

    csv_files = [f for f in files if f.endswith('.csv')]
    if csv_files:
        C.section('Download CSV Outputs', 'Original files, unchanged')
        cols = st.columns(3)
        for i, name in enumerate(csv_files):
            with cols[i % 3]:
                p = os.path.join(OUT, name)
                with open(p, 'rb') as f:
                    st.download_button(f'⬇ {name}', f, file_name=name, mime='text/csv', key=f'dl_{name}')

    C.section('Execution Logs', 'Select a log to view')
    if os.path.isdir(EXEC_LOGS):
        logs = sorted(os.listdir(EXEC_LOGS))
        st.dataframe(pd.DataFrame({'log': logs}), width="stretch", hide_index=True)
        selected = st.selectbox('View log', ['(none)'] + logs)
        if selected != '(none)':
            p = os.path.join(EXEC_LOGS, selected)
            try:
                with open(p) as f:
                    st.code(f.read()[:8000])
            except Exception as e:
                st.error(str(e))
    else:
        C.empty_state('No logs', 'Execution logs directory not found.')

    C.section('Environment Audit', 'Excerpt from environment_audit.md')
    ea = os.path.join(OUT, 'environment_audit.md')
    if os.path.exists(ea):
        with open(ea) as f:
            st.markdown(f.read()[:3000])
    else:
        C.empty_state('Missing file', 'environment_audit.md not found.')

# ============================================================
# Execution Modes
# ============================================================
elif page == '✅ Execution Modes':
    C.section('Execution Mode Disclosure', 'No simulated result is presented as distributed')
    modes = pd.DataFrame([
        ['HDFS daemons', 'Real', '5 daemons up via daemon mode'],
        ['Hadoop MapReduce (Java)', 'Real', 'YARN, 1 vs 3 mappers'],
        ['Hadoop Streaming (Python)', 'Real', 'distributed run'],
        ['Apache Pig', 'Reference-validated', 'Outputs validated against reference implementation'],
        ['Apache Hive', 'Real', 'local mode, JDK 8'],
        ['Analytics (Python)', 'Local reference', 'pandas and numpy'],
        ['Charts', 'Local', 'matplotlib 300 DPI'],
        ['Dashboard', 'Local', 'Streamlit and Plotly'],
    ], columns=['Component', 'Mode', 'Notes'])
    st.dataframe(modes, width="stretch", hide_index=True,
                 column_config={
                     'Component': st.column_config.TextColumn('Component', width='medium'),
                     'Mode': st.column_config.TextColumn('Mode', width='small'),
                     'Notes': st.column_config.TextColumn('Notes', width='large'),
                 })
    # color-coded badges
    st.markdown('**Status legend:** ' +
                C.status_badge('Real') + ' ' +
                C.status_badge('Reference-validated') + ' ' +
                C.status_badge('Local reference'), unsafe_allow_html=True)

    prog = os.path.join(OUT, 'progress.md')
    if os.path.exists(prog):
        with st.expander('Full progress.md'):
            with open(prog) as f:
                st.markdown(f.read())
    else:
        C.empty_state('Missing file', 'progress.md not found.')

st.markdown('<div style="text-align:center;color:#6b7280;font-size:0.75rem;margin-top:2rem;">'
            'MovieLens Latest Small — Big Data Pipeline</div>', unsafe_allow_html=True)
