import os
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


def now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password_hash: Mapped[str] = mapped_column(String)
    interests: Mapped[list] = mapped_column(JSON, default=list)
    role: Mapped[str] = mapped_column(String, default='learner', server_default='learner')


class Course(Base):
    __tablename__ = 'courses'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    archived: Mapped[bool] = mapped_column(default=False, server_default='false')


class AuthSession(Base):
    __tablename__ = 'auth_sessions'
    token_hash: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Resource(Base):
    __tablename__ = 'resources'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    topic: Mapped[str] = mapped_column(String)
    level: Mapped[str] = mapped_column(String)
    kind: Mapped[str] = mapped_column(String)
    duration: Mapped[float] = mapped_column(Float, default=0)
    url: Mapped[str] = mapped_column(String)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    course_id: Mapped[str | None] = mapped_column(ForeignKey('courses.id'))
    object_key: Mapped[str | None] = mapped_column(String)
    archived: Mapped[bool] = mapped_column(default=False, server_default='false')


class LearningSession(Base):
    __tablename__ = 'learning_sessions'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    resource_id: Mapped[str] = mapped_column(ForeignKey('resources.id'))
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=now)


class Event(Base):
    __tablename__ = 'interaction_events'
    event_id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    resource_id: Mapped[str] = mapped_column(ForeignKey('resources.id'), index=True)
    session_id: Mapped[str] = mapped_column(ForeignKey('learning_sessions.id'))
    sequence: Mapped[int]
    event_type: Mapped[str] = mapped_column(String)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    position_seconds: Mapped[float] = mapped_column(Float)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)


class Feedback(Base):
    __tablename__ = 'feedback'
    __table_args__ = (UniqueConstraint('user_id', 'resource_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'))
    resource_id: Mapped[str] = mapped_column(ForeignKey('resources.id'))
    useful: Mapped[bool | None]
    favorite: Mapped[bool] = mapped_column(default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class IngestionRecord(Base):
    __tablename__ = 'ingestion_records'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    accepted: Mapped[int]
    duplicate: Mapped[int]
    rejected: Mapped[int]


class DataPolicy(Base):
    __tablename__ = 'data_policy'
    id: Mapped[int] = mapped_column(primary_key=True)
    retention_days: Mapped[int] = mapped_column(default=90)
    enabled: Mapped[bool] = mapped_column(default=False)
    pseudonym_key: Mapped[str] = mapped_column(String)


class Chapter(Base):
    __tablename__ = 'chapters'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    number: Mapped[int] = mapped_column(Integer, unique=True)
    slug: Mapped[str] = mapped_column(String, unique=True)
    title: Mapped[str] = mapped_column(String)
    stage: Mapped[str] = mapped_column(String)
    summary: Mapped[str] = mapped_column(Text)
    objectives: Mapped[list] = mapped_column(JSON, default=list)
    prerequisites: Mapped[list] = mapped_column(JSON, default=list)
    introduction: Mapped[str] = mapped_column(Text)
    theory: Mapped[str] = mapped_column(Text)
    concepts: Mapped[list] = mapped_column(JSON, default=list)
    formulas: Mapped[list] = mapped_column(JSON, default=list)
    examples: Mapped[list] = mapped_column(JSON, default=list)
    use_cases: Mapped[list] = mapped_column(JSON, default=list)
    comparison: Mapped[list] = mapped_column(JSON, default=list)
    strengths: Mapped[list] = mapped_column(JSON, default=list)
    limitations: Mapped[list] = mapped_column(JSON, default=list)
    python_code: Mapped[str] = mapped_column(Text)
    lab: Mapped[dict] = mapped_column(JSON, default=dict)
    exercises: Mapped[list] = mapped_column(JSON, default=list)
    summary_points: Mapped[list] = mapped_column(JSON, default=list)
    references: Mapped[list] = mapped_column(JSON, default=list)
    published: Mapped[bool] = mapped_column(Boolean, default=True, server_default='true')


class QuizQuestion(Base):
    __tablename__ = 'quiz_questions'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    chapter_id: Mapped[str] = mapped_column(ForeignKey('chapters.id'), index=True)
    prompt: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON, default=list)
    correct_index: Mapped[int] = mapped_column(Integer)
    explanation: Mapped[str] = mapped_column(Text)


class ChapterProgress(Base):
    __tablename__ = 'chapter_progress'
    __table_args__ = (UniqueConstraint('user_id', 'chapter_id'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    chapter_id: Mapped[str] = mapped_column(ForeignKey('chapters.id'), index=True)
    percent: Mapped[int] = mapped_column(Integer, default=0)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    last_section: Mapped[str] = mapped_column(String, default='introduction')
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class QuizAttempt(Base):
    __tablename__ = 'quiz_attempts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    chapter_id: Mapped[str] = mapped_column(ForeignKey('chapters.id'), index=True)
    score: Mapped[int] = mapped_column(Integer)
    max_score: Mapped[int] = mapped_column(Integer)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class LibraryResource(Base):
    __tablename__ = 'library_resources'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String)
    level: Mapped[str] = mapped_column(String)
    source: Mapped[str] = mapped_column(String)
    url: Mapped[str] = mapped_column(String)
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey('chapters.id'), nullable=True)


def database(url=None):
    url = url or os.getenv('DATABASE_URL', 'sqlite:///./learning.db')
    kwargs = {'connect_args': {'check_same_thread': False}} if url.startswith('sqlite') else {}
    engine = create_engine(url, **kwargs)
    return engine, sessionmaker(engine, expire_on_commit=False)
