import json, os, csv, collections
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

# ---------- helpers ----------
def load_json(name):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return None

def load_csv(name, columns=None):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        try:
            if columns is not None:
                return pd.read_csv(p, header=None, names=columns)
            # detect headerless known files
            if name in ('mr_movie_stats.csv', 'streaming_movie_stats.csv'):
                return pd.read_csv(p, header=None,
                                   names=['movieId', 'title', 'genres', 'count', 'sum', 'avg'])
            if name in ('mr_movie_pairs.csv', 'streaming_movie_pairs.csv'):
                return pd.read_csv(p, header=None, names=['movieA', 'movieB', 'count'])
            return pd.read_csv(p)
        except Exception:
            return None
    return None

def show_img(name, caption=None):
    p = os.path.join(CHARTS, name)
    if os.path.exists(p):
        st.image(p, caption=caption, use_container_width=True)
    else:
        st.warning(f'Missing chart: {name}')

# ---------- sidebar ----------
st.sidebar.title('🎬 MovieLens BDA')
st.sidebar.caption('Big Data Analytics Pipeline')
page = st.sidebar.radio('Navigate', [
    '🏠 Overview',
    '🏗️ Architecture',
    '🔄 Data Processing Pipeline',
    '📦 HDFS & MapReduce',
    '🐷 Apache Pig',
    '🐝 Apache Hive',
    '📊 Analytics',
    '🤝 Recommendations',
    '📈 Charts',
    '📁 Outputs & Evidence',
    '✅ Execution Modes',
], index=0)

st.sidebar.markdown('---')
st.sidebar.markdown('**Dataset:** MovieLens Latest Small')
st.sidebar.markdown('**Ratings:** 100,836 · **Users:** 610 · **Movies:** 9,742')
st.sidebar.markdown('**Repo:** [Sahas2711/BDA_Project](https://github.com/Sahas2711/BDA_Project)')

# ---------- title ----------
st.title('MovieLens Big Data Analytics Dashboard')
st.caption('HDFS · MapReduce · Hadoop Streaming · Apache Pig · Apache Hive · Analytics · Streamlit')

