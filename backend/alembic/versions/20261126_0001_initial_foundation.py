"""Initial authentication and reporting foundation.

Revision ID: 20261126_0001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20261126_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    role = sa.Enum("PUBLIC", "CONTRIBUTOR", "VERIFIER", "MUNICIPAL_ADMIN", "SYSTEM_ADMIN", name="user_role")
    report_status = sa.Enum("PENDING", "UNDER_REVIEW", "VERIFIED", "RESOLVED", "REJECTED", "DUPLICATE", "NEEDS_MORE_INFORMATION", name="report_status")
    role.create(op.get_bind(), checkfirst=True); report_status.create(op.get_bind(), checkfirst=True)
    op.create_table("users", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("email", sa.String(320), nullable=False, unique=True), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()), sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_users_email", "users", ["email"])
    op.create_table("user_roles", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("role", role, nullable=False)); op.create_index("ix_user_roles_user_id", "user_roles", ["user_id"])
    op.create_table("mobility_profiles", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True), sa.Column("profile_type", sa.String(64), nullable=False), sa.Column("preferences", sa.JSON(), nullable=False))
    op.create_table("barrier_reports", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("reporter_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False), sa.Column("category", sa.String(64), nullable=False), sa.Column("description", sa.Text()), sa.Column("status", report_status, nullable=False), sa.Column("latitude", sa.Float(), nullable=False), sa.Column("longitude", sa.Float(), nullable=False), sa.Column("provenance", sa.JSON(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)); op.create_index("ix_barrier_reports_reporter_id", "barrier_reports", ["reporter_id"]); op.create_index("ix_barrier_reports_status", "barrier_reports", ["status"])
    op.create_table("audit_logs", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("actor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL")), sa.Column("action", sa.String(128), nullable=False), sa.Column("entity_type", sa.String(64), nullable=False), sa.Column("entity_id", sa.String(64), nullable=False), sa.Column("metadata", sa.JSON(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))


def downgrade() -> None:
    op.drop_table("audit_logs"); op.drop_table("barrier_reports"); op.drop_table("mobility_profiles"); op.drop_table("user_roles"); op.drop_table("users"); op.execute("DROP TYPE IF EXISTS report_status"); op.execute("DROP TYPE IF EXISTS user_role")
