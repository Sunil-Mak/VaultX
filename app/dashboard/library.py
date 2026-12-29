from flask import render_template, request
from flask_login import current_user, login_required

from ..models import Document
from . import dashboard_bp


@dashboard_bp.route("/library")
@login_required
def library():
    docs = (Document.query.filter_by(owner_id=current_user.id)
            .order_by(Document.uploaded_at.desc()).all())
    categories = {}
    for d in docs:
        name = d.category or "Other"
        categories[name] = categories.get(name, 0) + 1

    cat = request.args.get("cat", "")
    q = request.args.get("find", "").strip().lower()
    shown = [d for d in docs
             if (not cat or (d.category or "Other") == cat)
             and (not q or q in f"{d.original_name} {d.extracted_text or ''}".lower())]
    wanted = request.args.get("id", type=int)
    selected = next((d for d in shown if d.id == wanted), shown[0] if shown else None)

    return render_template("dashboard/library.html", docs=shown, total=len(docs),
                           categories=categories, cat=cat, find=q, selected=selected)
