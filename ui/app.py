import json, os, sys, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI_DIR = os.path.dirname(os.path.abspath(__file__))
if UI_DIR not in sys.path:
    sys.path.insert(0, UI_DIR)

import streamlit as st
import pandas as pd
import numpy as np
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
    'ANALYTICS': ['🎬 Movie Explorer', '🤝 Recommendation Explorer', '🎭 Genre Analytics',
                  '📉 Long-tail Analytics', '📅 Decade Analytics'],
    'EVIDENCE': ['📈 Visualization Gallery', '📁 Output Explorer', '✅ Execution Modes'],
}

if 'page' not in st.session_state:
    st.session_state.page = '🏠 Dashboard Overview'

@st.cache_data(show_spinner=False, ttl=300)
def load_json(name):
    # Try a few candidate locations so the app works regardless of how it is launched.
    candidates = [os.path.join(OUT, name),
                  os.path.join(os.getcwd(), 'outputs', name),
                  os.path.join(os.getcwd(), name)]
    for p in candidates:
        if os.path.exists(p):
            try:
                with open(p, encoding='utf-8') as f:
                    return json.load(f)
            except (OSError, json.JSONDecodeError):
                continue
    return None

@st.cache_data(show_spinner=False, ttl=300)
def load_csv(name):
    candidates = [os.path.join(OUT, name),
                  os.path.join(os.getcwd(), 'outputs', name),
                  os.path.join(os.getcwd(), name)]
    p = None
    for c in candidates:
        if os.path.exists(c):
            p = c
            break
    if p is None:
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

@st.cache_data(show_spinner=False)
def load_movies_meta():
    p = os.path.join(OUT, 'movies_metadata.csv')
    if os.path.exists(p):
        return pd.read_csv(p)
    # fallback from mr stats
    mdf = load_csv('mr_movie_stats.csv')
    if mdf is not None:
        df = mdf[['movieId', 'title', 'genres']].copy()
        df['release_year'] = df['title'].str.extract(r'\((\d{4})\)').astype('Int64')
        return df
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
        'MovieLens Latest Small<br/>100,836 ratings · 610 users · 9,742 movies<br/>3,683 tags'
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

page = st.session_state.page

titles = {
    '🏠 Dashboard Overview': ('Dashboard Overview', 'Project scale, purpose and capabilities'),
    '🏗️ System Architecture': ('System Architecture', 'Layered view of the MovieLens big-data pipeline'),
    '🔄 Data Processing': ('Data Processing', 'End-to-end pipeline from raw CSVs to dashboard outputs'),
    '📦 HDFS & MapReduce': ('HDFS & MapReduce', 'Block experiment and movie statistics'),
    '🎬 Movie Explorer': ('Movie Explorer', 'Searchable catalog with ratings and recommendations'),
    '🤝 Recommendation Explorer': ('Recommendation Explorer', 'Interactive co-occurrence recommendations'),
    '🎭 Genre Analytics': ('Genre Analytics', 'Quality and popularity by genre'),
    '📉 Long-tail Analytics': ('Long-tail Analytics', 'Rating concentration across the catalog'),
    '📅 Decade Analytics': ('Decade Analytics', 'Ratings by movie release decade'),
    '🐷 Apache Pig': ('Apache Pig', 'Top movies and genre statistics'),
    '🐝 Apache Hive': ('Apache Hive', 'Partitions, decades, window functions'),
    '📈 Visualization Gallery': ('Visualization Gallery', 'Publication-ready charts'),
    '📁 Output Explorer': ('Output Explorer', 'All generated files and execution evidence'),
    '✅ Execution Modes': ('Execution Modes', 'Transparent classification of every component'),
}
t, sub = titles.get(page, (page, ''))
C.page_header(t, sub, breadcrumb='MovieLens Big Data Analytics')

