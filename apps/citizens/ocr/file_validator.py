
from PIL import Image, UnidentifiedImageError


ALLOWED_FORMATS = ["JPEG", "PNG"]


def validate_image(file_path):
    try:
        with Image.open(file_path) as image:

            image_format = image.format

            if image_format not in ALLOWED_FORMATS:
                return {
                    "status": "REJECTED",
                    "message": "Unsupported image format. Upload JPG or PNG."
                }

            image.verify()

        return {
            "status": "ACCEPTED",
            "message": f"Valid {image_format} image."
        }

    except (UnidentifiedImageError, OSError):
        return {
            "status": "REJECTED",
            "message": "Invalid or corrupted image file."
        }
