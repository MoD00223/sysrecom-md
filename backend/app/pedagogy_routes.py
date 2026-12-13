from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select

from .db import Chapter, ChapterProgress, LibraryResource, QuizAttempt, QuizQuestion


class ProgressInput(BaseModel):
    percent: int = Field(ge=0, le=100)
    last_section: str = Field(min_length=1, max_length=80)


class QuizInput(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)


def chapter_summary(chapter, progress=None):
    return {'id': chapter.id, 'number': chapter.number, 'slug': chapter.slug, 'title': chapter.title, 'stage': chapter.stage, 'summary': chapter.summary, 'objectives': chapter.objectives, 'progress': {'percent': progress.percent if progress else 0, 'completed': progress.completed if progress else False, 'last_section': progress.last_section if progress else 'introduction'}}


def install_pedagogy(app, db_session, current_user):
    @app.get('/learning/chapters')
    def chapters(user=Depends(current_user), db=Depends(db_session)):
        progress = {row.chapter_id: row for row in db.scalars(select(ChapterProgress).where(ChapterProgress.user_id == user.id))}
        return [chapter_summary(row, progress.get(row.id)) for row in db.scalars(select(Chapter).where(Chapter.published.is_(True)).order_by(Chapter.number))]

    @app.get('/learning/chapters/{slug}')
    def chapter(slug: str, user=Depends(current_user), db=Depends(db_session)):
        row = db.scalar(select(Chapter).where(Chapter.slug == slug, Chapter.published.is_(True)))
        if not row:
            raise HTTPException(404, 'Chapitre introuvable')
        progress = db.scalar(select(ChapterProgress).where(ChapterProgress.user_id == user.id, ChapterProgress.chapter_id == row.id))
        questions = list(db.scalars(select(QuizQuestion).where(QuizQuestion.chapter_id == row.id).order_by(QuizQuestion.id)))
        data = {key: getattr(row, key) for key in ('id', 'number', 'slug', 'title', 'stage', 'summary', 'objectives', 'prerequisites', 'introduction', 'theory', 'concepts', 'formulas', 'examples', 'use_cases', 'comparison', 'strengths', 'limitations', 'python_code', 'lab', 'exercises', 'summary_points', 'references')}
        data['progress'] = {'percent': progress.percent if progress else 0, 'completed': progress.completed if progress else False, 'last_section': progress.last_section if progress else 'introduction'}
        data['quiz'] = [{'id': q.id, 'prompt': q.prompt, 'options': q.options} for q in questions]
        return data

    @app.put('/learning/chapters/{chapter_id}/progress')
    def save_progress(chapter_id: str, data: ProgressInput, user=Depends(current_user), db=Depends(db_session)):
        if not db.get(Chapter, chapter_id):
            raise HTTPException(404, 'Chapitre introuvable')
        row = db.scalar(select(ChapterProgress).where(ChapterProgress.user_id == user.id, ChapterProgress.chapter_id == chapter_id))
        if not row:
            row = ChapterProgress(user_id=user.id, chapter_id=chapter_id)
            db.add(row)
        row.percent = max(row.percent, data.percent); row.last_section = data.last_section; row.completed = row.percent >= 100; row.updated_at = datetime.now(timezone.utc)
        db.commit()
        return {'percent': row.percent, 'completed': row.completed, 'last_section': row.last_section}

    @app.post('/learning/chapters/{chapter_id}/quiz')
    def submit_quiz(chapter_id: str, data: QuizInput, user=Depends(current_user), db=Depends(db_session)):
        if not db.get(Chapter, chapter_id):
            raise HTTPException(404, 'Chapitre introuvable')
        questions = list(db.scalars(select(QuizQuestion).where(QuizQuestion.chapter_id == chapter_id).order_by(QuizQuestion.id)))
        answers = {key: value for key, value in data.answers.items() if isinstance(value, int) and 0 <= value <= 20}
        score = sum(answers.get(q.id) == q.correct_index for q in questions)
        attempt = QuizAttempt(user_id=user.id, chapter_id=chapter_id, score=score, max_score=len(questions), answers=answers)
        db.add(attempt)
        progress = db.scalar(select(ChapterProgress).where(ChapterProgress.user_id == user.id, ChapterProgress.chapter_id == chapter_id))
        if not progress:
            progress = ChapterProgress(user_id=user.id, chapter_id=chapter_id)
            db.add(progress)
        progress.percent = max(progress.percent or 0, 100 if score == len(questions) else 90); progress.completed = score == len(questions); progress.last_section = 'quiz'; progress.updated_at = datetime.now(timezone.utc)
        db.commit()
        return {'score': score, 'max_score': len(questions), 'percent': round(score / len(questions) * 100) if questions else 0, 'corrections': [{'id': q.id, 'correct_index': q.correct_index, 'explanation': q.explanation, 'selected_index': answers.get(q.id)} for q in questions]}

    @app.get('/learning/progress')
    def progress(user=Depends(current_user), db=Depends(db_session)):
        rows = list(db.scalars(select(ChapterProgress).where(ChapterProgress.user_id == user.id)))
        attempts = list(db.scalars(select(QuizAttempt).where(QuizAttempt.user_id == user.id).order_by(QuizAttempt.completed_at.desc())))
        total = len(list(db.scalars(select(Chapter).where(Chapter.published.is_(True)))))
        return {'chapters_total': total, 'chapters_completed': sum(row.completed for row in rows), 'average_percent': round(sum(row.percent for row in rows) / total) if total else 0, 'chapter_progress': [{'chapter_id': row.chapter_id, 'percent': row.percent, 'completed': row.completed, 'last_section': row.last_section} for row in rows], 'quiz_history': [{'chapter_id': row.chapter_id, 'score': row.score, 'max_score': row.max_score, 'completed_at': row.completed_at} for row in attempts[:20]]}

    @app.get('/learning/library')
    def library(category: str = Query('', max_length=80), user=Depends(current_user), db=Depends(db_session)):
        query = select(LibraryResource).order_by(LibraryResource.category, LibraryResource.title)
        if category:
            query = query.where(LibraryResource.category == category)
        return [{key: getattr(row, key) for key in ('id', 'title', 'description', 'category', 'level', 'source', 'url', 'chapter_id')} for row in db.scalars(query)]
