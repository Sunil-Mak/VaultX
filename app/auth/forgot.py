import secrets
import smtplib
from datetime import datetime, timedelta

from flask import current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import User
from . import auth_bp
from .verify import send_code


class PasswordReset(db.Model):
    __tablename__ = "password_resets"

    email = db.Column(db.String(255), primary_key=True)
    code_hash = db.Column(db.String(255), nullable=False)
    sent_at = db.Column(db.DateTime, nullable=False)
    attempts = db.Column(db.Integer, default=0)


@auth_bp.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        row = db.session.get(PasswordReset, email)
        recent = row and datetime.utcnow() - row.sent_at < timedelta(seconds=60)

        if User.query.filter_by(email=email).first() and not recent:
            code = f"{secrets.randbelow(10**6):06d}"
            try:
                send_code(email, code)
            except (KeyError, OSError, smtplib.SMTPException):
                current_app.logger.exception("Could not send reset mail")
            else:
                row = row or PasswordReset(email=email)
                row.code_hash = generate_password_hash(code)
                row.sent_at = datetime.utcnow()
                row.attempts = 0
                db.session.add(row)
                db.session.commit()

        # same answer either way, so nobody learns which emails are registered
        session["reset_email"] = email
        flash("If that email has an account, a code is on its way.", "reset-success")
        return redirect(url_for("auth.reset"))

    return render_template("forgot.html", step="email")


@auth_bp.route("/reset", methods=["GET", "POST"])
def reset():
    email = session.get("reset_email")
    if not email:
        return redirect(url_for("auth.forgot"))

    if request.method == "POST":
        row = db.session.get(PasswordReset, email)
        user = User.query.filter_by(email=email).first()
        password = request.form.get("password", "")
        usable = (row and user and row.attempts < 5
                  and datetime.utcnow() - row.sent_at < timedelta(minutes=10))

        if len(password) < 8:
            flash("Password needs at least 8 characters.", "reset-danger")
        elif password != request.form.get("confirm", ""):
            flash("Passwords do not match.", "reset-danger")
        elif not usable or not check_password_hash(row.code_hash, request.form.get("code", "").strip()):
            if usable:
                row.attempts += 1
                db.session.commit()
            flash("Wrong or expired code.", "reset-danger")
        else:
            user.password_hash = generate_password_hash(password)
            db.session.delete(row)
            db.session.commit()
            session.pop("reset_email", None)
            flash("Password changed. Sign in now.", "success")
            return redirect(url_for("auth.login"))
        return redirect(url_for("auth.reset"))

    return render_template("forgot.html", step="code")
