
from PIL import Image, ImageOps


def correct_orientation(image_path, output_path):
    try:
        with Image.open(image_path) as image:

            # Read orientation information and correct rotation
            corrected = ImageOps.exif_transpose(image)

            # Save corrected image
            corrected.save(output_path)

        return {
            "status": "SUCCESS",
            "message": "Image orientation checked and corrected."
        }

    except (OSError, ValueError):
        return {
            "status": "ERROR",
            "message": "Unable to process image."
        }