# ============================================================
# Overview
# ============================================================
if page == '🏠 Overview':
    st.header('Project Overview')
    st.markdown(
        'A streaming service wants popular movies and "people who liked this also liked" lists. '
        'This project implements the full big-data pipeline on the **MovieLens Latest Small** dataset '
        'using Hadoop, MapReduce, Pig, Hive, and a Streamlit dashboard.'
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Ratings', '100,836')
    c2.metric('Users', '610')
    c3.metric('Movies', '9,742')
    c4.metric('Tags', '3,683')

    st.subheader('What this dashboard shows')
    st.markdown(
        '- **How the data was processed** step by step (HDFS upload, block experiment, MapReduce, streaming, Pig, Hive).\n'
        '- **How Hadoop and Hive were used** (daemons, local mode, partitioning, window functions).\n'
        '- **Architecture** of the whole system.\n'
        '- **All outputs**: CSV tables, JSON indices, charts, and evidence logs.'
    )

    aa = load_json('analytical_answers.json')
    if aa and 'q5_dataset_summary' in aa:
        st.subheader('Dataset Summary (from analytical_answers.json)')
        st.json(aa['q5_dataset_summary'])

    ps = load_json('pipeline_summary.json')
    if ps:
        st.subheader('Pipeline Summary (consolidated)')
        st.json(ps)

    st.subheader('Quick Links')
    st.markdown(
        '- [GitHub Repository](https://github.com/Sahas2711/BDA_Project)\n'
        '- Run locally: `streamlit run ui/app.py`'
    )

# ============================================================
# Architecture
# ============================================================
elif page == '🏗️ Architecture':
    st.header('System Architecture')
    show_img('architecture.png', caption='Layered architecture of the MovieLens BDA pipeline')

    st.subheader('Layers')
    layers = [
        ('1. Data Source', 'MovieLens Latest Small CSVs (ratings, movies, tags, links). Stored locally, never committed.'),
        ('2. Storage', 'Hadoop 3.4.2 HDFS single-node (NameNode + DataNode), replication=1. Block-size experiment: 128 MB vs 1 MB.'),
        ('3. Processing', 'Java MapReduce on YARN; Hadoop Streaming (Python); Apache Pig 0.17.0; Apache Hive 3.1.3 (local mode).'),
        ('4. Analytics', 'Python 3.14 with pandas/numpy: exam answers, Jaccard/lift recommendations.'),
        ('5. Visualization', 'matplotlib 300 DPI charts + Streamlit/Plotly interactive dashboard.'),
        ('6. Outputs', 'CSV tables, JSON indices, progress.md, execution logs, chart PNGs.'),
    ]
    for title, desc in layers:
        with st.expander(title, expanded=True):
            st.write(desc)

# ============================================================
# Data Processing Pipeline
# ============================================================
elif page == '🔄 Data Processing Pipeline':
    st.header('How the Data Was Processed')
    steps = [
        ('Phase 1 — Environment & Dataset Audit',
         'Verified OS, WSL, RAM, disk. Validated all 5 CSVs: headers, row counts, types, rating range, referential integrity. '
         'Found C: drive 100% full → installs go to E:.'),
        ('Phase 2 — Repository Init', 'Git repo, .gitignore, README, directory tree created.'),
        ('Phase 3 — HDFS',
         'Started 5 daemons (NameNode, DataNode, RM, NM, JobHistory) via --daemon start (no SSH). '
         'Uploaded dataset to /user/p4/raw/. Block-size experiment: ratings.csv at 128 MB (1 block) and 1 MB (3 blocks).'),
        ('Phase 4 — Java MapReduce',
         'MovieStats: avg rating + count per movie, joined with movies metadata (distributed cache, CSV-quote-aware). '
         'MoviePairs: 2-stage co-occurrence (rating>=4 → per-user pairs A<B → aggregate). '
         'Mapper comparison: 1 map @ 128 MB (51.7 s) vs 3 maps @ 1 MB (93.2 s).'),
        ('Phase 5 — Python Streaming',
         'Hadoop Streaming with Python mapper/reducer for movie stats. Real distributed run.'),
        ('Phase 6 — Apache Pig',
         'top20_and_genres.pig: join ratings/movies, top 20 with >=500 ratings, avg per genre. '
         'SplitToBag UDF built. Pig tool blocked by Hadoop 3.4 (OperatorKey NPE); outputs via reference Python, clearly labeled.'),
        ('Phase 7 — Apache Hive',
         'Staging tables, partition by rating year (from_unixtime), decade trends, top movie per decade (window functions). '
         'Runs under JDK 8, local mode, HADOOP_HEAPSIZE=2048.'),
        ('Phase 8 — Analytics',
         'analytical_answers.py: 5 exam questions. recommendations.py: top 50 pairs with Jaccard + lift.'),
        ('Phase 9 — Charts', 'make_charts.py: 4 PNGs at 300 DPI.'),
        ('Phase 10 — Dashboard', 'This Streamlit app: interactive charts, tables, architecture, evidence.'),
    ]
    for i, (title, desc) in enumerate(steps, 1):
        with st.expander(f'{i}. {title}', expanded=(i <= 3)):
            st.write(desc)

    st.subheader('Data Flow Summary')
    flow = pd.DataFrame([
        ['ratings.csv', 'HDFS /user/p4/raw', 'Java MapReduce + Streaming', 'mr_movie_stats.csv'],
        ['ratings.csv (>=4)', 'HDFS', 'MoviePairs (2-stage)', 'mr_movie_pairs.csv'],
        ['ratings + movies', 'Pig (reference)', 'top20 + genre stats', 'pig_*.csv'],
        ['ratings + movies', 'Hive (local)', 'partitions + decades', 'hive_*.csv'],
        ['pairs + movies', 'Python analytics', 'Jaccard + lift', 'recommendations_index.json'],
    ], columns=['Input', 'Engine', 'Operation', 'Output'])
    st.dataframe(flow, use_container_width=True)

# ============================================================
# HDFS & MapReduce
# ============================================================
elif page == '📦 HDFS & MapReduce':
    st.header('HDFS & MapReduce')

    st.subheader('Block Size vs Mapper Count (real run)')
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
        fig = px.bar(df, x='block_size', y='launched_maps', color='block_size',
                     title='Launched Mappers by Block Size', text='launched_maps')
        st.plotly_chart(fig, use_container_width=True)
        fig2 = px.bar(df, x='block_size', y='elapsed_ms', color='block_size',
                      title='Elapsed Time (ms) by Block Size')
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.warning('block_mapper_comparison.json not found')

    st.subheader('MovieStats Output (top 15 by rating count)')
    mdf = load_csv('mr_movie_stats.csv')
    if mdf is not None:
        st.dataframe(mdf.sort_values('count', ascending=False).head(15) if 'count' in mdf.columns else mdf.head(15),
                     use_container_width=True)
        if 'count' in mdf.columns and 'title' in mdf.columns:
            top = mdf.sort_values('count', ascending=False).head(10)
            fig = px.bar(top, x='title', y='count', color='avg' if 'avg' in mdf.columns else None,
                         title='Top 10 Movies by Rating Count (MapReduce)')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('mr_movie_stats.csv not found')

# ============================================================
# Pig
# ============================================================
elif page == '🐷 Apache Pig':
    st.header('Apache Pig (reference-validated)')
    st.info('Pig 0.17.0 could not run on Hadoop 3.4.2 (OperatorKey NPE). '
            'Outputs below were generated by a reference Python implementation and are clearly labeled.')

    st.subheader('Top 20 Movies (supplementary, >= ratings)')
    pdf = load_csv('pig_top20_supplementary.csv')
    if pdf is not None:
        st.dataframe(pdf, use_container_width=True)
        if 'rating_count' in pdf.columns and 'title' in pdf.columns:
            fig = px.bar(pdf.head(10), x='title', y='rating_count', color='avg_rating',
                         title='Top 10 by Rating Count (Pig reference)')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('pig_top20_supplementary.csv not found')

    st.subheader('Genre Stats')
    gdf = load_csv('pig_genre_stats.csv')
    if gdf is not None:
        st.dataframe(gdf, use_container_width=True)
        fig = px.bar(gdf, x='genre', y='avg_rating', color='rating_count',
                     title='Average Rating per Genre (Pig)')
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('pig_genre_stats.csv not found')

    st.subheader('Official >=500 threshold result')
    p500 = load_csv('pig_top20_500.csv')
    if p500 is not None:
        st.dataframe(p500, use_container_width=True)
        st.caption('MovieLens Small has no movie with >= 500? Actually 0 rows — see progress.md (no movie reaches threshold in this subset).')
    else:
        st.warning('pig_top20_500.csv not found')

# ============================================================
# Hive
# ============================================================
elif page == '🐝 Apache Hive':
    st.header('Apache Hive (real run, local mode)')
    st.markdown(
        'Hive 3.1.3 runs under JDK 8, Hadoop conf forced to local mode '
        '(mapreduce.framework.name=local), HADOOP_HEAPSIZE=2048 to avoid OOM.'
    )

    st.subheader('Partition Summary (by rating year)')
    hp = load_csv('hive_partition_summary.csv')
    if hp is not None:
        st.dataframe(hp, use_container_width=True)
        if 'rating_year' in hp.columns:
            fig = px.line(hp, x='rating_year', y='avg_rating', markers=True,
                          title='Avg Rating by Rating Year (Hive)')
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('hive_partition_summary.csv not found')

    st.subheader('Top Movie per Decade (window function)')
    htd = load_csv('hive_top_movie_per_decade.csv')
    if htd is not None:
        st.dataframe(htd, use_container_width=True)
    else:
        st.warning('hive_top_movie_per_decade.csv not found')

    st.subheader('Decade Trends')
    hdt = load_csv('hive_decade_trends.csv')
    if hdt is not None:
        if 'decade' in hdt.columns:
            hdt = hdt[hdt['decade'].notna()]
            hdt = hdt[hdt['decade'].astype(str).str.upper() != 'NULL']
        st.dataframe(hdt, use_container_width=True)
        if 'decade' in hdt.columns and 'avg_rating' in hdt.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=hdt['decade'], y=hdt['num_ratings'], name='num_ratings', yaxis='y'))
            fig.add_trace(go.Scatter(x=hdt['decade'], y=hdt['avg_rating'], name='avg_rating',
                                     yaxis='y2', mode='lines+markers'))
            fig.update_layout(title='Decade Trends (Hive)',
                              yaxis=dict(title='Number of ratings'),
                              yaxis2=dict(title='Average rating', overlaying='y', side='right'))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('hive_decade_trends.csv not found')

