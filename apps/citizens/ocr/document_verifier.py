
import cv2
import pytesseract
import re


def check_image_quality(image):
    """Check whether the uploaded image is suitable for OCR."""

    if image is None:
        return False, "Unable to read the image."

    height, width = image.shape[:2]

    if width < 800 or height < 800:
        return False, "Image resolution is too low. Upload a clearer image."

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()

    if blur_score < 50:
        return False, "Image is blurry. Please upload a clearer image."

    return True, "Image quality is acceptable."


def extract_text(image):
    """Extract Nepali and English text."""

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    return pytesseract.image_to_string(
        gray,
        lang="nep+eng"
    )


def normalize_text(text):
    """Normalize text for keyword matching."""

    text = text.lower()
    text = re.sub(r"\s+", "", text)

    return text





def classify_document(extracted_text):
    """Identify birth, citizenship, or marriage documents using OCR."""

    text = normalize_text(extracted_text)

    birth_keywords = [
        "birth register",
        "family record form",
        "date of reg",
        "जन्मदर्ता",
        "जन्म प्रमाणपत्र",
    ]

    citizenship_keywords = [
        "citizenship certificate",
        "नेपाली नागरिकताको प्रमाणपत्र",
        "नागरिकताको प्रमाणपत्र",
        "नागरिकता प्रमाणपत्र",
    ]

    marriage_keywords = [
        "marriage registration certificate",
        "marriage certificate",
        "विवाह दर्ता प्रमाणपत्र",
        "विवाह प्रमाणपत्र",
        "विवाहदर्ता",
    ]

    birth_score = sum(
        keyword.replace(" ", "") in text
        for keyword in birth_keywords
    )

    citizenship_score = sum(
        keyword.replace(" ", "") in text
        for keyword in citizenship_keywords
    )

    marriage_score = sum(
        keyword.replace(" ", "") in text
        for keyword in marriage_keywords
    )

    scores = {
        "birth_certificate": birth_score,
        "citizenship": citizenship_score,
        "marriage_certificate": marriage_score,
    }

    detected_type = max(scores, key=scores.get)

    if scores[detected_type] > 0:
        return detected_type

    return "unknown"



def verify_document(image_path, expected_type):
    """Verify image quality and expected document type."""

    image = cv2.imread(str(image_path))

    quality_ok, quality_message = check_image_quality(image)

    if not quality_ok:
        return {
            "status": "REUPLOAD",
            "message": quality_message,
        }

    extracted_text = extract_text(image)
    detected_type = classify_document(extracted_text)

    if detected_type == "unknown":
        return {
            "status": "UNCERTAIN",
            "message": "We could not identify this document. Please upload a clear, complete document.",
        }

    if detected_type != expected_type:

        document_names = {
        "birth_certificate": "birth certificate",
        "citizenship": "citizenship certificate",
        "marriage_certificate": "marriage certificate",
            }

        expected_name = document_names.get(
            expected_type,
            "correct document"
        )

        return {
            "status": "REJECTED",
            "message": f"Wrong document detected. Please upload your {expected_name}.",
        }

    return {
        "status": "ACCEPTED",
        "message": "Document type identified successfully.",
    }
