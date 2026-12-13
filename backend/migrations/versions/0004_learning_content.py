from alembic import op
import sqlalchemy as sa

revision = '0004'
down_revision = '0003'
branch_labels = depends_on = None


def upgrade():
    op.create_table('chapters',
        sa.Column('id', sa.String(), primary_key=True), sa.Column('number', sa.Integer(), nullable=False, unique=True),
        sa.Column('slug', sa.String(), nullable=False, unique=True), sa.Column('title', sa.String(), nullable=False),
        sa.Column('stage', sa.String(), nullable=False), sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('objectives', sa.JSON(), nullable=False), sa.Column('prerequisites', sa.JSON(), nullable=False),
        sa.Column('introduction', sa.Text(), nullable=False), sa.Column('theory', sa.Text(), nullable=False),
        sa.Column('concepts', sa.JSON(), nullable=False), sa.Column('formulas', sa.JSON(), nullable=False),
        sa.Column('examples', sa.JSON(), nullable=False), sa.Column('use_cases', sa.JSON(), nullable=False),
        sa.Column('comparison', sa.JSON(), nullable=False), sa.Column('strengths', sa.JSON(), nullable=False),
        sa.Column('limitations', sa.JSON(), nullable=False), sa.Column('python_code', sa.Text(), nullable=False),
        sa.Column('lab', sa.JSON(), nullable=False), sa.Column('exercises', sa.JSON(), nullable=False),
        sa.Column('summary_points', sa.JSON(), nullable=False), sa.Column('references', sa.JSON(), nullable=False),
        sa.Column('published', sa.Boolean(), nullable=False, server_default=sa.true()))
    op.create_table('quiz_questions', sa.Column('id', sa.String(), primary_key=True), sa.Column('chapter_id', sa.String(), sa.ForeignKey('chapters.id'), nullable=False), sa.Column('prompt', sa.Text(), nullable=False), sa.Column('options', sa.JSON(), nullable=False), sa.Column('correct_index', sa.Integer(), nullable=False), sa.Column('explanation', sa.Text(), nullable=False))
    op.create_index('ix_quiz_questions_chapter_id', 'quiz_questions', ['chapter_id'])
    op.create_table('chapter_progress', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('user_id', sa.String(), sa.ForeignKey('users.id'), nullable=False), sa.Column('chapter_id', sa.String(), sa.ForeignKey('chapters.id'), nullable=False), sa.Column('percent', sa.Integer(), nullable=False, server_default='0'), sa.Column('completed', sa.Boolean(), nullable=False, server_default=sa.false()), sa.Column('last_section', sa.String(), nullable=False, server_default='introduction'), sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.current_timestamp()), sa.UniqueConstraint('user_id', 'chapter_id'))
    op.create_index('ix_chapter_progress_user_id', 'chapter_progress', ['user_id'])
    op.create_index('ix_chapter_progress_chapter_id', 'chapter_progress', ['chapter_id'])
    op.create_table('quiz_attempts', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('user_id', sa.String(), sa.ForeignKey('users.id'), nullable=False), sa.Column('chapter_id', sa.String(), sa.ForeignKey('chapters.id'), nullable=False), sa.Column('score', sa.Integer(), nullable=False), sa.Column('max_score', sa.Integer(), nullable=False), sa.Column('answers', sa.JSON(), nullable=False), sa.Column('completed_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.current_timestamp()))
    op.create_index('ix_quiz_attempts_user_id', 'quiz_attempts', ['user_id'])
    op.create_index('ix_quiz_attempts_chapter_id', 'quiz_attempts', ['chapter_id'])
    op.create_table('library_resources', sa.Column('id', sa.String(), primary_key=True), sa.Column('title', sa.String(), nullable=False), sa.Column('description', sa.Text(), nullable=False), sa.Column('category', sa.String(), nullable=False), sa.Column('level', sa.String(), nullable=False), sa.Column('source', sa.String(), nullable=False), sa.Column('url', sa.String(), nullable=False), sa.Column('chapter_id', sa.String(), sa.ForeignKey('chapters.id'), nullable=True))


def downgrade():
    raise RuntimeError('Downgrade destructif non pris en charge')
