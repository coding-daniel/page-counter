from flask import Flask, render_template, request, redirect, url_for
from PyPDF2 import PdfReader
import shutil
import subprocess
import tempfile
from pathlib import Path

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    file_label = None
    if request.method == "GET":
        result_arg = request.args.get("result")
        error = request.args.get("error")
        file_label = request.args.get("label")
        if result_arg is not None:
            try:
                result = int(result_arg)
            except ValueError:
                result = None

    if request.method == "POST":
        uploaded = request.files.get("pdf")
        if not uploaded or uploaded.filename == "":
            error = "Please choose a PDF, DOC, or DOCX file."
        else:
            try:
                filename = Path(uploaded.filename)
                extension = filename.suffix.lower()
                file_label = extension[1:].upper() if extension.startswith(".") else "FILE"
                if extension not in {".pdf", ".doc", ".docx"}:
                    error = "Supported files: PDF, DOC, or DOCX."
                elif extension == ".pdf":
                    reader = PdfReader(uploaded.stream)
                    result = len(reader.pages)
                else:
                    soffice = shutil.which("soffice")
                    if not soffice:
                        error = (
                            "LibreOffice is required to count DOC/DOCX files. "
                            "Please install it and try again."
                        )
                    else:
                        with tempfile.TemporaryDirectory() as tmpdir:
                            source_path = Path(tmpdir) / filename.name
                            uploaded.save(source_path)
                            subprocess.run(
                                [
                                    soffice,
                                    "--headless",
                                    "--invisible",
                                    "--nologo",
                                    "--nodefault",
                                    "--nolockcheck",
                                    "--norestore",
                                    "--convert-to",
                                    "pdf",
                                    "--outdir",
                                    tmpdir,
                                    str(source_path),
                                ],
                                check=True,
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                            )
                            pdf_path = source_path.with_suffix(".pdf")
                            if not pdf_path.exists():
                                raise RuntimeError("PDF conversion failed.")
                            with pdf_path.open("rb") as pdf_file:
                                reader = PdfReader(pdf_file)
                                result = len(reader.pages)
            except Exception:
                error = "Unable to read that file."

        if error:
            return redirect(url_for("index", error=error))
        return redirect(url_for("index", result=result, label=file_label))

    return render_template("index.html", result=result, error=error, file_label=file_label)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
