
from pathlib import Path
import cv2
import pytesseract

BASE_DIR = Path(__file__).parent / "test_images"

for folder in ["birth_certificate", "citizenship"]:
    folder_path = BASE_DIR / folder

    for image_path in folder_path.glob("*"):
        image = cv2.imread(str(image_path))

        print("\n" + "=" * 50)
        print(f"FILE: {image_path.name}")

        if image is None:
            print("ERROR: Could not read image.")
            continue

        extracted_text = pytesseract.image_to_string(
            image,
            lang="nep+eng"
        )

        print("--- EXTRACTED TEXT ---")
        print(extracted_text)
