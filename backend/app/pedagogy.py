"""Curated French curriculum for the RecSys engineering track.

The content is deliberately data-driven: the API and frontend can render the
same chapter model for lessons, search, quizzes and progress dashboards.
References are public, stable publisher, dataset or project documentation URLs.
"""

from .db import Chapter, LibraryResource, QuizQuestion

REFERENCES = [
    {'title': 'Recommender Systems Handbook', 'source': 'Springer', 'url': 'https://link.springer.com/book/10.1007/978-1-0716-2197-4'},
    {'title': 'MovieLens datasets', 'source': 'GroupLens Research', 'url': 'https://grouplens.org/datasets/movielens/'},
    {'title': 'Recommendation systems course', 'source': 'Google for Developers', 'url': 'https://developers.google.com/machine-learning/recommendation'},
    {'title': 'Feature extraction: TF-IDF', 'source': 'scikit-learn documentation', 'url': 'https://scikit-learn.org/stable/modules/feature_extraction.html'},
    {'title': 'Surprise documentation', 'source': 'Surprise project', 'url': 'https://surpriselib.com/'},
    {'title': 'Neural Collaborative Filtering', 'source': 'ACM / arXiv', 'url': 'https://arxiv.org/abs/1708.05031'},
    {'title': 'Self-Attentive Sequential Recommendation', 'source': 'IEEE / arXiv', 'url': 'https://arxiv.org/abs/1808.09781'},
    {'title': 'LightGCN: Simplifying and Powering GCN for Recommendation', 'source': 'SIGIR / arXiv', 'url': 'https://arxiv.org/abs/2002.02126'},
    {'title': 'PyTorch tutorials', 'source': 'PyTorch', 'url': 'https://pytorch.org/tutorials/'},
    {'title': 'Implicit feedback and ranking metrics', 'source': 'Elliot recommendation framework', 'url': 'https://elliot.readthedocs.io/en/latest/'}
]

ALGO_CODE = {
    'popular': """from collections import Counter\n\ndef popular(items, interactions, k=10):\n    counts = Counter(item for _, item, _ in interactions)\n    return sorted(items, key=lambda item: (-counts[item], item))[:k]""",
    'content': """from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\n\nvectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)\nX = vectorizer.fit_transform(item_texts)\nprofile = vectorizer.transform([user_profile])\nscores = cosine_similarity(profile, X).ravel()\nranking = scores.argsort()[::-1][:10]""",
    'neighbor': """import numpy as np\nfrom sklearn.metrics.pairwise import cosine_similarity\n\nR = np.asarray(user_item_matrix, dtype=float)\nS = cosine_similarity(R)\nS[np.arange(len(S)), np.arange(len(S))] = 0\nneighbors = np.argsort(-S[user_id])[:20]\nscores = S[user_id, neighbors] @ R[neighbors]\nranking = np.argsort(-scores)""",
    'mf': """import numpy as np\n\nU = 0.05 * np.random.randn(n_users, factors)\nV = 0.05 * np.random.randn(n_items, factors)\nfor _ in range(epochs):\n    for u, i, rating in observations:\n        error = rating - U[u] @ V[i]\n        U[u] += lr * (error * V[i] - reg * U[u])\n        V[i] += lr * (error * U[u] - reg * V[i])\nscores = U[user_id] @ V.T""",
    'ncf': """import torch\nimport torch.nn as nn\n\nclass NCF(nn.Module):\n    def __init__(self, n_users, n_items, dim=32):\n        super().__init__()\n        self.user = nn.Embedding(n_users, dim)\n        self.item = nn.Embedding(n_items, dim)\n        self.mlp = nn.Sequential(nn.Linear(2*dim, 64), nn.ReLU(), nn.Linear(64, 1))\n    def forward(self, users, items):\n        return self.mlp(torch.cat([self.user(users), self.item(items)], dim=1)).squeeze(1)""",
    'hybrid': """content = cosine_content_scores(user, items)\ncollab = collaborative_scores(user, items)\nalpha = 0.65\nscores = alpha * content + (1 - alpha) * collab\nranking = scores.argsort()[::-1]""",
}

