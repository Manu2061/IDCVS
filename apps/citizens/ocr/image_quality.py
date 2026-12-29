
import cv2


def check_image_quality(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        return {
            "status": "ERROR",
            "message": "Unable to read image."
        }

    height, width = image.shape[:2]

    # 1. Resolution
    if width < 800 or height < 800:
        return {
            "status": "REUPLOAD",
            "message": "Image resolution is too low."
        }

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Brightness
    brightness = cv2.mean(gray)[0]

    if brightness < 50:
        return {
            "status": "REUPLOAD",
            "message": "Image is too dark."
        }

    if brightness > 220:
        return {
            "status": "REUPLOAD",
            "message": "Image is too bright."
        }

    # 3. Blur
    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    if blur_score < 50:
        return {
            "status": "REUPLOAD",
            "message": "Image is blurry."
        }

    return {
        "status": "ACCEPTED",
        "message": "Image quality is acceptable.",
        "width": width,
        "height": height,
        "brightness": round(brightness, 2),
        "blur_score": round(blur_score, 2)
    }
