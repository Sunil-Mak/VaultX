from datetime import datetime, timedelta

from flask_login import current_user

from ..models import Document
from . import dashboard_bp


@dashboard_bp.app_context_processor
def notifications():
    if not current_user.is_authenticated:
        return {}

    recent = (
        Document.query
        .filter_by(owner_id=current_user.id)
        .order_by(Document.uploaded_at.desc())
        .limit(5)
        .all()
    )
    week_ago = datetime.utcnow() - timedelta(days=7)
    new_count = sum(1 for d in recent if d.uploaded_at and d.uploaded_at > week_ago)

    return {"notifications": recent, "new_count": new_count}

@dashboard_bp.app_template_filter("ist")
def ist(value, fmt="%d %b %Y, %I:%M %p"):
    """Database keeps UTC; show India time."""
    return (value + timedelta(hours=5, minutes=30)).strftime(fmt) if value else ""
