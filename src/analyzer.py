import cv2
import numpy as np
from skimage.filters import threshold_otsu


def analyze_scratch_image(image_rgb: np.ndarray, pixel_to_um: float = 1.0) -> dict:
    """
    Segment the cell-free wound/scratch gap from a brightfield/phase-contrast image.
    Returns wound area (px and um^2), estimated mean width (um), and an overlay image.
    """
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    blurred = cv2.GaussianBlur(gray, (9, 9), 0)

    # Brighter/smoother regions typically correspond to the cell-free scratch gap
    thresh_val = threshold_otsu(blurred)
    gap_mask = (blurred >= thresh_val).astype(np.uint8)

    # Clean small speckles and bridge minor cell protrusions
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    gap_mask = cv2.morphologyEx(gap_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    gap_mask = cv2.morphologyEx(gap_mask, cv2.MORPH_OPEN, kernel, iterations=1)

    gap_pixels = int(np.sum(gap_mask > 0))
    total_pixels = int(gap_mask.size)
    gap_fraction = gap_pixels / total_pixels if total_pixels else 0.0

    height, _ = gap_mask.shape
    mean_width_px = gap_pixels / height if height else 0.0

    area_um2 = gap_pixels * (pixel_to_um ** 2)
    mean_width_um = mean_width_px * pixel_to_um

    # Create translucent overlay highlighting the detected cell-free gap
    overlay = image_rgb.copy()
    highlight = np.zeros_like(image_rgb)
    highlight[:, :, 0] = 255  # red tint on gap
    mask_bool = gap_mask > 0
    overlay[mask_bool] = cv2.addWeighted(image_rgb, 0.65, highlight, 0.35, 0)[mask_bool]

    contours, _ = cv2.findContours(gap_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(overlay, contours, -1, (255, 215, 0), 2)

    return {
        "gap_pixels": gap_pixels,
        "gap_fraction": gap_fraction,
        "area_um2": area_um2,
        "mean_width_px": mean_width_px,
        "mean_width_um": mean_width_um,
        "overlay_rgb": overlay,
    }


def compute_wound_closure(area_t0_um2: float, area_t1_um2: float, elapsed_hours: float) -> dict:
    """Compute % wound closure and apparent migration rate (um/h or area/h)."""
    if area_t0_um2 <= 0:
        return {"closure_pct": 0.0, "rate_um2_per_h": 0.0}
    closure_pct = ((area_t0_um2 - area_t1_um2) / area_t0_um2) * 100.0
    rate = (area_t0_um2 - area_t1_um2) / elapsed_hours if elapsed_hours > 0 else 0.0
    return {"closure_pct": closure_pct, "rate_um2_per_h": rate}