CHAPTER_SPECS = [
    ('Introduction aux systèmes de recommandation', 'Fondements', 'introduire le problème, les acteurs, les signaux et la boucle de valeur', 'Prédire ou ordonner une utilité estimée : r̂(u,i) = f(u, i, contexte).', ['utility', 'candidat', 'classement', 'feedback explicite', 'feedback implicite'], 'popular'),
    ('Baselines, exploration et recommandation adaptative', 'Fondements', 'comparer une baseline, gérer le démarrage à froid et arbitrer exploitation/exploration', 'UCB(i) = μ̂ᵢ + c√(ln t / nᵢ) ; le second terme valorise l’incertitude.', ['popularité', 'randomisation contrôlée', 'epsilon-greedy', 'UCB', 'bandit contextuel'], 'popular'),
    ('Recommandation fondée sur le contenu', 'Fondements', 'représenter les documents et construire un profil à partir des préférences', 'tfidf(t,d) = tf(t,d) × log(N/(1+df(t))) ; sim(a,b) = a·b/(||a||||b||).', ['sac de mots', 'TF-IDF', 'similarité cosinus', 'profil utilisateur', 'diversité'], 'content'),
    ('Filtrage collaboratif par voisinage', 'Collaboratif & ranking', 'exploiter les ressemblances entre utilisateurs et entre items', 'sim(u,v) = Σᵢ(rᵤᵢ−r̄ᵤ)(rᵥᵢ−r̄ᵥ)/(σᵤσᵥ) ; r̂ᵤᵢ = r̄ᵤ + Σᵥ sim(u,v)(rᵥᵢ−r̄ᵥ)/Σᵥ|sim(u,v)|.', ['matrice user-item', 'cosinus', 'corrélation', 'k plus proches voisins', 'centrage'], 'neighbor'),
    ('Factorisation matricielle', 'Collaboratif & ranking', 'comprendre les facteurs latents et l’optimisation par gradient', 'min(U,V) Σ(u,i) (rᵤᵢ−pᵤ·qᵢ)² + λ(||pᵤ||²+||qᵢ||²).', ['facteurs latents', 'SGD', 'régularisation', 'biais', 'ALS'], 'mf'),
    ('Learning to Rank et feedback implicite', 'Collaboratif & ranking', 'passer de la prédiction de note à l’optimisation d’un ordre', 'L_BPR = −Σ ln σ(xᵤᵢ − xᵤⱼ) ; un item positif doit dépasser un item négatif.', ['pairwise loss', 'BPR', 'negative sampling', 'top-k', 'exposition'], 'neighbor'),
    ('Systèmes de recommandation hybrides', 'Collaboratif & ranking', 'combiner plusieurs sources de signal sans masquer leurs hypothèses', 's(u,i) = αs_content + (1−α)s_collab, après calibration des échelles.', ['hybridisation pondérée', 'cascade', 'features communes', 'fallback', 'calibration'], 'hybrid'),
    ('Recommandation neuronale : NCF et Two-Tower', 'Modèles avancés', 'apprendre des interactions non linéaires et séparer retrieval et ranking', 'ŷᵤᵢ = MLP([pᵤ;qᵢ]) ; la Two-Tower maximise la proximité des représentations.', ['embedding', 'MLP', 'Two-Tower', 'retrieval', 'in-batch negatives'], 'ncf'),
    ('Recommandation séquentielle et Transformers', 'Modèles avancés', 'modéliser l’ordre et l’intention récente dans une session', 'Attention(Q,K,V) = softmax(QKᵀ/√dₖ)V.', ['séquence', 'position', 'self-attention', 'masque causal', 'session'], 'ncf'),
    ('Recommandation par graphes : LightGCN', 'Modèles avancés', 'propager les préférences dans le graphe biparti utilisateur-item', 'E⁽ᵏ⁺¹⁾ = D⁻¹ᐟ²AD⁻¹ᐟ²E⁽ᵏ⁾ ; e = Σₖ αₖe⁽ᵏ⁾.', ['graphe biparti', 'propagation', 'normalisation', 'sparsité', 'message passing'], 'neighbor'),
    ('Métriques et protocoles d’évaluation', 'Évaluation & responsabilité', 'concevoir une évaluation reproductible qui sépare qualité et artefacts', 'Precision@K = |recommandés ∩ pertinents|/K ; NDCG@K = DCG@K/IDCG@K.', ['split temporel', 'Precision@K', 'Recall@K', 'NDCG', 'couverture', 'diversité'], 'popular'),
    ('Biais, équité, explicabilité et confidentialité', 'Évaluation & responsabilité', 'identifier les effets de sélection, expliquer les résultats et protéger les personnes', 'Demographic parity gap = |P(ŷ=1|g=a)−P(ŷ=1|g=b)|, à interpréter selon le contexte.', ['biais de popularité', 'feedback loop', 'équité', 'explication', 'minimisation'], 'hybrid'),
    ('LLM, RAG et recommandation conversationnelle', 'IA générative & production', 'ancrer une conversation dans un catalogue vérifiable et traçable', 'P(i|q,C) ∝ exp(sim(embed(q), embed(i))/τ) ; le contexte C doit être récupéré avant génération.', ['retrieval', 'grounding', 'embeddings', 'citations', 'guardrails'], 'content'),
    ('Architecture industrielle et mise en production', 'IA générative & production', 'assembler ingestion, retrieval, ranking, monitoring et gouvernance', 'latence totale = t_ingestion + t_retrieval + t_ranking + t_response ; la qualité est un compromis.', ['batch/online', 'feature store', 'cache', 'monitoring', 'A/B test', 'rollback'], 'hybrid'),
]