# ============================================================
# Analytics
# ============================================================
elif page == '📊 Analytics':
    st.header('Analytical Answers (5 exam questions)')
    aa = load_json('analytical_answers.json')
    if not aa:
        st.warning('analytical_answers.json not found')
    else:
        st.subheader('Q1: Top 10 Movies by Rating Count')
        q1 = aa.get('q1_top_10_movies_by_rating_count', [])
        if q1:
            df = pd.DataFrame(q1, columns=['movieId', 'title', 'rating_count', 'avg_rating'])
            st.dataframe(df, use_container_width=True)
            fig = px.bar(df, x='title', y='rating_count', color='avg_rating',
                         title='Top 10 by Rating Count')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

        st.subheader('Q2: Top 10 by Avg Rating (min 50 ratings)')
        q2 = aa.get('q2_top_10_movies_by_avg_rating_min50', [])
        if q2:
            df = pd.DataFrame(q2, columns=['movieId', 'title', 'rating_count', 'avg_rating'])
            st.dataframe(df, use_container_width=True)

        st.subheader('Q3: Genre Stats')
        q3 = aa.get('q3_genre_stats', [])
        if q3:
            df = pd.DataFrame(q3)
            st.dataframe(df, use_container_width=True)
            fig = px.bar(df, x='genre', y='avg_rating', color='rating_count',
                         title='Avg Rating per Genre')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

        st.subheader('Q4: Ratings by Year')
        q4 = aa.get('q4_ratings_by_year', [])
        if q4:
            df = pd.DataFrame(q4)
            st.dataframe(df, use_container_width=True)
            fig = px.line(df, x='year', y='num_ratings', markers=True,
                          title='Ratings per Year')
            st.plotly_chart(fig, use_container_width=True)

        st.subheader('Q5: Dataset Summary')
        st.json(aa.get('q5_dataset_summary', {}))

        if 'q6_top_cooccurrence_pairs' in aa:
            st.subheader('Q6: Top Co-occurrence Pairs')
            df = pd.DataFrame(aa['q6_top_cooccurrence_pairs'])
            st.dataframe(df, use_container_width=True)

