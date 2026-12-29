import base64
import hashlib
import io
import secrets
from datetime import datetime, timedelta
from pathlib import Path

import qrcode
from flask import abort, current_app, render_template, request, send_file, session, url_for
from flask_login import current_user, login_required

from ..documents.crypto import read_file
from ..extensions import db
from ..models import Document
from . import dashboard_bp


class ShareLink(db.Model):
    __tablename__ = "share_links"

    id = db.Column(db.Integer, primary_key=True)
    token_hash = db.Column(db.String(64), unique=True, nullable=False)
    owner_id = db.Column(db.Integer, nullable=False)
    document_id = db.Column(db.Integer, nullable=False)
    filename = db.Column(db.String(255), nullable=False)  # guards against reused ids
    expires_at = db.Column(db.DateTime, nullable=False)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def shared_document(link):
    return Document.query.filter_by(id=link.document_id, owner_id=link.owner_id,
                                    filename=link.filename).first()


@dashboard_bp.route("/shared", methods=["GET", "POST"])
@login_required
def shared():
    csrf = session.setdefault("csrf", secrets.token_hex(16))
    new_link = qr = None

    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf", "").encode(), csrf.encode()):
            abort(400)

        revoke = request.form.get("revoke", type=int)
        if revoke:
            ShareLink.query.filter_by(id=revoke, owner_id=current_user.id).delete()
        else:
            doc = Document.query.filter_by(id=request.form.get("document_id", type=int),
                                           owner_id=current_user.id).first_or_404()
            hours = request.form.get("hours", type=int)
            if hours not in (1, 24, 168):
                abort(400)
            token = secrets.token_urlsafe(32)
            db.session.add(ShareLink(token_hash=digest(token), owner_id=current_user.id,
                                     document_id=doc.id, filename=doc.filename,
                                     expires_at=datetime.utcnow() + timedelta(hours=hours)))
            new_link = url_for("dashboard.open_share", token=token, _external=True)
            image = io.BytesIO()
            qrcode.make(new_link).save(image)
            qr = base64.b64encode(image.getvalue()).decode()
        db.session.commit()

    links = []
    for link in ShareLink.query.filter_by(owner_id=current_user.id).order_by(ShareLink.expires_at.desc()):
        doc = shared_document(link)
        if doc:
            links.append((link, doc, link.expires_at > datetime.utcnow()))

    documents = Document.query.filter_by(owner_id=current_user.id).all()
    return render_template("dashboard/shared.html", links=links, documents=documents,
                           csrf=csrf, new_link=new_link, qr=qr)


@dashboard_bp.route("/s/<token>")
def open_share(token):
    link = ShareLink.query.filter_by(token_hash=digest(token)).first()
    if not link or link.expires_at <= datetime.utcnow():
        abort(404)
    doc = shared_document(link)
    if not doc:
        abort(404)
    path = Path(current_app.config["UPLOAD_FOLDER"]) / doc.filename
    if not path.is_file():
        abort(404)

    response = send_file(io.BytesIO(read_file(path)), as_attachment=True,
                         download_name=doc.original_name or "document")
    response.headers["Cache-Control"] = "no-store"
    return response