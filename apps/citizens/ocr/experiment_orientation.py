
from image_orientation import correct_orientation

image_path = r"C:\Users\acer\OneDrive\Desktop\IDCVS_AI_INTEGRATION\IDCVS\media\citizenship_documents\birth_certificates\Screenshot_2026-05-25_074126.png"

output_path = "corrected_image.png"

result = correct_orientation(image_path, output_path)

print(result)
