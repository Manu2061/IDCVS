
from document_detector import detect_document

image_path = r"C:\Users\acer\OneDrive\Desktop\IDCVS_AI_INTEGRATION\IDCVS\media\citizenship_documents\birth_certificates\Screenshot_2026-05-25_074126.png"

result = detect_document(image_path)

print("\n--- DOCUMENT DETECTION ---")

for key, value in result.items():
    print(f"{key}: {value}")
