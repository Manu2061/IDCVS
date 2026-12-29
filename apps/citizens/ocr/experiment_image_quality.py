
from image_quality import check_image_quality

image_path = r"C:\Users\acer\OneDrive\Desktop\IDCVS_AI_INTEGRATION\IDCVS\media\citizenship_documents\birth_certificates\Screenshot_2026-05-25_074126.png"

result = check_image_quality(image_path)

print("\n--- IMAGE QUALITY REPORT ---")

for key, value in result.items():
    print(f"{key}: {value}")