def _code(kind):
    return ALGO_CODE[kind]


def _questions(number, title, formula):
    return [
        {'id': f'ch{number}-q1', 'prompt': f"Dans « {title} », quel objet est directement optimisé ou calculé ?", 'options': [formula, 'La couleur de l’interface', 'Le nombre de pages du cours', 'Un mot de passe'], 'correct_index': 0, 'explanation': 'La formule résume le cœur quantitatif du chapitre ; les autres réponses ne décrivent pas une opération du modèle.'},
        {'id': f'ch{number}-q2', 'prompt': 'Pourquoi conserver une baseline simple dans une expérimentation ?', 'options': ['Pour disposer d’un point de comparaison reproductible', 'Pour éviter toute mesure', 'Pour remplacer les données', 'Pour augmenter artificiellement le score'], 'correct_index': 0, 'explanation': 'Une baseline rend l’apport d’une méthode plus complexe interprétable.'},
        {'id': f'ch{number}-q3', 'prompt': 'Quelle pratique limite le risque de fuite d’information ?', 'options': ['Séparer temporellement apprentissage et test', 'Mélanger toutes les interactions avant le split', 'Utiliser le futur dans les features', 'Supprimer les métriques'], 'correct_index': 0, 'explanation': 'Un split temporel respecte l’ordre de disponibilité des données.'},
    ]


