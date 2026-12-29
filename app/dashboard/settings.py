import secrets
from pathlib import Path

from flask import abort, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, logout_user

from ..extensions import db
from ..models import Document, User
from . import dashboard_bp
from .share import ShareLink

AVATARS = Path(__file__).resolve().parent.parent / "static" / "avatars"


@dashboard_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    csrf = session.setdefault("csrf", secrets.token_hex(16))

    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf", "").encode(), csrf.encode()):
            abort(400)
        if request.form.get("email", "").strip().lower() != current_user.email.lower():
            flash("Email does not match. Nothing deleted.", "settings-danger")
            return redirect(url_for("dashboard.settings"))

        user = db.session.get(User, current_user.id)
        docs = Document.query.filter_by(owner_id=user.id).all()
        files = [Path(current_app.config["UPLOAD_FOLDER"]) / d.filename for d in docs]
        if user.profile_image and user.profile_image != "default-avatar.png":
            files.append(AVATARS / user.profile_image)

        ShareLink.query.filter_by(owner_id=user.id).delete()
        for doc in docs:
            db.session.delete(doc)
        db.session.flush()
        logout_user()
        db.session.delete(user)
        db.session.commit()
        for path in files:  # only after database change succeeded
            path.unlink(missing_ok=True)
        session.clear()
        return redirect("/")

    return render_template("dashboard/settings.html", csrf=csrf)
