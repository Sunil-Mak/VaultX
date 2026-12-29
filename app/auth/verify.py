import os
import secrets
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage

from disposable_email_domains import blocklist
from email_validator import EmailNotValidError, validate_email
from flask import current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import User
from . import auth_bp


class PendingSignup(db.Model):
    """Sign-ups waiting for email code. Real account is created only after it."""
    __tablename__ = "pending_signups"

    email = db.Column(db.String(255), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    code_hash = db.Column(db.String(255), nullable=False)
    sent_at = db.Column(db.DateTime, nullable=False)
    attempts = db.Column(db.Integer, default=0)


def email_problem(email):
    try:
        domain = validate_email(email, check_deliverability=True).ascii_domain.lower()
    except EmailNotValidError:
        return "Enter a real email address."
    parts = domain.split(".")
    if any(".".join(parts[i:]) in blocklist for i in range(len(parts) - 1)):
        return "Temporary email addresses are not allowed."
    return None


def send_code(email, code):
    msg = EmailMessage()
    msg["Subject"] = "Your VaultX verification code"
    msg["From"] = os.environ["MAIL_USERNAME"]
    msg["To"] = email
    msg.set_content(f"Your VaultX code is {code}. It expires in 10 minutes.")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
        smtp.login(os.environ["MAIL_USERNAME"], os.environ["MAIL_PASSWORD"])
        smtp.send_message(msg)


def back(message, endpoint="auth.register"):
    flash(message, "danger")
    return redirect(url_for(endpoint))


def start_signup(name, email, password):
    problem = email_problem(email)
    if problem:
        return back(problem)
    if len(password) < 8:
        return back("Password must be at least 8 characters.")

    pending = db.session.get(PendingSignup, email)
    if pending and datetime.utcnow() - pending.sent_at < timedelta(seconds=60):
        return back("Code already sent. Wait 1 minute to request another.")

    code = f"{secrets.randbelow(10**6):06d}"
    try:
        send_code(email, code)
    except (KeyError, OSError, smtplib.SMTPException):
        current_app.logger.exception("Could not send verification mail")
        return back("Could not send code. Try again later.")

    pending = pending or PendingSignup(email=email)
    pending.name = name[:100]
    pending.password_hash = generate_password_hash(password)
    pending.code_hash = generate_password_hash(code)
    pending.sent_at = datetime.utcnow()
    pending.attempts = 0
    db.session.add(pending)
    db.session.commit()

    session["pending_email"] = email
    return redirect(url_for("auth.verify"))


@auth_bp.route("/verify", methods=["GET", "POST"])
def verify():
    pending = db.session.get(PendingSignup, session.get("pending_email", ""))
    if not pending:
        return back("Start registration again.")

    if request.method == "POST":
        expired = datetime.utcnow() - pending.sent_at > timedelta(minutes=10)
        if expired or pending.attempts >= 5:
            return back("Code expired. Register again to get a new one.")

        if not check_password_hash(pending.code_hash, request.form.get("code", "").strip()):
            pending.attempts += 1
            db.session.commit()
            return back("Wrong code.", "auth.verify")

        if not User.query.filter_by(email=pending.email).first():
            db.session.add(User(name=pending.name, email=pending.email,
                                password_hash=pending.password_hash,
                                created_at=datetime.utcnow()))
        db.session.delete(pending)
        db.session.commit()
        session.pop("pending_email", None)
        flash("Email verified. Sign in now.", "success")
        return redirect(url_for("auth.login"))

    return render_template("verify.html", email=pending.email)