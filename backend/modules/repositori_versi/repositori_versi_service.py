import cloudinary
import cloudinary.uploader
from fastapi import UploadFile, HTTPException


def upload_file(file: UploadFile, folder: str) -> dict[str, str]:
    try:
        upload = cloudinary.uploader.upload(
            file=file.file,
            folder=folder,
            resource_type="auto"
        )
        
        return {
            "secure_url": upload["secure_url"],
            "public_id": upload["public_id"],
            "resource_type": upload["resource_type"],
        }
    except cloudinary.exceptions.Error as e:
        raise HTTPException(
            status_code=400,
            detail=f"Gagal upload file: {e}"
        )
