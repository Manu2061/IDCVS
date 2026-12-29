
import cv2


def detect_document(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        return {
            "status": "ERROR",
            "message": "Unable to read image."
        }

    # Resize for easier processing
    height, width = image.shape[:2]

    scale = 800 / max(height, width)

    resized = cv2.resize(
        image,
        (int(width * scale), int(height * scale))
    )

    # Convert to grayscale
    gray = cv2.cvtColor(
        resized,
        cv2.COLOR_BGR2GRAY
    )

    # Reduce noise
    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    # Detect edges
    edges = cv2.Canny(
        blurred,
        50,
        150
    )

    # Find contours
    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    for contour in contours[:10]:

        perimeter = cv2.arcLength(
            contour,
            True
        )

        approx = cv2.approxPolyDP(
            contour,
            0.02 * perimeter,
            True
        )

        # A document usually has four corners
        if len(approx) == 4:

            return {
                "status": "DETECTED",
                "message": "Possible document boundary detected."
            }

    return {
        "status": "UNCERTAIN",
        "message": "Document boundary could not be detected."
    }