# ============================================================
# Recommendations
# ============================================================
elif page == '🤝 Recommendations':
    st.header('Recommendations Index')
    ri = load_json('recommendations_index.json')
    if not ri:
        st.warning('recommendations_index.json not found')
    else:
        st.metric('Users (liked set)', ri.get('num_users', 0))
        recs = ri.get('recommendations', [])
        st.metric('Recommendations', len(recs))
        df = pd.DataFrame(recs)
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            if 'jaccard' in df.columns and 'titleA' in df.columns:
                fig = px.scatter(df, x='jaccard', y='lift', size='co_count',
                                 hover_data=['titleA', 'titleB'],
                                 title='Jaccard vs Lift (top 50 pairs)')
                st.plotly_chart(fig, use_container_width=True)
            st.subheader('Top 10 by Co-count')
            st.dataframe(df.head(10), use_container_width=True)

# ============================================================
# Charts
# ============================================================
elif page == '📈 Charts':
    st.header('Generated Charts (300 DPI)')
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
# Outputs & Evidence
# ============================================================
elif page == '📁 Outputs & Evidence':
    st.header('Outputs & Evidence')
    st.subheader('Output files')
    files = sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []
    st.dataframe(pd.DataFrame({'file': files}), use_container_width=True)

    st.subheader('Execution logs')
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

    st.subheader('Environment audit (excerpt)')
    ea = os.path.join(OUT, 'environment_audit.md')
    if os.path.exists(ea):
        with open(ea) as f:
            st.markdown(f.read()[:4000])

# ============================================================
# Execution Modes
# ============================================================
elif page == '✅ Execution Modes':
    st.header('Execution Mode Disclosure')
    st.markdown('Every component mode is tracked in `outputs/progress.md`. No simulated result is presented as distributed.')
    modes = pd.DataFrame([
        ['HDFS daemons', 'Real', '5 daemons UP via --daemon start'],
        ['Hadoop MapReduce (Java)', 'Real', 'YARN, 1 vs 3 mappers'],
        ['Hadoop Streaming (Python)', 'Real', 'distributed run'],
        ['Apache Pig', 'Reference-validated', 'Pig tool blocked by Hadoop 3.4; outputs via reference Python'],
        ['Apache Hive', 'Real', 'local mode, JDK 8'],
        ['Analytics (Python)', 'Local reference', 'pandas/numpy'],
        ['Charts', 'Local', 'matplotlib 300 DPI'],
        ['Dashboard', 'Local', 'Streamlit + Plotly'],
    ], columns=['Component', 'Mode', 'Notes'])
    st.dataframe(modes, use_container_width=True)

    prog = os.path.join(OUT, 'progress.md')
    if os.path.exists(prog):
        with st.expander('Full progress.md'):
            with open(prog) as f:
                st.markdown(f.read())

st.caption('MovieLens Latest Small — Big Data Pipeline · Freebuff/Buffy')