# ============================================================ Dashboard Overview
if page == '🏠 Dashboard Overview':
    aa = load_json('analytical_answers.json')
    ds = aa.get('dataset_summary', {}) if aa else {}
    C.hero('MovieLens Big Data Analytics',
           'A streaming service wants popular movies and "people who liked this also liked" lists. '
           'This project implements the full big-data pipeline on the MovieLens Latest Small dataset '
           'using Hadoop, MapReduce, Pig, Hive and an interactive Streamlit dashboard.',
           chips=['Hadoop 3.4.2', 'MapReduce', 'Hadoop Streaming', 'Apache Pig 0.17.0',
                  'Apache Hive 3.1.3', 'Plotly', 'Streamlit'])
    C.kpi_row([
        ('Total Ratings', f"{ds.get('num_ratings', 100836):,}", '⭐'),
        ('Total Users', f"{ds.get('num_users', 610):,}", '👥'),
        ('Total Movies', f"{ds.get('num_movies', 9742):,}", '🎬'),
        ('Total Tags', f"{ds.get('num_tags', 3683):,}", '🏷️'),
    ])
    C.kpi_row([
        ('Movies Rated', f"{ds.get('num_movies_rated', 9724):,}", '🎞️'),
        ('Movies Unrated', f"{ds.get('num_movies_unrated', 18):,}", '🚫'),
        ('Rating Range', '0.5 – 5.0', '⭐'),
        ('Validation Date', ds.get('validation_date', '2026-12-14'), '📅'),
    ])

    C.section('Project Capabilities', 'What this pipeline delivers')
    C.capability_grid([
        ('🗄️', 'Distributed Storage', 'HDFS single-node, block-size experiment'),
        ('⚙️', 'MapReduce Processing', 'Java on YARN, 1 vs 3 mappers'),
        ('🐍', 'Hadoop Streaming', 'Python mapper and reducer'),
        ('🐷', 'Apache Pig', 'Top movies and genre statistics (reference-validated)'),
        ('🐝', 'Apache Hive', 'Partitioning, decades, window functions'),
        ('📈', 'Analytical Processing', 'Five exam questions answered'),
        ('🤝', 'Recommendation Engine', 'Jaccard and lift on 6,298 movies'),
        ('📊', 'Interactive Visualization', 'Plotly charts and Streamlit UI'),
    ])

    # key findings
    C.section('Key Analytical Findings', 'From analytical_answers.json')
    if aa:
        q1 = aa.get('q1_highest_rated_min_1000', {})
        st.markdown(f"**Q1 (min 1,000 ratings):** {q1.get('qualifying_count', 0)} movies qualify. "
                    f"MovieLens Small has no movie reaching 1,000 ratings.")
        q3 = aa.get('q3_long_tail', {})
        if q3:
            st.markdown(f"**Q3 (long tail):** {q3['exactly_one_rating']['count']:,} movies "
                        f"({q3['exactly_one_rating']['percentage']}%) have exactly one rating; "
                        f"{q3['movies_unrated']} movies are unrated.")
        q5 = aa.get('q5_decade_trends', {}).get('decade_trends', [])
        if q5:
            best = max(q5, key=lambda d: d['weighted_avg_rating'])
            st.markdown(f"**Q5 (decades):** Highest weighted decade average is "
                        f"{best['weighted_avg_rating']} in the {best['decade']}s.")

    C.section('Execution Status', 'From execution_mode.json')
    em = load_json('execution_mode.json')
    if em:
        comp = em.get('components', {})
        rows = [[k, v.get('status'), v.get('execution_mode')] for k, v in comp.items()]
        st.dataframe(pd.DataFrame(rows, columns=['Component', 'Status', 'Execution Mode']),
                     width="stretch", hide_index=True)

    # charts
    C.section('Required Overview Charts', 'From verified outputs')
    c1, c2 = st.columns(2)
    with c1:
        show_img('top10_movies.png', caption='Top 10 movies by rating count')
    with c2:
        show_img('genre_ratings.png', caption='Average rating per genre')
    c1, c2 = st.columns(2)
    with c1:
        show_img('ratings_by_year.png', caption='Ratings per year')
    with c2:
        show_img('decade_trends.png', caption='Decade trends')

