import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'charts')
os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(figsize=(14, 9))
ax.set_xlim(0, 14)
ax.set_ylim(0, 9)
ax.axis('off')
fig.patch.set_facecolor('#f7f9fc')

def box(x, y, w, h, title, lines, color, fontsize=9):
    p = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.15',
                       facecolor=color, edgecolor='#333333', linewidth=1.2)
    ax.add_patch(p)
    ax.text(x + w/2, y + h - 0.25, title, ha='center', va='top',
            fontsize=fontsize+1, fontweight='bold', color='#111111')
    for i, ln in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.55 - i*0.28, ln, ha='left', va='top',
                fontsize=fontsize, color='#222222')

def arrow(x1, y1, x2, y2):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='->',
                        mutation_scale=14, linewidth=1.4, color='#555555')
    ax.add_patch(a)

# Title
ax.text(7, 8.6, 'MovieLens Big Data Analytics — System Architecture',
        ha='center', va='center', fontsize=16, fontweight='bold', color='#1f3864')

# Layer 1: Data source
box(0.3, 7.0, 13.4, 1.2, '1. Data Source — MovieLens Latest Small',
    ['ratings.csv (100,836)  |  movies.csv (9,742)  |  tags.csv (3,683)  |  links.csv (9,742)',
     'Local path: /mnt/c/Users/hp/ml-latest-small   (never committed; .gitignore)'], '#ddebf7')
arrow(7, 7.0, 7, 6.5)

# Layer 2: Storage
box(0.3, 5.2, 13.4, 1.2, '2. Storage — Hadoop 3.4.2 HDFS (single-node, replication=1)',
    ['NameNode + DataNode on localhost:9000  |  Block-size experiment: 128 MB (1 block) vs 1 MB (3 blocks)',
     'YARN ResourceManager + NodeManager  |  JobHistoryServer  |  daemons via --daemon start (no SSH)'], '#e2efda')
arrow(7, 5.2, 7, 4.7)

# Layer 3: Processing
box(0.3, 3.0, 13.4, 1.6, '3. Processing Layer (Big Data Engines)',
    ['Java MapReduce on YARN: MovieStats (avg+count per movie), MoviePairs (co-occurrence, rating>=4)  [REAL]',
     'Hadoop Streaming (Python 3): mapper_movie_stats.py / reducer_movie_stats.py  [REAL]',
     'Apache Pig 0.17.0: top20_and_genres.pig + SplitToBag UDF  [reference-validated, Pig tool blocked by Hadoop 3.4]',
     'Apache Hive 3.1.3 (JDK 8, embedded Derby, local mode): staging, partitions by year, decade window functions  [REAL]'],
    '#fff2cc')
arrow(7, 3.0, 7, 2.5)

# Layer 4: Analytics
box(0.3, 1.4, 6.5, 1.0, '4. Analytics — Python 3.14 (pandas/numpy)',
    ['analytical_answers.py: 5 exam questions',
     'recommendations.py: Jaccard + lift for 50 pairs'], '#fce4d6')
box(7.2, 1.4, 6.5, 1.0, '5. Visualization',
    ['make_charts.py: 4 PNGs at 300 DPI',
     'ui/app.py: Streamlit + Plotly dashboard'], '#d9e2f3')
arrow(6.8, 1.9, 7.2, 1.9)

# Layer 6: Outputs
box(0.3, 0.1, 13.4, 1.0, '6. Outputs & Evidence',
    ['CSV: mr_movie_stats, pig_*, hive_*  |  JSON: analytical_answers, recommendations_index, block_mapper_comparison',
     'progress.md (per-phase status)  |  execution_logs  |  charts/*.png (incl. this diagram)'], '#e4dfec')

plt.tight_layout()
fig.savefig(os.path.join(OUT, 'architecture.png'), dpi=200, bbox_inches='tight')
plt.close(fig)
print('wrote charts/architecture.png')
