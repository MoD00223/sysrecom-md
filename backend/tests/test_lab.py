from test_api import client


def test_lab_algorithms_produce_rankings(client):
    interactions = [
        {'user_id': 'u1', 'item_id': 'i1', 'rating': 5}, {'user_id': 'u1', 'item_id': 'i2', 'rating': 4},
        {'user_id': 'u2', 'item_id': 'i2', 'rating': 5}, {'user_id': 'u2', 'item_id': 'i3', 'rating': 4},
        {'user_id': 'u3', 'item_id': 'i1', 'rating': 4}, {'user_id': 'u3', 'item_id': 'i3', 'rating': 5},
    ]
    for algorithm in ('popularity', 'content', 'user-cf', 'item-cf', 'matrix-factorization', 'neural-cf', 'hybrid'):
        response = client.post('/lab/experiment', json={'algorithm': algorithm, 'user_id': 'u1', 'interactions': interactions, 'item_texts': ['science python', 'science models', 'history art'], 'epochs': 2})
        assert response.status_code == 200, response.text
        body = response.json()
        assert body['recommendations'] and 'metrics' in body
