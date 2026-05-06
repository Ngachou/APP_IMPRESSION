from flask import Flask, render_template, request
import os
from PyPDF2 import PdfReader
from docx import Document

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


def count_pdf_pages(filepath):
    reader = PdfReader(filepath)
    return len(reader.pages)


def count_docx_pages(filepath):
    # Approximation simple
    doc = Document(filepath)
    total_words = 0

    for para in doc.paragraphs:
        total_words += len(para.text.split())

    pages = max(1, total_words // 300)
    return pages


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/calculer", methods=["POST"])
def calculer():
    if "document" not in request.files:
        return render_template("index.html", erreur="Aucun fichier envoyé.")

    fichier = request.files["document"]

    if fichier.filename == "":
        return render_template("index.html", erreur="Choisissez un fichier.")

    type_impression = request.form.get("type")
    copies = int(request.form.get("copies", 1))

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], fichier.filename)
    fichier.save(filepath)

    pages = 0

    if fichier.filename.lower().endswith(".pdf"):
        pages = count_pdf_pages(filepath)

    elif fichier.filename.lower().endswith(".docx"):
        pages = count_docx_pages(filepath)

    else:
        return render_template("index.html", erreur="Format non supporté.")

    tarif = 50 if type_impression == "couleur" else 25

    total = pages * tarif * copies

    return render_template(
        "index.html",
        pages=pages,
        copies=copies,
        type=type_impression,
        prix=total,
        nom=fichier.filename
    )


if __name__ == "__main__":
    app.run(debug=True)