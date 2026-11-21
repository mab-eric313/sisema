import cloudinary
from fastapi import UploadFile, File, APIRouter, HTTPException


router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("/doc")
def upload_doc(file: UploadFile = File(...)):
    try:
        upload = cloudinary.uploader.upload(
            file.file,
            folder="sisema",
            resource_type="auto"
        )

        return {
            "url": upload["secure_url"],
            "public_id": upload["public_id"]
        }

    except cloudinary.exceptions.Error as e:
        raise HTTPException(
            status_code=400,
            detail=f"Gagal upload dokumen: {str(e)}"
        )
