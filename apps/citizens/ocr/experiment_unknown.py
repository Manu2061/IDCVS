
from pathlib import Path
from document_verifier import verify_document

BASE_DIR = Path(__file__).parent / "test_images"

image_path = BASE_DIR / "wrong_documents" / "random_image.png"

result = verify_document(
    image_path,
    "birth_certificate"
)

print("\n--- UNKNOWN DOCUMENT TEST ---")
print("Status:", result["status"])
print("Message:", result["message"])
