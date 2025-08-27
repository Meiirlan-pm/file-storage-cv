from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    role_enum = postgresql.ENUM('USER','MANAGER','ADMIN', name='roleenum')
    role_enum.create(op.get_bind(), checkfirst=True)

    visibility_enum = postgresql.ENUM('PRIVATE','DEPARTMENT','PUBLIC', name='visibilityenum')
    visibility_enum.create(op.get_bind(), checkfirst=True)

    op.create_table('departments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=100), nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    op.create_table('users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('USER','MANAGER','ADMIN', name='roleenum'), nullable=False, server_default='USER'),
        sa.Column('department_id', sa.Integer(), sa.ForeignKey('departments.id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    op.create_table('files',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('orig_name', sa.String(length=512), nullable=False),
        sa.Column('mime', sa.String(length=100), nullable=False),
        sa.Column('size', sa.BigInteger(), nullable=False),
        sa.Column('s3_key', sa.String(length=1024), nullable=False, unique=True),
        sa.Column('visibility', sa.Enum('PRIVATE','DEPARTMENT','PUBLIC', name='visibilityenum'), nullable=False),
        sa.Column('owner_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('department_id', sa.Integer(), sa.ForeignKey('departments.id', ondelete='SET NULL'), nullable=True),
        sa.Column('downloads', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('meta', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

def downgrade():
    op.drop_table('files')
    op.drop_table('users')
    op.drop_table('departments')
    op.execute("DROP TYPE IF EXISTS visibilityenum")
    op.execute("DROP TYPE IF EXISTS roleenum")
