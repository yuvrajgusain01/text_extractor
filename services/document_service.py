import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException
from app01.database.supabase_client import supabase
from app01.services.ocr_service import extract_text
from enum import Enum

BUCKET_NAME = "documents"
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_TYPES = {
    "application/pdf": [".pdf"],
    "image/png": [".png"],
    "image/jpeg": [".jpg", ".jpeg"],
    "image/jpg": [".jpg", ".jpeg"],
    "application/msword": [".doc"],
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
    "application/vnd.ms-powerpoint": [".ppt"],
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": [".pptx"]
}

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


async def upload_document(file: UploadFile):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    extension = Path(file.filename).suffix.lower()

    if not extension:
        raise HTTPException(
            status_code=400,
            detail="File extension is missing"
        )

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, PNG and JPEG files are allowed"
        )

    if extension not in ALLOWED_TYPES[file.content_type]:
        raise HTTPException(
            status_code=400,
            detail="File extension does not match file type"
        )
    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 10 MB limit"
        )

    storage_path = f"{uuid.uuid4()}{extension}"

    try:
        supabase.storage.from_(BUCKET_NAME).upload(
            path=storage_path,
            file=content,
            file_options={
                "content-type": file.content_type
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Storage upload failed: {str(e)}"
        )

    try:
        response = supabase.table("documents").insert({
            "filename": file.filename,
            "file_type": file.content_type,
            "storage_path": storage_path,
            "processing_status": ProcessingStatus.PENDING.value
        }).execute()

        if not response.data:
            raise Exception("Database returned no inserted document")

        document = response.data[0]

    except Exception as e:
        try:
            supabase.storage.from_(BUCKET_NAME).remove(
                [storage_path]
            )
        except Exception as cleanup_error:
            raise HTTPException(
                status_code=500,
                detail=(
                    f"Database insertion failed: {str(e)}. "
                    f"Storage cleanup also failed: {str(cleanup_error)}"
                )
            )
        raise HTTPException(
            status_code=500,
            detail=f"Database insertion failed: {str(e)}"
        )

    try:
        extracted_text = extract_text(
            content,
            file.content_type
        )

    except Exception as e:
        try:
            supabase.table("documents").update({
                "processing_status": ProcessingStatus.FAILED.value
            }).eq("id", document["id"]).execute()

        except Exception as update_error:
            raise HTTPException(
                status_code=500,
                detail=(
                    f"Text extraction failed: {str(e)}. "
                    f"Could not update failure status: {str(update_error)}"
                )
            )

        raise HTTPException(
            status_code=500,
            detail=f"Text extraction failed: {str(e)}"
        )
    try:
        update_response = supabase.table("documents").update({
            "extracted_text": extracted_text,
            "processing_status": ProcessingStatus.COMPLETED.value
        }).eq("id", document["id"]).execute()

        if not update_response.data:
            raise Exception("Database returned no updated document")

        return update_response.data[0]

    except Exception as e:
        try:
            supabase.table("documents").update({
                "processing_status": ProcessingStatus.FAILED.value
            }).eq("id", document["id"]).execute()

        except Exception as update_error:
            raise HTTPException(
                status_code=500,
                detail=(
                    f"Database update failed: {str(e)}. "
                    f"Could not mark document as failed: {str(update_error)}"
                )
            )

        raise HTTPException(
            status_code=500,
            detail=f"Failed to save extracted text: {str(e)}"
        )
