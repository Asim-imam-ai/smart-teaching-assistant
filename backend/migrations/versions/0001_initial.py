"""Initial Phase 1 schema: users, institutions, courses, topics and sessions.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def uuid_pk():
    return sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False)


def created_at():
    return sa.Column("created_at", sa.DateTime(timezone=True), nullable=False)


def updated_at():
    return sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False)


def upgrade() -> None:
    op.create_table("users",
        uuid_pk(),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("password_hash", sa.String(512), nullable=False),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("platform_role", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        created_at(), updated_at(),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_table("organizations",
        uuid_pk(),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("slug", sa.String(200), nullable=False),
        sa.Column("created_by", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        created_at(), updated_at(),
    )
    op.create_index("ix_organizations_slug", "organizations", ["slug"], unique=True)
    op.create_table("organization_members",
        uuid_pk(),
        sa.Column("organization_id", sa.Uuid(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        created_at(),
        sa.UniqueConstraint("organization_id", "user_id", name="uq_organization_member"),
    )
    op.create_index("ix_organization_members_organization_id", "organization_members", ["organization_id"])
    op.create_index("ix_organization_members_user_id", "organization_members", ["user_id"])
    op.create_table("courses",
        uuid_pk(),
        sa.Column("organization_id", sa.Uuid(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("teacher_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("subject", sa.String(100), nullable=False),
        sa.Column("grade_level", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        created_at(), updated_at(),
    )
    op.create_index("ix_courses_organization_id", "courses", ["organization_id"])
    op.create_index("ix_courses_teacher_id", "courses", ["teacher_id"])
    op.create_table("enrollments",
        uuid_pk(),
        sa.Column("course_id", sa.Uuid(as_uuid=True), sa.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("student_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        created_at(),
        sa.UniqueConstraint("course_id", "student_id", name="uq_course_student"),
    )
    op.create_index("ix_enrollments_course_id", "enrollments", ["course_id"])
    op.create_index("ix_enrollments_student_id", "enrollments", ["student_id"])
    op.create_table("topic_submissions",
        uuid_pk(),
        sa.Column("owner_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("organization_id", sa.Uuid(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=True),
        sa.Column("course_id", sa.Uuid(as_uuid=True), sa.ForeignKey("courses.id"), nullable=True),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("subject", sa.String(100), nullable=False),
        sa.Column("grade_level", sa.String(20), nullable=False),
        sa.Column("topics", sa.JSON(), nullable=False),
        sa.Column("difficulty", sa.String(10), nullable=False),
        sa.Column("language", sa.String(12), nullable=False),
        sa.Column("mcq_count", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(25), nullable=False),
        created_at(), updated_at(),
    )
    op.create_index("ix_topic_submissions_owner_id", "topic_submissions", ["owner_id"])
    op.create_index("ix_topic_submissions_organization_id", "topic_submissions", ["organization_id"])
    op.create_index("ix_topic_submissions_course_id", "topic_submissions", ["course_id"])
    op.create_table("auth_sessions",
        uuid_pk(),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("refresh_token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("csrf_token_hash", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        created_at(),
    )
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"])
    op.create_table("audit_events",
        uuid_pk(),
        sa.Column("actor_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("organization_id", sa.Uuid(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=True),
        sa.Column("event_type", sa.String(100), nullable=False),
        sa.Column("resource_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        created_at(),
    )
    op.create_index("ix_audit_events_event_type", "audit_events", ["event_type"])


def downgrade() -> None:
    for table in (
        "audit_events", "auth_sessions", "topic_submissions", "enrollments",
        "courses", "organization_members", "organizations", "users",
    ):
        op.drop_table(table)
