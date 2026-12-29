
from pathlib import Path
from document_verifier import verify_document

BASE_DIR = Path(__file__).parent / "test_images"

result = verify_document(
    BASE_DIR / "citizenship" / "citizenship1.jpeg",
    "birth_certificate"
)

print("\n--- DOCUMENT VERIFICATION ---")
print("Status:", result["status"])
print("Message:", result["message"])
