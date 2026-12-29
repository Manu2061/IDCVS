
from perspective_correction import correct_perspective

image_path = r"C:\Users\acer\OneDrive\Desktop\IDCVS_AI_INTEGRATION\IDCVS\media\test_angled.jpeg"

output_path = "corrected_document.png"

result = correct_perspective(
    image_path,
    output_path
)

print("\n--- PERSPECTIVE CORRECTION ---")

for key, value in result.items():
    print(f"{key}: {value}")
