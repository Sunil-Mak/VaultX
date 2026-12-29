import secrets
import uuid
from pathlib import Path

from flask import abort, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from ..extensions import db
from . import dashboard_bp

MAX_AVATAR = 2 * 1024 * 1024  # 2 MB


def image_type(data):
    """Check real file content, not the name."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


@dashboard_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    token = session.setdefault("csrf", secrets.token_hex(16))

    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf", "").encode(), token.encode()):
            abort(400)

        name = request.form.get("name", "").strip()
        if not 1 <= len(name) <= 100:
            flash("Name must be 1 to 100 characters.", "profile-danger")
            return redirect(url_for("dashboard.profile"))

        old = None
        photo = request.files.get("photo")
        if photo and photo.filename:
            data = photo.read(MAX_AVATAR + 1)
            ext = image_type(data)
            if not ext or len(data) > MAX_AVATAR:
                flash("Use a PNG, JPG or WEBP image under 2 MB.", "profile-danger")
                return redirect(url_for("dashboard.profile"))

            folder = Path(__file__).resolve().parent.parent / "static" / "avatars"
            folder.mkdir(parents=True, exist_ok=True)
            filename = f"{uuid.uuid4().hex}.{ext}"
            (folder / filename).write_bytes(data)
            old = current_user.profile_image
            current_user.profile_image = filename

        current_user.name = name
        db.session.commit()

        if old and old != "default-avatar.png":
            (Path(__file__).resolve().parent.parent / "static" / "avatars" / old).unlink(missing_ok=True)

        flash("Profile updated.", "profile-success")
        return redirect(url_for("dashboard.profile"))

    return render_template("dashboard/profile.html", csrf=token)


@dashboard_bp.app_context_processor
def avatar():
    image = current_user.profile_image if current_user.is_authenticated else None
    if image and image != "default-avatar.png":
        return {"avatar_url": url_for("static", filename="avatars/" + image)}
    return {"avatar_url": url_for("static", filename="images/default-avatar.png")}
