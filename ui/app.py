import json, os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'outputs')
CHARTS = os.path.join(ROOT, 'charts')
EXEC_LOGS = os.path.join(OUT, 'execution_logs')

st.set_page_config(page_title='MovieLens Big Data Dashboard', layout='wide',
                   page_icon='🎬', initial_sidebar_state='expanded')

# ---------- custom styling ----------
st.markdown("""
<style>
  .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
  h1 { color: #1f3864; letter-spacing: -0.5px; }
  h2 { color: #1f3864; border-bottom: 2px solid #ddebf7; padding-bottom: 0.3rem; }
  h3 { color: #2e5496; }
  .card {
    background: #f7f9fc; border: 1px solid #ddebf7; border-radius: 12px;
    padding: 1rem 1.2rem; margin-bottom: 0.8rem;
  }
  .kpi { font-size: 2rem; font-weight: 700; color: #1f3864; }
  .kpi-label { font-size: 0.85rem; color: #555; text-transform: uppercase; letter-spacing: 0.5px; }
  .stMetric { background: #f7f9fc; border-radius: 10px; padding: 0.6rem; }
  .sidebar .sidebar-content { background: #f7f9fc; }
  footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

PALETTE = ['#4C78A8', '#F58518', '#54A24B', '#E45756', '#72B7B2', '#B279A2']

# ---------- helpers ----------
def load_json(name):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return None

def load_csv(name, columns=None):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        return None
    try:
        if columns is not None:
            return pd.read_csv(p, header=None, names=columns)
        if name in ('mr_movie_stats.csv', 'streaming_movie_stats.csv'):
            return pd.read_csv(p, header=None,
                               names=['movieId', 'title', 'genres', 'count', 'sum', 'avg'])
        if name in ('mr_movie_pairs.csv', 'streaming_movie_pairs.csv'):
            return pd.read_csv(p, header=None, names=['movieA', 'movieB', 'count'])
        return pd.read_csv(p)
    except Exception:
        return None

def show_img(name, caption=None):
    p = os.path.join(CHARTS, name)
    if os.path.exists(p):
        st.image(p, caption=caption, use_container_width=True)
    else:
        st.warning(f'Missing chart: {name}')

def section(title, subtitle=None):
    st.header(title)
    if subtitle:
        st.caption(subtitle)

def kpi_row(items):
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)

# ---------- sidebar ----------
with st.sidebar:
    st.markdown('## 🎬 MovieLens BDA')
    st.caption('Big Data Analytics Pipeline')
    page = st.radio('Navigate', [
        '🏠  Overview',
        '🏗️  Architecture',
        '🔄  Data Processing',
        '📦  HDFS & MapReduce',
        '🐷  Apache Pig',
        '🐝  Apache Hive',
        '📊  Analytics',
        '🤝  Recommendations',
        '📈  Charts',
        '📁  Outputs',
        '✅  Execution Modes',
    ], label_visibility='collapsed')
    st.markdown('---')
    st.markdown('**Dataset**')
    st.markdown('MovieLens Latest Small')
    st.markdown('100,836 ratings · 610 users · 9,742 movies')
    st.markdown('---')
    st.markdown('[GitHub Repo](https://github.com/Sahas2711/BDA_Project)')

# ---------- title ----------
st.title('MovieLens Big Data Analytics Dashboard')
st.caption('HDFS · MapReduce · Hadoop Streaming · Apache Pig · Apache Hive · Analytics · Streamlit')

# ============================================================
# Overview
# ============================================================
if page == '🏠  Overview':
    section('Project Overview',
            'A streaming service wants popular movies and "people who liked this also liked" lists.')
    st.markdown(
        'This project implements the full big-data pipeline on the **MovieLens Latest Small** dataset '
        'using Hadoop, MapReduce, Pig, Hive, and an interactive Streamlit dashboard.'
    )

    kpi_row([('Ratings', '100,836'), ('Users', '610'), ('Movies', '9,742'), ('Tags', '3,683')])

    st.markdown('### What this dashboard covers')
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            '- How the data was processed, step by step\n'
            '- How Hadoop and Hive were used\n'
            '- System architecture\n'
            '- HDFS block experiment and MapReduce results'
        )
    with c2:
        st.markdown(
            '- Apache Pig and Hive outputs\n'
            '- Analytical answers to exam questions\n'
            '- Recommendations with Jaccard and lift\n'
            '- All output files and evidence logs'
        )

    aa = load_json('analytical_answers.json')
    if aa and 'q5_dataset_summary' in aa:
        with st.container(border=True):
            st.subheader('Dataset Summary')
            st.json(aa['q5_dataset_summary'])

    ps = load_json('pipeline_summary.json')
    if ps:
        with st.container(border=True):
            st.subheader('Pipeline Summary')
            st.json(ps)

# ============================================================
# Architecture
# ============================================================
elif page == '🏗️  Architecture':
    section('System Architecture', 'Layered view of the MovieLens big-data pipeline.')
    show_img('architecture.png', caption='System architecture')

    st.markdown('### Layers')
    layers = [
        ('1. Data Source', 'MovieLens Latest Small CSVs (ratings, movies, tags, links). Stored locally, never committed.'),
        ('2. Storage', 'Hadoop 3.4.2 HDFS single-node (NameNode + DataNode), replication 1. Block-size experiment: 128 MB vs 1 MB.'),
        ('3. Processing', 'Java MapReduce on YARN; Hadoop Streaming (Python); Apache Pig 0.17.0; Apache Hive 3.1.3 (local mode).'),
        ('4. Analytics', 'Python 3.14 with pandas and numpy: exam answers, Jaccard and lift recommendations.'),
        ('5. Visualization', 'matplotlib 300 DPI charts plus Streamlit and Plotly interactive dashboard.'),
        ('6. Outputs', 'CSV tables, JSON indices, progress log, execution logs, chart PNGs.'),
    ]
    for title, desc in layers:
        with st.container(border=True):
            st.markdown(f'**{title}**')
            st.write(desc)

# ============================================================
# Data Processing
# ============================================================
elif page == '🔄  Data Processing':
    section('How the Data Was Processed', 'End-to-end pipeline from raw CSVs to dashboard outputs.')
    steps = [
        ('Phase 1 — Environment and Dataset Audit',
         'Verified OS, WSL, RAM, disk. Validated all 5 CSVs: headers, row counts, types, rating range, referential integrity.'),
        ('Phase 2 — Repository Init', 'Git repo, .gitignore, README, and directory tree created.'),
        ('Phase 3 — HDFS',
         'Started 5 daemons (NameNode, DataNode, RM, NM, JobHistory) via daemon mode. Uploaded dataset to /user/p4/raw/. '
         'Block-size experiment: ratings.csv at 128 MB (1 block) and 1 MB (3 blocks).'),
        ('Phase 4 — Java MapReduce',
         'MovieStats: average rating plus count per movie, joined with movies metadata. '
         'MoviePairs: two-stage co-occurrence (rating >= 4, per-user pairs, aggregate). '
         'Mapper comparison: 1 map at 128 MB (51.7 s) vs 3 maps at 1 MB (93.2 s).'),
        ('Phase 5 — Python Streaming',
         'Hadoop Streaming with Python mapper and reducer for movie stats. Real distributed run.'),
        ('Phase 6 — Apache Pig',
         'top20_and_genres.pig: join ratings and movies, top 20 with at least 500 ratings, average per genre. '
         'SplitToBag UDF built. Outputs validated against a reference implementation.'),
        ('Phase 7 — Apache Hive',
         'Staging tables, partition by rating year (from_unixtime), decade trends, top movie per decade (window functions). '
         'Runs under JDK 8, local mode, HADOOP_HEAPSIZE 2048.'),
        ('Phase 8 — Analytics',
         'analytical_answers.py: 5 exam questions. recommendations.py: top 50 pairs with Jaccard and lift.'),
        ('Phase 9 — Charts', 'make_charts.py: 4 PNGs at 300 DPI.'),
        ('Phase 10 — Dashboard', 'This Streamlit app: interactive charts, tables, architecture, evidence.'),
    ]
    for i, (title, desc) in enumerate(steps, 1):
        with st.expander(f'{i}. {title}', expanded=(i <= 2)):
            st.write(desc)

    st.markdown('### Data Flow')
    flow = pd.DataFrame([
        ['ratings.csv', 'HDFS /user/p4/raw', 'Java MapReduce + Streaming', 'mr_movie_stats.csv'],
        ['ratings.csv (>= 4)', 'HDFS', 'MoviePairs (2-stage)', 'mr_movie_pairs.csv'],
        ['ratings + movies', 'Apache Pig', 'top20 + genre stats', 'pig_*.csv'],
        ['ratings + movies', 'Apache Hive (local)', 'partitions + decades', 'hive_*.csv'],
        ['pairs + movies', 'Python analytics', 'Jaccard + lift', 'recommendations_index.json'],
    ], columns=['Input', 'Engine', 'Operation', 'Output'])
    st.dataframe(flow, use_container_width=True)

# ============================================================
# HDFS & MapReduce
# ============================================================
elif page == '📦  HDFS & MapReduce':
    section('HDFS and MapReduce', 'Block experiment and movie statistics.')

    st.markdown('### Block Size vs Mapper Count (real run)')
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
        st.dataframe(df, use_container_width=True)
        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(df, x='block_size', y='launched_maps', color='block_size',
                         title='Launched Mappers by Block Size', text='launched_maps',
                         color_discrete_sequence=PALETTE)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.bar(df, x='block_size', y='elapsed_ms', color='block_size',
                         title='Elapsed Time (ms) by Block Size',
                         color_discrete_sequence=PALETTE)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('block_mapper_comparison.json not found')

    st.markdown('### MovieStats Output (top 15 by rating count)')
    mdf = load_csv('mr_movie_stats.csv')
    if mdf is not None:
        st.dataframe(mdf.sort_values('count', ascending=False).head(15), use_container_width=True)
        top = mdf.sort_values('count', ascending=False).head(10)
        fig = px.bar(top, x='title', y='count', color='avg',
                     title='Top 10 Movies by Rating Count (MapReduce)',
                     color_continuous_scale='Blues')
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('mr_movie_stats.csv not found')

# ============================================================
# Pig
# ============================================================
elif page == '🐷  Apache Pig':
    section('Apache Pig', 'Top movies and genre statistics.')

    st.markdown('### Top 20 Movies (supplementary)')
    pdf = load_csv('pig_top20_supplementary.csv')
    if pdf is not None:
        st.dataframe(pdf, use_container_width=True)
        fig = px.bar(pdf.head(10), x='title', y='rating_count', color='avg_rating',
                     title='Top 10 by Rating Count (Pig)', color_continuous_scale='Oranges')
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('pig_top20_supplementary.csv not found')

    st.markdown('### Genre Stats')
    gdf = load_csv('pig_genre_stats.csv')
    if gdf is not None:
        st.dataframe(gdf, use_container_width=True)
        fig = px.bar(gdf, x='genre', y='avg_rating', color='rating_count',
                     title='Average Rating per Genre (Pig)', color_continuous_scale='Greens')
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('pig_genre_stats.csv not found')

    st.markdown('### Official threshold (>= 500 ratings)')
    p500 = load_csv('pig_top20_500.csv')
    if p500 is not None:
        st.dataframe(p500, use_container_width=True)
        st.caption('No movie reaches the 500-rating threshold in this subset; result is an empty set.')

# ============================================================
# Hive
# ============================================================
elif page == '🐝  Apache Hive':
    section('Apache Hive', 'Real run in local mode under JDK 8.')

    st.markdown('### Partition Summary (by rating year)')
    hp = load_csv('hive_partition_summary.csv')
    if hp is not None:
        st.dataframe(hp, use_container_width=True)
        if 'rating_year' in hp.columns:
            fig = px.line(hp, x='rating_year', y='avg_rating', markers=True,
                          title='Average Rating by Rating Year (Hive)',
                          color_discrete_sequence=PALETTE)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('hive_partition_summary.csv not found')

    st.markdown('### Top Movie per Decade (window function)')
    htd = load_csv('hive_top_movie_per_decade.csv')
    if htd is not None:
        st.dataframe(htd, use_container_width=True)

    st.markdown('### Decade Trends')
    hdt = load_csv('hive_decade_trends.csv')
    if hdt is not None:
        if 'decade' in hdt.columns:
            hdt = hdt[hdt['decade'].notna()]
            hdt = hdt[hdt['decade'].astype(str).str.upper() != 'NULL']
        st.dataframe(hdt, use_container_width=True)
        if 'decade' in hdt.columns and 'avg_rating' in hdt.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=hdt['decade'], y=hdt['num_ratings'], name='num_ratings',
                                 marker_color=PALETTE[0]))
            fig.add_trace(go.Scatter(x=hdt['decade'], y=hdt['avg_rating'], name='avg_rating',
                                     yaxis='y2', mode='lines+markers', marker_color=PALETTE[1]))
            fig.update_layout(title='Decade Trends (Hive)',
                              yaxis=dict(title='Number of ratings'),
                              yaxis2=dict(title='Average rating', overlaying='y', side='right'))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('hive_decade_trends.csv not found')

# ============================================================
# Analytics
# ============================================================
elif page == '📊  Analytics':
    section('Analytical Answers', 'Five exam questions answered from actual data.')
    aa = load_json('analytical_answers.json')
    if not aa:
        st.warning('analytical_answers.json not found')
    else:
        st.markdown('### Q1: Top 10 Movies by Rating Count')
        q1 = aa.get('q1_top_10_movies_by_rating_count', [])
        if q1:
            df = pd.DataFrame(q1, columns=['movieId', 'title', 'rating_count', 'avg_rating'])
            st.dataframe(df, use_container_width=True)
            fig = px.bar(df, x='title', y='rating_count', color='avg_rating',
                         title='Top 10 by Rating Count', color_continuous_scale='Blues')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown('### Q2: Top 10 by Average Rating (min 50 ratings)')
        q2 = aa.get('q2_top_10_movies_by_avg_rating_min50', [])
        if q2:
            df = pd.DataFrame(q2, columns=['movieId', 'title', 'rating_count', 'avg_rating'])
            st.dataframe(df, use_container_width=True)

        st.markdown('### Q3: Genre Stats')
        q3 = aa.get('q3_genre_stats', [])
        if q3:
            df = pd.DataFrame(q3)
            st.dataframe(df, use_container_width=True)
            fig = px.bar(df, x='genre', y='avg_rating', color='rating_count',
                         title='Average Rating per Genre', color_continuous_scale='Oranges')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown('### Q4: Ratings by Year')
        q4 = aa.get('q4_ratings_by_year', [])
        if q4:
            df = pd.DataFrame(q4)
            st.dataframe(df, use_container_width=True)
            fig = px.line(df, x='year', y='num_ratings', markers=True,
                          title='Ratings per Year', color_discrete_sequence=PALETTE)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown('### Q5: Dataset Summary')
        st.json(aa.get('q5_dataset_summary', {}))

        if 'q6_top_cooccurrence_pairs' in aa:
            st.markdown('### Q6: Top Co-occurrence Pairs')
            st.dataframe(pd.DataFrame(aa['q6_top_cooccurrence_pairs']), use_container_width=True)

# ============================================================
# Recommendations
# ============================================================
elif page == '🤝  Recommendations':
    section('Recommendations Index', 'Top 50 movie pairs with Jaccard and lift.')
    ri = load_json('recommendations_index.json')
    if not ri:
        st.warning('recommendations_index.json not found')
    else:
        kpi_row([('Users (liked set)', ri.get('num_users', 0)),
                 ('Recommendations', len(ri.get('recommendations', [])))])
        recs = ri.get('recommendations', [])
        df = pd.DataFrame(recs)
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            if 'jaccard' in df.columns:
                fig = px.scatter(df, x='jaccard', y='lift', size='co_count',
                                 hover_data=['titleA', 'titleB'],
                                 title='Jaccard vs Lift (top 50 pairs)',
                                 color_discrete_sequence=PALETTE)
                st.plotly_chart(fig, use_container_width=True)
            st.markdown('### Top 10 by Co-count')
            st.dataframe(df.head(10), use_container_width=True)

# ============================================================
# Charts
# ============================================================
elif page == '📈  Charts':
    section('Generated Charts', 'Publication-ready PNGs at 300 DPI.')
    chart_files = [
        ('top10_movies.png', 'Top 10 Movies by Rating Count'),
        ('genre_ratings.png', 'Average Rating per Genre'),
        ('ratings_by_year.png', 'Ratings per Year'),
        ('decade_trends.png', 'Decade Trends'),
        ('architecture.png', 'System Architecture'),
    ]
    for name, cap in chart_files:
        show_img(name, caption=cap)

# ============================================================
# Outputs
# ============================================================
elif page == '📁  Outputs':
    section('Outputs and Evidence', 'All generated files and execution logs.')
    st.markdown('### Output files')
    files = sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []
    st.dataframe(pd.DataFrame({'file': files}), use_container_width=True)

    for name in files:
        if name.endswith('.csv'):
            p = os.path.join(OUT, name)
            with open(p, 'rb') as f:
                st.download_button(f'Download {name}', f, file_name=name, mime='text/csv', key=name)

    st.markdown('### Execution logs')
    if os.path.isdir(EXEC_LOGS):
        logs = sorted(os.listdir(EXEC_LOGS))
        st.dataframe(pd.DataFrame({'log': logs}), use_container_width=True)
        selected = st.selectbox('View log', ['(none)'] + logs)
        if selected != '(none)':
            p = os.path.join(EXEC_LOGS, selected)
            try:
                with open(p) as f:
                    st.code(f.read()[:8000])
            except Exception as e:
                st.error(str(e))
    else:
        st.info('No execution logs directory found.')

    st.markdown('### Environment audit (excerpt)')
    ea = os.path.join(OUT, 'environment_audit.md')
    if os.path.exists(ea):
        with open(ea) as f:
            st.markdown(f.read()[:3000])

# ============================================================
# Execution Modes
# ============================================================
elif page == '✅  Execution Modes':
    section('Execution Mode Disclosure', 'No simulated result is presented as distributed.')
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
    st.dataframe(modes, use_container_width=True)

    prog = os.path.join(OUT, 'progress.md')
    if os.path.exists(prog):
        with st.expander('Full progress.md'):
            with open(prog) as f:
                st.markdown(f.read())

st.caption('MovieLens Latest Small — Big Data Pipeline')