import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'outputs')

def load(n):
    return json.load(open(os.path.join(OUT, n)))

def test_q1_threshold():
    d = load('analytical_answers.json')
    q1 = d['q1_highest_rated_min_1000']
    assert q1['threshold'] == 1000
    assert q1['qualifying_count'] == 0
    assert q1['qualifying_movies'] == []

def test_long_tail():
    d = load('analytical_answers.json')
    lt = d['q3_long_tail']
    assert lt['total_movies'] == 9742
    assert lt['movies_unrated'] == 18
    assert lt['exactly_one_rating']['count'] > 0

def test_recommendations_no_self():
    d = load('recommendations_index.json')
    for k, v in d['recommendations'].items():
        for r in v:
            assert int(k) != r['movieId']

def test_recommendations_metrics():
    d = load('recommendations_index.json')
    r = d['recommendations']['318'][0]
    assert 'confidence' in r and 'jaccard' in r and 'lift' in r
    assert r['co_count'] > 0

def test_decade_weighted():
    import csv
    rows = list(csv.DictReader(open(os.path.join(OUT, 'hive_decade_trends.csv'))))
    assert 'weighted_avg_rating' in rows[0]
    # weighted differs from unweighted for at least one decade
    diff = any(abs(float(r['weighted_avg_rating']) - float(r['unweighted_avg_rating'])) > 1e-9 for r in rows if r['decade'] != 'NULL')
    assert diff

def test_execution_mode():
    d = load('execution_mode.json')
    assert 'apache_pig' in d['components']
    assert d['components']['apache_pig']['status'] == 'REFERENCE VALIDATED'
