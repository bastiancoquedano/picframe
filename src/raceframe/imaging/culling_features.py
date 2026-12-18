import cv2
import numpy as np


def describe(image, box):
    crop = image.crop(tuple(round(x) for x in box.as_tuple()))
    pixels = np.asarray(crop.resize((64, 128)), dtype=np.float32)
    gray = pixels.mean(axis=2)
    sharp = float(cv2.Laplacian(gray, cv2.CV_32F).var())
    return pixels, sharp


def differences(a, b):
    delta = np.abs(a - b).mean(axis=2)
    return [float(region.mean()) for region in (delta[:32], delta[32:76], delta[76:])] + [
        float(delta.reshape(16, 8, 8, 8).mean(axis=(1, 3)).max())
    ]
