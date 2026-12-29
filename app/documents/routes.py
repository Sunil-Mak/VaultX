import io
import json
import os
from uuid import uuid4

from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from app.ai.analyzer import analyze_document

from ..extensions import db
from ..models import Document
from . import documents_bp
from .crypto import cipher, encrypt_file, read_file
from .ocr import extract_text
from .utils import allowed_file


@documents_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload():

    if request.method == "POST":
        if "document" not in request.files:

            flash("Select file.", "danger")
            return redirect(request.url)

        file = request.files["document"]

        if file.filename == "":

            flash("Select file.", "danger")
            return redirect(request.url)

        if not file.filename:
            flash("No filename provided.", "danger")
            return redirect(request.url)

        if not allowed_file(file.filename):

            flash("Unsupported file type.", "danger")
            return redirect(request.url)

        original_name = secure_filename(file.filename)

        unique_name = f"{uuid4().hex}_{original_name}"

        upload_path = os.path.join(
            current_app.config["UPLOAD_FOLDER"],
            unique_name
        )

        os.makedirs(
            current_app.config["UPLOAD_FOLDER"],
            exist_ok=True
        )

        cipher()  # stop before saving anything if key is missing
        file.save(upload_path)
        
        try:
            text = extract_text(upload_path)
            analysis = analyze_document(text)
            file_size = os.path.getsize(upload_path)
            encrypt_file(upload_path)
        except Exception:
            os.remove(upload_path)  # never leave a plain file behind
            raise
        document = Document(
            filename=unique_name, # type: ignore
            original_name=original_name,# type: ignore
            category=analysis["category"], # type: ignore
            file_size=file_size,# type: ignore
            owner_id=current_user.id,# type: ignore
            extracted_text=text,# type: ignore
            is_encrypted=True,# type: ignore
            ai_summary=analysis["summary"],# type: ignore
            ai_category=analysis["category"],# type: ignore
            ai_confidence=analysis["confidence"],# type: ignore
            ai_analysis=json.dumps(analysis, indent=2)# type: ignore
)           
            
            

        db.session.add(document)

        db.session.commit()
        
        flash("Document uploaded successfully.", "success")
        return redirect(url_for("dashboard.dashboard"))

    return render_template("dashboard/upload.html")

@documents_bp.route("/download/<int:document_id>")
@login_required
def download(document_id):
    
    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()
    

    path = os.path.join(current_app.config["UPLOAD_FOLDER"], document.filename)
    if not os.path.isfile(path):
        abort(404)

    return send_file(
        io.BytesIO(read_file(path)),
        as_attachment=True,
        download_name=document.original_name or "document",
    )

@documents_bp.route("/delete/<int:document_id>", methods=["POST"])
@login_required
def delete(document_id):
    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()

    file_path = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        document.filename
    )

    if os.path.exists(file_path):
        os.remove(file_path)

    db.session.delete(document)
    db.session.commit()

    flash("Document deleted.", "success")
    return redirect(url_for("dashboard.dashboard"))    

@documents_bp.route("/edit/<int:document_id>", methods=["GET", "POST"])
@login_required
def edit(document_id):
    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()

    if request.method == "POST":
        document.original_name = request.form.get("name")
        document.category = request.form.get("category")

        db.session.commit()

        flash("Document updated successfully.", "success")
        return redirect(url_for("dashboard.dashboard"))

    return render_template(
        "dashboard/edit_document.html",
        document=document
    )
@documents_bp.route("/<int:document_id>")
@login_required
def view(document_id):
    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()

    return render_template(
        "dashboard/document_detail.html",
        document=document
    )