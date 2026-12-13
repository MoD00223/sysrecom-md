"""Small, dependency-light experimental recommenders for the teaching lab.

The functions operate on an explicit interaction table so an experiment is
reproducible and never silently uses a learner's private history.
"""
from collections import defaultdict

import numpy as np


def _matrix(interactions):
    users = sorted({str(row['user_id']) for row in interactions}); items = sorted({str(row['item_id']) for row in interactions})
    ui = {u: i for i, u in enumerate(users)}; ii = {item: i for i, item in enumerate(items)}
    matrix = np.zeros((len(users), len(items)), dtype=float)
    for row in interactions:
        matrix[ui[str(row['user_id'])], ii[str(row['item_id'])]] = float(row.get('rating', 1))
    return users, items, matrix, ui, ii


def _popularity(matrix):
    return matrix.astype(bool).sum(axis=0).astype(float)


def _content(items, item_texts, user_seen, k):
    tokens = [set(text.lower().split()) for text in item_texts]
    profile = set().union(*(tokens[i] for i in user_seen)) if user_seen else set()
    scores = np.array([len(profile & words) / max(1, len(profile | words)) for words in tokens])
    return scores


def _cosine(matrix):
    norms = np.linalg.norm(matrix, axis=1, keepdims=True); normalized = matrix / np.maximum(norms, 1e-12)
    return normalized @ normalized.T


def _mf(matrix, factors, epochs, lr, reg):
    rng = np.random.default_rng(7); users = .05 * rng.normal(size=(matrix.shape[0], factors)); items = .05 * rng.normal(size=(matrix.shape[1], factors))
    observations = np.argwhere(matrix != 0)
    for _ in range(epochs):
        for user, item in observations:
            error = matrix[user, item] - users[user] @ items[item]
            old = users[user].copy(); users[user] += lr * (error * items[item] - reg * users[user]); items[item] += lr * (error * old - reg * items[item])
    return users @ items.T


def _ncf(matrix, factors, epochs, lr, reg):
    """A NumPy NCF teaching implementation: embeddings + one hidden MLP layer."""
    rng = np.random.default_rng(11); n_users, n_items = matrix.shape
    U = .05 * rng.normal(size=(n_users, factors)); V = .05 * rng.normal(size=(n_items, factors)); W = .05 * rng.normal(size=(2 * factors, factors)); out = .05 * rng.normal(size=factors); bias = 0.0
    positives = np.argwhere(matrix != 0); negatives = [(u, i) for u in range(n_users) for i in range(n_items) if matrix[u, i] == 0]
    for _ in range(epochs):
        for u, i in positives:
            j = negatives[(u * n_items + i + _) % len(negatives)] if negatives else (u, i)
            for item, target in ((i, 1.0), (j[1], 0.0)):
                x = np.concatenate((U[u], V[item])); h = np.tanh(x @ W); score = h @ out + bias; error = 1 / (1 + np.exp(-score)) - target
                grad_h = error * out * (1 - h * h); grad_x = grad_h @ W.T
                U[u] -= lr * (grad_x[:factors] + reg * U[u]); V[item] -= lr * (grad_x[factors:] + reg * V[item]); W -= lr * (np.outer(x, grad_h) + reg * W); out -= lr * (error * h + reg * out); bias -= lr * error
    scores = np.zeros((n_users, n_items))
    for u in range(n_users):
        for item in range(n_items):
            h = np.tanh(np.concatenate((U[u], V[item])) @ W); scores[u, item] = h @ out + bias
    return scores


def run_experiment(algorithm, interactions, item_texts, user_id, k=5, factors=8, epochs=20, alpha=.5):
    users, items, matrix, user_index, item_index = _matrix(interactions)
    if not users or not items or user_id not in user_index:
        raise ValueError('Le jeu de données doit contenir l’utilisateur demandé et au moins un item.')
    user = user_index[user_id]; seen = set(np.flatnonzero(matrix[user]));
    if algorithm == 'popularity': scores = _popularity(matrix)
    elif algorithm == 'content': scores = _content(items, item_texts, seen, k)
    elif algorithm == 'user-cf': scores = _cosine(matrix)[user] @ matrix
    elif algorithm == 'item-cf': scores = matrix[user] @ _cosine(matrix.T)
    elif algorithm == 'matrix-factorization': scores = _mf(matrix, factors, epochs, .02, .02)[user]
    elif algorithm == 'neural-cf': scores = _ncf(matrix, factors, epochs, .03, .001)[user]
    elif algorithm == 'hybrid': scores = alpha * _content(items, item_texts, seen, k) + (1 - alpha) * _mf(matrix, factors, epochs, .02, .02)[user]
    else: raise ValueError('Algorithme de laboratoire inconnu')
    scores = np.asarray(scores, dtype=float); scores[list(seen)] = -np.inf; order = np.argsort(-scores)[:max(1, min(k, len(items)))]
    recommended = [{'item_id': items[i], 'score': None if not np.isfinite(scores[i]) else round(float(scores[i]), 6), 'rank': rank + 1} for rank, i in enumerate(order)]
    similarity = _cosine(matrix.T) if algorithm in ('item-cf', 'hybrid') else _cosine(matrix)
    top_similarity = []
    if algorithm == 'item-cf' and seen:
        source = next(iter(seen)); top_similarity = [{'item_id': items[i], 'score': round(float(similarity[source, i]), 6)} for i in np.argsort(-similarity[source])[:min(5, len(items))] if i != source]
    relevant = {i for i, value in enumerate(matrix[user]) if value >= matrix[user].mean() and value > 0}; recommended_set = set(order.tolist()); hits = len(relevant & recommended_set)
    return {'algorithm': algorithm, 'user_id': user_id, 'recommendations': recommended, 'similarities': top_similarity, 'metrics': {'precision_at_k': round(hits / max(1, len(order)), 4), 'recall_at_k': round(hits / max(1, len(relevant)), 4), 'catalog_coverage_at_k': round(len(recommended_set) / max(1, len(items)), 4)}, 'dataset': {'users': len(users), 'items': len(items), 'interactions': int((matrix != 0).sum())}}
