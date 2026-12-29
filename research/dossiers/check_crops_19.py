"""Compare each of the two source photographs with both USMM plates.

python3 check_crops_19.py X0276.pdf O0625.jpg O0628.jpg
Use the unmodified files in the catalogue, in this order. Requires PyMuPDF,
OpenCV and NumPy. Writes no pictures. The affine test measures duplication,
not a camera, a place, the order of publication or a date.
"""
import sys

import cv2
import fitz
import numpy as np


def plate(book, page):
    image, = book[page-1].get_images()
    blob = book.extract_image(image[0])["image"]
    return cv2.imdecode(np.frombuffer(blob, np.uint8), cv2.IMREAD_GRAYSCALE)


def compare(source, target):
    sift = cv2.SIFT_create(nfeatures=3000, contrastThreshold=.015)
    a, desc_a = sift.detectAndCompute(source, None)
    b, desc_b = sift.detectAndCompute(target, None)
    pairs = cv2.BFMatcher().knnMatch(desc_a, desc_b, k=2)
    good = [m for m, n in pairs if m.distance < .80*n.distance]
    if len(good) < 3:
        return len(good), 0, 0, None
    x = np.float64([a[m.queryIdx].pt for m in good])
    y = np.float64([b[m.trainIdx].pt for m in good])
    matrix, mask = cv2.estimateAffine2D(x, y, method=cv2.RANSAC, ransacReprojThreshold=4.)
    if matrix is None:
        return len(good), 0, 0, None
    keep = mask.ravel() == 1
    sites = len(np.unique(np.round(x[keep]), axis=0))
    err = np.linalg.norm(x[keep] @ matrix[:, :2].T + matrix[:, 2] - y[keep], axis=1)
    return len(good), int(keep.sum()), sites, round(float(np.median(err)), 2)


def run(pdf, first, second):
    cv2.setNumThreads(1)
    cv2.setRNGSeed(1940)
    with fitz.open(pdf) as book:
        print("image page matches inliers distinct_source_pixels median_error_px")
        for name, path in (("O0625", first), ("O0628", second)):
            source = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if source is None or source.shape != (900, 1200):
                raise ValueError(f"Expected the 1200 by 900 source for {name}")
            for page in (330, 348):
                print(name, page, *compare(source, plate(book, page)))


if __name__ == "__main__":
    run(*sys.argv[1:])
