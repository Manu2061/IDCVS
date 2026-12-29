
from pathlib import Path
import cv2

from document_verifier import extract_text, classify_document

BASE_DIR = Path(__file__).parent / "test_images"

samples = [
    ("birth_certificate", "birth_test1.jpeg", "birth_certificate"),
    ("citizenship", "citizenship1.jpeg", "citizenship"),
    ("citizenship", "citizenship2.jpeg", "citizenship"),
]

for folder, filename, expected in samples:

    image_path = BASE_DIR / folder / filename
    image = cv2.imread(str(image_path))

    print("\n------------------------------")
    print("File:", filename)

    if image is None:
        print("ERROR: Image not found.")
        continue

    text = extract_text(image)
    detected = classify_document(text)

    print("Expected:", expected)
    print("Detected:", detected)
    print("Result:", "PASS" if detected == expected else "FAIL")