# ============================================================ System Architecture
elif page == '🏗️ System Architecture':
    C.section('Layered Architecture', 'Top-to-bottom data flow')
    layers = [
        ('1. Data Source', 'MovieLens Latest Small', 'ratings.csv (100,836), movies.csv (9,742), tags.csv (3,683), links.csv (9,742). Stored locally, never committed.'),
        ('2. Distributed Storage', 'Hadoop 3.4.2 HDFS', 'Single-node (NameNode + DataNode), replication 1. Block-size experiment: 128 MB vs 1 MB.'),
        ('3. Processing Layer', 'Java MapReduce · Streaming · Pig · Hive', 'Java MapReduce on YARN; Hadoop Streaming (Python); Apache Pig 0.17.0; Apache Hive 3.1.3 (local mode).'),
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

# ============================================================ Data Processing
elif page == '🔄 Data Processing':
    C.section('Pipeline Phases', 'Ten phases from raw data to dashboard')
    phases = [
        ('Environment and Dataset Audit', 'Verified OS, WSL, RAM, disk. Validated all CSVs: headers, row counts, types, rating range, referential integrity.', 'Audit'),
        ('Repository Initialization', 'Git repo, .gitignore, README, directory tree.', 'Git'),
        ('HDFS', 'Started 5 daemons via daemon mode. Uploaded dataset to /user/p4/raw/. Block-size experiment: 128 MB (1 block) vs 1 MB (3 blocks).', 'Hadoop HDFS'),
        ('Java MapReduce', 'MovieStats: avg rating plus count per movie. MoviePairs: two-stage co-occurrence (rating >= 4). Mapper comparison: 1 map vs 3 maps.', 'MapReduce'),
        ('Python Streaming', 'Hadoop Streaming with Python mapper and reducer for movie stats. Real distributed run.', 'Streaming'),
        ('Apache Pig', 'top20_and_genres.pig: top 20 with >=500 ratings, avg per genre. Reference-validated (Pig tool blocked).', 'Pig'),
        ('Apache Hive', 'Staging tables, partition by rating year, decade trends, top movie per decade (window functions).', 'Hive'),
        ('Analytics', 'analytical_answers.py: 5 exam questions. recommendations.py: per-movie Jaccard and lift.', 'Python'),
        ('Charts', 'make_charts.py: PNGs at 300 DPI.', 'matplotlib'),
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

# ============================================================ HDFS & MapReduce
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
        with c1: C.kpi_card('Default Block', bmc['default_block']['block_size'], '📦')
        with c2: C.kpi_card('Default Maps', bmc['default_block']['launched_maps'], '⚙️')
        with c3: C.kpi_card('Small Block', bmc['small_block']['block_size'], '📦')
        with c4: C.kpi_card('Small Maps', bmc['small_block']['launched_maps'], '⚙️')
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
        st.info("Note: the number of input splits and mappers depends on the InputFormat and split configuration. "
                "HDFS block count does not universally equal mapper count.")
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
                     color_continuous_scale='Blues', hover_data=['genres', 'avg'])
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(style(fig, height=420), width="stretch")
    else:
        C.empty_state('Missing data', 'mr_movie_stats.csv not found.')
# ============================================================ Movie Explorer
elif page == '🎬 Movie Explorer':
    meta = load_movies_meta()
    mdf = load_csv('mr_movie_stats.csv')
    if meta is None:
        C.empty_state('Missing data', 'movies_metadata.csv not found.')
    else:
        # merge stats
        stats = mdf if mdf is not None else pd.DataFrame()
        if not stats.empty:
            meta = meta.merge(stats[['movieId', 'count', 'avg']], on='movieId', how='left')
        meta['count'] = meta['count'].fillna(0).astype(int)
        meta['avg'] = meta['avg'].fillna(0.0)
        meta['release_decade'] = (meta['release_year'] // 10 * 10).astype('Int64') if 'release_year' in meta.columns else None

        C.section('Filters', 'Search the movie catalog')
        c1, c2, c3 = st.columns(3)
        with c1:
            q = st.text_input('Title search', '')
        with c2:
            genres_all = sorted(set('|'.join(meta['genres'].fillna('').tolist()).split('|')))
            genres_all = [g for g in genres_all if g and g != '(no genres listed)']
            genre_filter = st.multiselect('Genre', genres_all)
        with c3:
            decades = sorted(meta['release_decade'].dropna().unique().tolist()) if 'release_decade' in meta.columns else []
            decade_filter = st.multiselect('Release decade', decades)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            min_count = st.number_input('Min rating count', min_value=0, value=0, step=1)
        with c2:
            rating_range = st.slider('Avg rating range', 0.0, 5.0, (0.0, 5.0), step=0.1)
        with c3:
            sort_by = st.selectbox('Sort by', ['Popularity (count)', 'Avg rating', 'Title'])
        with c4:
            page_size = st.selectbox('Page size', [25, 50, 100], index=0)

        filt = meta.copy()
        if q:
            filt = filt[filt['title'].str.contains(q, case=False, na=False)]
        if genre_filter:
            filt = filt[filt['genres'].apply(lambda g: any(x in str(g).split('|') for x in genre_filter))]
        if decade_filter:
            filt = filt[filt['release_decade'].isin(decade_filter)]
        filt = filt[(filt['count'] >= min_count) & (filt['avg'] >= rating_range[0]) & (filt['avg'] <= rating_range[1])]
        if sort_by == 'Popularity (count)':
            filt = filt.sort_values('count', ascending=False)
        elif sort_by == 'Avg rating':
            filt = filt.sort_values('avg', ascending=False)
        else:
            filt = filt.sort_values('title')

        total = len(filt)
        st.markdown(f"**{total:,} movies match**")
        if total == 0:
            C.empty_state('No results', 'Adjust filters.')
        else:
            # pagination
            if 'me_page' not in st.session_state:
                st.session_state.me_page = 0
            n_pages = (total - 1) // page_size + 1
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if st.button('◀ Prev', key='me_prev') and st.session_state.me_page > 0:
                    st.session_state.me_page -= 1
            with col2:
                st.markdown(f"<div style='text-align:center;color:#9ca3af;'>Page {st.session_state.me_page+1} of {n_pages}</div>", unsafe_allow_html=True)
            with col3:
                if st.button('Next ▶', key='me_next') and st.session_state.me_page < n_pages - 1:
                    st.session_state.me_page += 1
            start = st.session_state.me_page * page_size
            page_df = filt.iloc[start:start + page_size]
            st.dataframe(page_df[['movieId', 'title', 'genres', 'release_year', 'count', 'avg']],
                         width="stretch", hide_index=True,
                         column_config={
                             'movieId': st.column_config.NumberColumn('ID'),
                             'title': st.column_config.TextColumn('Title', width='large'),
                             'genres': st.column_config.TextColumn('Genres', width='medium'),
                             'release_year': st.column_config.NumberColumn('Year'),
                             'count': st.column_config.NumberColumn('Ratings', format='%d'),
                             'avg': st.column_config.NumberColumn('Avg Rating', format='%.4f'),
                         })

        C.section('Selected Movie Detail', 'Pick a movie to inspect')
        movie_options = filt['title'].tolist()[:500] if total > 0 else meta['title'].tolist()[:500]
        sel_title = st.selectbox('Select movie', movie_options, key='me_sel')
        if sel_title:
            row = meta[meta['title'] == sel_title].iloc[0]
            mid = int(row['movieId'])
            C.kpi_row([
                ('Movie ID', str(mid), '🎬'),
                ('Release Year', str(row.get('release_year', '')), '📅'),
                ('Ratings', f"{int(row.get('count', 0)):,}", '⭐'),
                ('Avg Rating', f"{float(row.get('avg', 0)):.4f}", '⭐'),
            ])
            st.markdown(f"**Genres:** {row.get('genres', '')}")
            # rating distribution from ratings.csv not available on cloud; show recommendations instead
            ri = load_json('recommendations_index.json')
            if ri:
                recs = ri.get('recommendations', {}).get(str(mid), [])
                if recs:
                    C.section('Top 5 Co-liked Recommendations', 'From recommendation index')
                    rdf = pd.DataFrame(recs).head(5)
                    st.dataframe(rdf, width="stretch", hide_index=True)
                    fig = px.bar(rdf, x='title', y='co_count', color='confidence',
                                 title=f'Top recommendations for {sel_title}',
                                 color_continuous_scale='Blues')
                    fig.update_xaxes(tickangle=35)
                    st.plotly_chart(style(fig, height=360), width="stretch")

# ============================================================ Recommendation Explorer
elif page == '🤝 Recommendation Explorer':
    ri = load_json('recommendations_index.json')
    meta = load_movies_meta()
    if not ri:
        C.empty_state('Missing data', 'recommendations_index.json not found.')
    else:
        recs = ri.get('recommendations', {})
        movie_ids = sorted(recs.keys(), key=lambda x: int(x))
        title_map = {}
        if meta is not None:
            title_map = dict(zip(meta['movieId'].astype(str), meta['title']))
        # searchable dropdown: filter by typing
        search = st.text_input('Search movie', '')
        if search:
            cand_ids = [mid for mid in movie_ids if search.lower() in title_map.get(mid, '').lower()]
        else:
            cand_ids = movie_ids
        if not cand_ids:
            C.empty_state('No matches', 'No movies match the search.')
        else:
            options = [f"{title_map.get(mid, mid)} (id {mid})" for mid in cand_ids[:300]]
            sel = st.selectbox('Select movie', options, key='re_sel')
            sel_id = cand_ids[options.index(sel)] if sel in options else cand_ids[0]
            # Actually map back by index
            sel_idx = options.index(sel)
            sel_id = cand_ids[sel_idx]
            sel_title = title_map.get(sel_id, sel_id)
            movie_recs = recs.get(sel_id, [])
            C.kpi_row([
                ('Selected Movie', sel_title, '🎬'),
                ('Eligible Users', f"{ri.get('num_users', 0):,}", '👥'),
                ('Recommendations', str(len(movie_recs)), '🤝'),
            ])
            if not movie_recs:
                C.empty_state('No recommendations', 'This movie has no co-occurrence pairs.')
            else:
                rdf = pd.DataFrame(movie_recs)
                sort_opt = st.selectbox('Sort by', ['co_count', 'confidence', 'jaccard', 'lift'], key='re_sort')
                rdf = rdf.sort_values(sort_opt, ascending=False)
                top_n = st.radio('Show', [5, 10], horizontal=True, key='re_n')
                view = rdf.head(top_n)
                C.section(f'Top {top_n} Recommendations', 'Co-liked movies')
                st.dataframe(view, width="stretch", hide_index=True,
                             column_config={
                                 'movieId': st.column_config.NumberColumn('ID'),
                                 'title': st.column_config.TextColumn('Title', width='large'),
                                 'co_count': st.column_config.NumberColumn('Co-count', format='%d'),
                                 'countA': st.column_config.NumberColumn('Count A', format='%d'),
                                 'countB': st.column_config.NumberColumn('Count B', format='%d'),
                                 'confidence': st.column_config.NumberColumn('Confidence', format='%.6f'),
                                 'jaccard': st.column_config.NumberColumn('Jaccard', format='%.6f'),
                                 'lift': st.column_config.NumberColumn('Lift', format='%.6f'),
                             })
                fig = px.bar(view, x='title', y='co_count', color='confidence',
                             title=f'Recommendations for {sel_title}',
                             color_continuous_scale='Blues', hover_data=['jaccard', 'lift'])
                fig.update_xaxes(tickangle=35)
                st.plotly_chart(style(fig, height=400), width="stretch")
                with st.expander('How these are computed'):
                    st.markdown("""
- **co_count**: number of users who liked both movies (rating >= 4).
- **Confidence(A → B)** = co_count / users_who_liked(A).
- **Jaccard** = co_count / (countA + countB - co_count).
- **Lift** = co_count × eligible_users / (countA × countB).
- Jaccard and lift are symmetric; confidence is directional.
""")

# ============================================================ Genre Analytics
elif page == '🎭 Genre Analytics':
    aa = load_json('analytical_answers.json')
    if not aa or 'q2_genre_ratings' not in aa:
        C.empty_state('Missing data', 'analytical_answers.json not found.')
    else:
        gdata = aa['q2_genre_ratings']
        stats = pd.DataFrame(gdata['genre_stats'])
        C.section('Genre Statistics', 'Rating-weighted averages')
        sort_opt = st.selectbox('Sort by', ['Weighted avg rating', 'Rating count', 'Movie count', 'Genre name'])
        if sort_opt == 'Weighted avg rating':
            stats = stats.sort_values('weighted_avg_rating', ascending=False)
        elif sort_opt == 'Rating count':
            stats = stats.sort_values('rating_count', ascending=False)
        elif sort_opt == 'Movie count':
            stats = stats.sort_values('movie_count', ascending=False)
        else:
            stats = stats.sort_values('genre')
        st.dataframe(stats, width="stretch", hide_index=True,
                     column_config={
                         'genre': st.column_config.TextColumn('Genre'),
                         'rating_count': st.column_config.NumberColumn('Ratings', format='%d'),
                         'weighted_avg_rating': st.column_config.NumberColumn('Weighted Avg', format='%.4f'),
                         'movie_count': st.column_config.NumberColumn('Movies', format='%d'),
                     })
        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(stats, x='genre', y='weighted_avg_rating', color='rating_count',
                         title='Genre Quality Ranking (weighted avg)', color_continuous_scale='Oranges')
            fig.update_xaxes(tickangle=35)
            st.plotly_chart(style(fig, height=400), width="stretch")
        with c2:
            fig = px.bar(stats, x='genre', y='rating_count', color='weighted_avg_rating',
                         title='Genre Popularity Ranking (rating count)', color_continuous_scale='Blues')
            fig.update_xaxes(tickangle=35)
            st.plotly_chart(style(fig, height=400), width="stretch")
        C.section('Quality vs Popularity', 'Scatter plot')
        fig = px.scatter(stats, x='rating_count', y='weighted_avg_rating', size='movie_count',
                         hover_data=['genre', 'movie_count'], text='genre',
                         title='Genre Quality vs Popularity', color_discrete_sequence=charts.PALETTE)
        st.plotly_chart(style(fig, height=440), width="stretch")
        C.section('Separate Rankings', 'Top genres')
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Highest-rated genres (quality)**")
            st.dataframe(pd.DataFrame(gdata['quality_ranking']).head(10), width="stretch", hide_index=True)
        with c2:
            st.markdown("**Most-rated genres (popularity)**")
            st.dataframe(pd.DataFrame(gdata['popularity_ranking']).head(10), width="stretch", hide_index=True)

# ============================================================ Long-tail Analytics
elif page == '📉 Long-tail Analytics':
    aa = load_json('analytical_answers.json')
    if not aa or 'q3_long_tail' not in aa:
        C.empty_state('Missing data', 'analytical_answers.json not found.')
    else:
        lt = aa['q3_long_tail']
        C.kpi_row([
            ('Total Movies', f"{lt['total_movies']:,}", '🎬'),
            ('Movies Rated', f"{lt['movies_rated']:,}", '🎞️'),
            ('Movies Unrated', f"{lt['movies_unrated']:,}", '🚫'),
        ])
        C.kpi_row([
            ('Exactly 1 rating', f"{lt['exactly_one_rating']['count']:,} ({lt['exactly_one_rating']['percentage']}%)", '📉'),
            ('≤ 5 ratings', f"{lt['at_most_five']['count']:,} ({lt['at_most_five']['percentage']}%)", '📉'),
            ('≤ 10 ratings', f"{lt['at_most_ten']['count']:,} ({lt['at_most_ten']['percentage']}%)", '📉'),
            ('≤ 50 ratings', f"{lt['at_most_fifty']['count']:,} ({lt['at_most_fifty']['percentage']}%)", '📉'),
        ])
        # distribution from mr stats
        mdf = load_csv('mr_movie_stats.csv')
        if mdf is not None:
            counts = mdf['count']
            C.section('Rating Count Distribution', 'Histogram of per-movie rating counts')
            fig = px.histogram(mdf, x='count', nbins=50, title='Long-tail Frequency Distribution',
                               color_discrete_sequence=charts.PALETTE)
            st.plotly_chart(style(fig, height=380), width="stretch")
            # buckets
            buckets = pd.cut(mdf['count'], bins=[0, 1, 5, 10, 50, 100, 500, 10000],
                             labels=['1', '2-5', '6-10', '11-50', '51-100', '101-500', '500+'])
            bdf = buckets.value_counts().sort_index().reset_index(name='movies')
            if 'index' in bdf.columns:
                bdf = bdf.rename(columns={'index': 'bucket'})
            elif bdf.columns[0] != 'bucket':
                bdf = bdf.rename(columns={bdf.columns[0]: 'bucket'})
            C.section('Rating Buckets', 'Movies per rating-count bucket')
            fig = px.bar(bdf, x='bucket', y='movies', title='Rating Buckets',
                         color_discrete_sequence=charts.PALETTE)
            st.plotly_chart(style(fig, height=360), width="stretch")
            # Pareto
            C.section('Pareto Analysis', 'Cumulative share of ratings by movie rank')
            sdf = mdf.sort_values('count', ascending=False).reset_index(drop=True)
            sdf['cum_ratings'] = sdf['count'].cumsum()
            sdf['cum_share'] = sdf['cum_ratings'] / sdf['count'].sum() * 100
            sdf['movie_rank'] = sdf.index + 1
            sdf['movie_share'] = sdf['movie_rank'] / len(sdf) * 100
            fig = px.line(sdf, x='movie_share', y='cum_share',
                          title='Pareto: cumulative ratings share vs movie share',
                          labels={'movie_share': '% of movies', 'cum_share': '% of ratings'})
            st.plotly_chart(style(fig, height=380), width="stretch")
        st.markdown("**Explanation:** Most movies receive very few ratings. A small number of popular "
                    "movies account for a large share of all ratings (long tail).")

# ============================================================ Decade Analytics
elif page == '📅 Decade Analytics':
    aa = load_json('analytical_answers.json')
    hdt = load_csv('hive_decade_trends.csv')
    if hdt is not None:
        if 'decade' in hdt.columns:
            hdt = hdt[hdt['decade'].astype(str).str.upper() != 'NULL']
        # min rating count filter
        min_rc = st.slider('Minimum rating count per decade', 0, 5000, 0, step=100)
        if 'num_ratings' in hdt.columns:
            hdt = hdt[hdt['num_ratings'] >= min_rc]
        C.section('Decade Trends (Hive)', 'Rating-weighted vs unweighted')
        st.dataframe(hdt, width="stretch", hide_index=True)
        if 'decade' in hdt.columns and 'weighted_avg_rating' in hdt.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=hdt['decade'], y=hdt['num_ratings'], name='Number of ratings',
                                 marker_color=charts.PALETTE[0]))
            fig.add_trace(go.Scatter(x=hdt['decade'], y=hdt['weighted_avg_rating'], name='Weighted avg',
                                     yaxis='y2', mode='lines+markers', marker=dict(color=charts.PALETTE[1], size=8)))
            fig.add_trace(go.Scatter(x=hdt['decade'], y=hdt['unweighted_avg_rating'] if 'unweighted_avg_rating' in hdt.columns else hdt['avg_rating'],
                                     name='Unweighted avg', yaxis='y2', mode='lines+markers',
                                     marker=dict(color=charts.PALETTE[2], size=8), line=dict(dash='dot')))
            fig.update_layout(title='Decade Trends (Hive)',
                              yaxis=dict(title='Number of ratings'),
                              yaxis2=dict(title='Average rating', overlaying='y', side='right'))
            st.plotly_chart(style(fig, height=440), width="stretch")
        st.info("Primary answer uses rating-weighted average (sum of ratings / count). "
                "Unweighted = mean of per-movie averages. Release decade from movie title year, not rating timestamp.")

    if aa and 'q5_decade_trends' in aa:
        C.section('Decade Detail (analytics)', 'Median and top movie per decade')
        q5 = aa['q5_decade_trends']['decade_trends']
        qdf = pd.DataFrame([{
            'decade': d['decade'],
            'num_ratings': d['num_ratings'],
            'weighted_avg_rating': d['weighted_avg_rating'],
            'unweighted_avg_of_movie_avgs': d['unweighted_avg_of_movie_avgs'],
            'num_movies': d['num_movies'],
            'median_rating': d['median_rating'],
            'top_movie': d['highest_rated_movie']['title'],
            'top_movie_ratings': d['highest_rated_movie']['rating_count'],
        } for d in q5])
        st.dataframe(qdf, width="stretch", hide_index=True)

    # Q1 section
    if aa and 'q1_highest_rated_min_1000' in aa:
        q1 = aa['q1_highest_rated_min_1000']
        C.section('Q1: Highest Rated (min 1,000 ratings)', 'Official exam question')
        st.markdown(f"**Qualifying movies (>=1000 ratings): {q1['qualifying_count']}**")
        if q1['qualifying_count'] == 0:
            C.empty_state('No qualifying movies', 'MovieLens Small has no movie with 1,000+ ratings. Threshold not lowered.')
        for sup in q1.get('supplementary_rankings', []):
            with st.expander(f"Supplementary ranking: min {sup['threshold']} ratings ({sup['count']} movies)"):
                st.dataframe(pd.DataFrame(sup['movies']), width="stretch", hide_index=True)

