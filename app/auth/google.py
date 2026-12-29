import os
import secrets
from datetime import datetime

from authlib.integrations.base_client import OAuthError
from authlib.integrations.flask_client import OAuth
from flask import flash, redirect, url_for
from flask_login import login_user
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User
from . import auth_bp

oauth = OAuth()


@auth_bp.record_once
def setup(state):
    oauth.init_app(state.app)
    oauth.register(
        name="google",
        client_id=os.environ.get("GOOGLE_CLIENT_ID"),
        client_secret=os.environ.get("GOOGLE_CLIENT_SECRET"),
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


@auth_bp.route("/login/google")
def google_login():
    return oauth.google.authorize_redirect(url_for("auth.google_callback", _external=True))


@auth_bp.route("/login/google/callback")
def google_callback():
    try:
        info = oauth.google.authorize_access_token().get("userinfo")
    except OAuthError:
        info = None

    if not info or not info.get("email_verified"):
        flash("Google sign-in failed. Try again.", "danger")
        return redirect(url_for("auth.login"))

    email = info["email"].strip().lower()
    user = User.query.filter_by(email=email).first()

    if user is None:
        user = User(name=(info.get("name") or email.split("@")[0])[:100],
                    email=email, created_at=datetime.utcnow())
        db.session.add(user)

    # Register form never verified emails, so someone else could have set this
    # account's password. Google proved ownership: retire the old password.
    user.password_hash = generate_password_hash(secrets.token_urlsafe(32))
    user.last_login = datetime.utcnow()
    db.session.commit()

    login_user(user)
    return redirect(url_for("dashboard.dashboard"))