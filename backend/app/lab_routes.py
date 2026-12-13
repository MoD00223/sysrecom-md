from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field

from .lab import run_experiment


class Experiment(BaseModel):
    algorithm: str
    user_id: str = 'u1'
    interactions: list[dict] = Field(min_length=1, max_length=10000)
    item_texts: list[str] = Field(min_length=1, max_length=2000)
    k: int = Field(default=5, ge=1, le=50)
    factors: int = Field(default=8, ge=2, le=64)
    epochs: int = Field(default=20, ge=1, le=200)
    alpha: float = Field(default=.5, ge=0, le=1)


def install_lab(app, current_user):
    @app.get('/lab/algorithms')
    def algorithms(user=Depends(current_user)):
        return {'algorithms': [
            {'id': 'popularity', 'name': 'Popularity-based recommendation'}, {'id': 'content', 'name': 'Content-Based Filtering'},
            {'id': 'user-cf', 'name': 'User-Based Collaborative Filtering'}, {'id': 'item-cf', 'name': 'Item-Based Collaborative Filtering'},
            {'id': 'matrix-factorization', 'name': 'Matrix Factorization'}, {'id': 'neural-cf', 'name': 'Neural Collaborative Filtering'}, {'id': 'hybrid', 'name': 'Hybrid Recommendation'}]}

    @app.get('/lab/datasets')
    def datasets(user=Depends(current_user)):
        return {'datasets': [
            {'id': 'synthetic', 'name': 'Synthétique pédagogique', 'source': 'Généré localement', 'license': 'Domaine pédagogique'},
            {'id': 'movielens', 'name': 'MovieLens', 'source': 'https://grouplens.org/datasets/movielens/', 'license': 'Voir les conditions GroupLens'},
            {'id': 'book-crossing', 'name': 'Book-Crossing', 'source': 'https://www2.informatik.uni-freiburg.de/~cziegler/BX/', 'license': 'Voir la licence de distribution'},
            {'id': 'amazon-reviews', 'name': 'Amazon Reviews', 'source': 'https://cseweb.ucsd.edu/~jmcauley/datasets.html', 'license': 'Voir les conditions du jeu choisi'}]}

    @app.post('/lab/experiment')
    def experiment(data: Experiment, user=Depends(current_user)):
        if len(data.item_texts) > 2000:
            raise HTTPException(422, 'Trop d’items pour une expérimentation interactive')
        try:
            return run_experiment(data.algorithm, data.interactions, data.item_texts, data.user_id, data.k, data.factors, data.epochs, data.alpha)
        except ValueError as error:
            raise HTTPException(422, str(error))