# ============================================================ Apache Pig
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
    st.warning("Execution mode: REFERENCE VALIDATED. Pig 0.17.0 is blocked by Hadoop 3.4 incompatibility in this environment. "
               "Outputs are validated against a reference implementation, not genuine Pig execution.")

# ============================================================ Apache Hive
elif page == '🐝 Apache Hive':
    C.section('Rating-Year Partition Summary', 'Partitioned by rating year')
    hp = load_csv('hive_partition_summary.csv')
    if hp is not None:
        st.dataframe(hp, width="stretch", hide_index=True)
        if 'rating_year' in hp.columns and 'avg_rating' in hp.columns:
            fig = px.line(hp, x='rating_year', y='avg_rating', markers=True,
                          title='Average Rating by Rating Year (Hive)', color_discrete_sequence=charts.PALETTE,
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
            hdt = hdt[hdt['decade'].astype(str).str.upper() != 'NULL']
        st.dataframe(hdt, width="stretch", hide_index=True)
        if 'decade' in hdt.columns and 'num_ratings' in hdt.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=hdt['decade'], y=hdt['num_ratings'], name='Number of ratings',
                                 marker_color=charts.PALETTE[0]))
            ycol = 'weighted_avg_rating' if 'weighted_avg_rating' in hdt.columns else 'avg_rating'
            fig.add_trace(go.Scatter(x=hdt['decade'], y=hdt[ycol], name='Avg rating',
                                     yaxis='y2', mode='lines+markers',
                                     marker=dict(color=charts.PALETTE[1], size=8)))
            fig.update_layout(title='Decade Trends (Hive)',
                              yaxis=dict(title='Number of ratings'),
                              yaxis2=dict(title='Average rating', overlaying='y', side='right'))
            st.plotly_chart(style(fig, height=420), width="stretch")
    else:
        C.empty_state('Missing data', 'hive_decade_trends.csv not found.')

