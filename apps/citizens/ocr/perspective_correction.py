import cv2
import numpy as np


def order_points(points):

    points = points.reshape(4, 2)

    rect = np.zeros((4, 2), dtype="float32")

    total = points.sum(axis=1)
    rect[0] = points[np.argmin(total)]
    rect[2] = points[np.argmax(total)]

    diff = np.diff(points, axis=1)
    rect[1] = points[np.argmin(diff)]
    rect[3] = points[np.argmax(diff)]

    return rect


def correct_perspective(image_path, output_path):

    image = cv2.imread(str(image_path))

    if image is None:
        return {
            "status": "ERROR",
            "message": "Unable to read image."
        }

    height, width = image.shape[:2]

    scale = 800 / max(height, width)

    resized = cv2.resize(
        image,
        (int(width * scale), int(height * scale))
    )

    gray = cv2.cvtColor(
    resized,
    cv2.COLOR_BGR2GRAY
    )

    blurred = cv2.GaussianBlur(
    gray,
    (5, 5),
    0
    )

    edges = cv2.Canny(blurred, 30, 100)

# Connect broken edges
    kernel = cv2.getStructuringElement(
    cv2.MORPH_RECT,
    (5, 5)
    )

    edges = cv2.morphologyEx(
    edges,
    cv2.MORPH_CLOSE,
    kernel
    )

    cv2.imwrite("debug_edges.png", edges)

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    document = None
    four_corner_count = 0

    image_area = resized.shape[0] * resized.shape[1]

    for contour in contours[:30]:

        perimeter = cv2.arcLength(contour, True)

        approx = cv2.approxPolyDP(
            contour,
            0.02 * perimeter,
            True
        )

        area = cv2.contourArea(approx)

        if len(approx) == 4:

            four_corner_count += 1

            print(
                "Four corners found",
                "| Area:", area,
                "| Area ratio:", round(area / image_area, 5),
                "| Points:", approx.reshape(4, 2).tolist()
                    )

            if area > image_area * 0.15:
                document = approx
                break

    print("Total four-corner contours:", four_corner_count)

    if document is None:
        return {
            "status": "UNCERTAIN",
            "message": "Document corners could not be detected."
        }

    # Arrange document corners
    rect = order_points(document)

    tl, tr, br, bl = rect

    output_width = int(max(
        np.linalg.norm(br - bl),
        np.linalg.norm(tr - tl)
    ))

    output_height = int(max(
        np.linalg.norm(tr - br),
        np.linalg.norm(tl - bl)
    ))

    if output_width < 100 or output_height < 100:
        return {
            "status": "UNCERTAIN",
            "message": "Detected document area is too small."
        }

    destination = np.array([
        [0, 0],
        [output_width - 1, 0],
        [output_width - 1, output_height - 1],
        [0, output_height - 1]
    ], dtype="float32")

    matrix = cv2.getPerspectiveTransform(
        rect,
        destination
    )

    corrected = cv2.warpPerspective(
        resized,
        matrix,
        (output_width, output_height)
    )

    if not cv2.imwrite(output_path, corrected):
        return {
            "status": "ERROR",
            "message": "Could not save corrected image."
        }

    return {
        "status": "SUCCESS",
        "message": "Perspective correction completed.",
        "output": output_path
    }