def build_chapters():
    chapters, questions = [], []
    for number, (title, stage, focus, formula, concepts, kind) in enumerate(CHAPTER_SPECS, 1):
        slug = f'ch{number:02d}-' + ''.join(c.lower() if c.isalnum() else '-' for c in title).strip('-')
        objectives = [f'Formuler et expliquer {focus}.', 'Choisir une méthode en fonction des données, du coût et de l’objectif métier.', 'Implémenter une version reproductible et interpréter ses résultats.']
        prerequisites = ['Python 3 et fonctions NumPy/pandas', 'Algèbre linéaire élémentaire et probabilités', 'Lecture d’un tableau de données et d’une métrique'] if number > 1 else ['Python 3 niveau ingénieur', 'Notions de probabilités et de machine learning']
        introduction = f"Ce chapitre situe {focus}. Un système de recommandation ne se réduit pas à une fonction de score : il dépend du catalogue, de l’exposition, du protocole d’évaluation et des décisions prises à partir du classement. L’objectif est de relier une hypothèse mathématique à une conséquence observable pour l’apprenant et pour le système."
        theory = f"On part d’un ensemble d’utilisateurs U, d’items I et d’interactions observées R. Le modèle produit un score pour les couples candidats, puis un service applique des contraintes de disponibilité, de sécurité et de diversité. Dans ce chapitre, l’hypothèse centrale est : {focus}. La formule de référence est {formula} Elle doit être calculée sur des données disponibles au moment de la recommandation, puis comparée à une baseline sur un protocole fixé avant l’expérience. Une bonne analyse discute les cas où le modèle échoue, les populations sous-observées et le coût de production."
        examples = [
            {'title': 'Exemple numérique', 'content': f"Considérons trois items et un utilisateur dont le profil contient deux signaux. On calcule le score de chaque candidat avec {formula} puis on trie uniquement les items éligibles. Un score élevé indique une affinité estimée, pas une vérité sur la préférence ni une probabilité calibrée."},
            {'title': 'Lecture d’un résultat', 'content': 'Deux recommandations de score proche doivent être analysées avec la couverture, la diversité, la nouveauté et le contexte d’exposition. Le rang est une décision, pas seulement une valeur numérique.'},
        ]
        lab = {'title': f'TP {number:02d} — {title}', 'objectives': objectives, 'data': 'Jeu synthétique fourni par l’API puis MovieLens pour la comparaison reproductible.', 'steps': ['Charger les interactions et vérifier les types.', 'Construire une baseline et la méthode du chapitre.', 'Évaluer sur un split temporel ou un protocole leave-one-out.', 'Comparer les scores, les erreurs et les limites.', 'Rédiger une conclusion qui distingue résultat et hypothèse.'], 'expected': 'Un tableau de recommandations, les métriques Precision@K/Recall@K ou RMSE selon le problème, et une interprétation argumentée.', 'questions': ['Quel signal manque dans ce protocole ?', 'Que se passe-t-il pour un nouvel utilisateur ?', 'Quel compromis de production faudrait-il documenter ?'], 'code': _code(kind)}
        exercises = [{'statement': f'Implémenter une variante contrôlée de la méthode de {title.lower()} sur cinq items.', 'correction': 'Écrire une fonction pure, fixer la graine, tester un cas vide et vérifier le classement attendu à la main.'}, {'statement': 'Proposer une expérience qui pourrait invalider votre hypothèse.', 'correction': 'Définir une métrique avant le test, un split temporel et un seuil de décision ; ne pas modifier le protocole après observation.'}]
        refs = REFERENCES[:4] + (REFERENCES[4:6] if number in (4, 5, 8) else REFERENCES[6:8] if number in (9, 10) else REFERENCES[8:10] if number > 10 else [])
        chapters.append({'id': f'chapter-{number:02d}', 'number': number, 'slug': slug, 'title': title, 'stage': stage, 'summary': f'Comprendre, implémenter et discuter {focus}.', 'objectives': objectives, 'prerequisites': prerequisites, 'introduction': introduction, 'theory': theory, 'concepts': [{'term': c, 'definition': f'Notion centrale pour {focus}, à relier aux données observées et au protocole de décision.'} for c in concepts], 'formulas': [{'name': 'Formule centrale', 'expression': formula, 'explanation': 'Les termes décrivent une affinité, une perte ou une métrique. Les normalisations et ensembles de données doivent être précisés dans le protocole.'}], 'examples': examples, 'use_cases': ['Catalogue pédagogique personnalisé', 'Médiathèque ou bibliothèque numérique', 'Recherche scientifique et exploration de corpus'], 'comparison': [{'method': 'Baseline', 'criterion': 'Interprétabilité et coût', 'reading': 'Référence obligatoire, personnalisation faible.'}, {'method': 'Méthode du chapitre', 'criterion': 'Qualité du signal', 'reading': 'Plus expressive, mais dépend davantage des données et des hypothèses.'}], 'strengths': ['Hypothèses explicites et testables', 'Implémentation prototypable avec Python', 'Résultats analysables par les étudiants'], 'limitations': ['Dépendance au signal disponible et à sa qualité', 'Biais induit par les interactions observées', 'Un score hors ligne ne suffit pas pour conclure en production'], 'python_code': _code(kind), 'lab': lab, 'exercises': exercises, 'summary_points': [f'Le modèle répond à une hypothèse sur {focus}.', 'Le protocole et la baseline font partie du résultat.', 'Les métriques doivent être complétées par une analyse des limites.'], 'references': refs, 'published': True})
        chapter_questions = _questions(number, title, formula)
        for question in chapter_questions:
            question['chapter_id'] = f'chapter-{number:02d}'
        questions.extend(chapter_questions)
    return chapters, questions


def seed_pedagogy(db):
    chapters, questions = build_chapters()
    for data in chapters:
        row = db.get(Chapter, data['id'])
        if not row:
            row = Chapter(id=data['id'])
            db.add(row)
        for key, value in data.items():
            setattr(row, key, value)
    for data in questions:
        row = db.get(QuizQuestion, data['id'])
        if not row:
            row = QuizQuestion(id=data['id'])
            db.add(row)
        for key, value in data.items():
            setattr(row, key, value)
    for index, ref in enumerate(REFERENCES):
        resource = db.get(LibraryResource, f'library-{index + 1:02d}')
        if not resource:
            resource = LibraryResource(id=f'library-{index + 1:02d}')
            db.add(resource)
        resource.title = ref['title']; resource.description = f"Ressource vérifiable pour approfondir {ref['title'].lower()} dans le parcours RecSys."; resource.category = 'Documentation et recherche'; resource.level = 'Ingénieur IA'; resource.source = ref['source']; resource.url = ref['url']