# ============================================================ Visualization Gallery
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

# ============================================================ Output Explorer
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

# ============================================================ Execution Modes
elif page == '✅ Execution Modes':
    C.section('Execution Mode Disclosure', 'No simulated result is presented as distributed')
    em = load_json('execution_mode.json')
    if em:
        comp = em.get('components', {})
        rows = [[k, v.get('status'), v.get('execution_mode'),
                 v.get('last_run'), ', '.join(v.get('output_files', [])[:2])] for k, v in comp.items()]
        st.dataframe(pd.DataFrame(rows, columns=['Component', 'Status', 'Execution Mode', 'Last Run', 'Outputs']),
                     width="stretch", hide_index=True)
        cloud = em.get('streamlit_cloud', {})
        st.markdown("**Streamlit Cloud:** accesses local HDFS = " + str(cloud.get('accesses_local_hdfs')) +
                    ", reads artifacts only = " + str(cloud.get('reads_artifacts_only')))
    else:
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
        st.dataframe(modes, width="stretch", hide_index=True)

    prog = os.path.join(OUT, 'progress.md')
    if os.path.exists(prog):
        with st.expander('Full progress.md'):
            with open(prog) as f:
                st.markdown(f.read())
    else:
        C.empty_state('Missing file', 'progress.md not found.')

st.markdown('<div style="text-align:center;color:#6b7280;font-size:0.75rem;margin-top:2rem;">'
            'MovieLens Latest Small — Big Data Pipeline</div>', unsafe_allow_html=True)
