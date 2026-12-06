
import numpy as np


def apply_noise(image, intensity=40, noise_type="gaussian"):
    intensity = max(0.0, float(intensity))

    if intensity == 0:
        return image.copy()

    if noise_type == "salt_pepper":
        result = image.copy()

        # Доля пикселей, которые будут изменены.
        probability = min(intensity / 255.0, 0.5)

        random_map = np.random.random(image.shape[:2])

        salt = random_map < probability / 2
        pepper = (
            (random_map >= probability / 2)
            & (random_map < probability)
        )

        result[salt] = 255
        result[pepper] = 0

        return result

    noise = np.random.normal(
        0,
        intensity,
        image.shape
    )

    result = image.astype(np.float32) + noise

    return np.clip(result, 0, 255).astype(np.uint8)
