
import cv2


def apply_blur(image, kernel_size=31, sigma=0):

    kernel_size = max(1, int(kernel_size))

    if kernel_size % 2 == 0:
        kernel_size += 1

    sigma = max(0.0, float(sigma))

    if kernel_size == 1 and sigma == 0:
        return image.copy()

    return cv2.GaussianBlur(
        image,
        (kernel_size, kernel_size),
        sigmaX=sigma
    )
