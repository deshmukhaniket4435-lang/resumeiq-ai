"""Secure file upload validation and storage helpers."""
import os
import uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"pdf", "docx"}

PDF_MAGIC = b"%PDF"
DOCX_MAGIC = b"PK\x03\x04"


def allowed_extension(filename: str) -> str | None:
    if not filename or "." not in filename:
        return None
    ext = filename.rsplit(".", 1)[1].lower().strip()
    return ext if ext in ALLOWED_EXTENSIONS else None


def validate_and_save_resume(file_storage, upload_folder: str, max_bytes: int):
    """Validate uploaded PDF/DOCX file type, magic bytes, and size, then save with UUID name."""
    if not file_storage or not file_storage.filename:
        raise ValueError("No file provided.")

    original_name = secure_filename(file_storage.filename)
    ext = allowed_extension(original_name)
    if not ext:
        raise ValueError("Unsupported file type. Only PDF and DOCX resumes are allowed.")

    # Read content safely to verify size and magic bytes
    file_bytes = file_storage.read()
    file_size = len(file_bytes)
    if file_size == 0:
        raise ValueError("Uploaded file is empty.")
    if file_size > max_bytes:
        max_mb = round(max_bytes / (1024 * 1024), 1)
        raise ValueError(f"File size exceeds the maximum limit of {max_mb} MB.")

    if ext == "pdf" and not file_bytes.lstrip().startswith(PDF_MAGIC):
        raise ValueError("Invalid PDF file signature. Please upload a valid PDF document.")
    if ext == "docx" and not file_bytes.startswith(DOCX_MAGIC):
        raise ValueError("Invalid DOCX file signature. Please upload a valid Word (.docx) document.")

    os.makedirs(upload_folder, exist_ok=True)
    stored_filename = f"{uuid.uuid4().hex}.{ext}"
    stored_path = os.path.join(upload_folder, stored_filename)

    with open(stored_path, "wb") as f:
        f.write(file_bytes)

    return {
        "original_filename": original_name,
        "stored_filename": stored_filename,
        "stored_path": stored_path,
        "file_type": ext,
        "file_size": file_size,
    }
