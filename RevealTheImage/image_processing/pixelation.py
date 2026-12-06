
import cv2


def apply_pixelation(image, pixel_size=20, interpolation="nearest"):

    height, width = image.shape[:2]

    pixel_size = max(2, int(pixel_size))

    methods = {
        "nearest": cv2.INTER_NEAREST,
        "linear": cv2.INTER_LINEAR,
        "cubic": cv2.INTER_CUBIC
    }

    method = methods.get(interpolation, cv2.INTER_NEAREST)

    small_width = max(1, width // pixel_size)
    small_height = max(1, height // pixel_size)

    small = cv2.resize(
        image,
        (small_width, small_height),
        interpolation=method
    )

    result = cv2.resize(
        small,
        (width, height),
        interpolation=method
    )

    return result
