import secrets

from flask import abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from . import dashboard_bp
from .share import ShareLink


@dashboard_bp.route("/security", methods=["GET", "POST"])
@login_required
def security():
    csrf = session.setdefault("csrf", secrets.token_hex(16))

    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf", "").encode(), csrf.encode()):
            abort(400)

        if request.form.get("action") == "revoke_all":
            ShareLink.query.filter_by(owner_id=current_user.id).delete()
            db.session.commit()
            flash("All share links revoked.", "security-success")
        else:
            current = request.form.get("current", "")
            new = request.form.get("new", "")
            if not check_password_hash(current_user.password_hash, current):
                flash("Current password is wrong.", "security-danger")
            elif len(new) < 8:
                flash("New password needs at least 8 characters.", "security-danger")
            elif new != request.form.get("confirm", ""):
                flash("New passwords do not match.", "security-danger")
            else:
                current_user.password_hash = generate_password_hash(new)
                db.session.commit()
                flash("Password changed.", "security-success")
        return redirect(url_for("dashboard.security"))

    links = ShareLink.query.filter_by(owner_id=current_user.id).count()
    return render_template("dashboard/security.html", csrf=csrf, links=links)