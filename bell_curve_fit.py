import numpy as np


MIN_BELL_FIT_R_SQUARED = 0.97


def fit_bell_curve(
    angles: tuple[float, ...],
    values: tuple[float, ...],
    minimum_r_squared: float = MIN_BELL_FIT_R_SQUARED,
) -> tuple[float, float, float, float, float] | None:
    x = np.asarray(angles)
    y = np.asarray(values)
    peak_index = int(np.argmax(y))

    if peak_index in (0, y.size - 1) or y[peak_index] <= max(y[0], y[-1]):
        return None

    centers = np.linspace(x.min(), x.max(), 241)[:, None, None]
    widths = np.geomspace(
        np.median(np.diff(x)) / 2,
        (x.max() - x.min()) * 2,
        180,
    )[None, :, None]
    gaussian = np.exp(-0.5 * ((x[None, None, :] - centers) / widths) ** 2)

    centered_gaussian = gaussian - gaussian.mean(axis=2, keepdims=True)
    centered_values = y - y.mean()
    amplitude = np.sum(centered_gaussian * centered_values, axis=2) / np.sum(
        centered_gaussian**2,
        axis=2,
    )
    baseline = y.mean() - amplitude * gaussian.mean(axis=2)
    residuals = y[None, None, :] - (
        amplitude[:, :, None] * gaussian + baseline[:, :, None]
    )
    squared_errors = np.sum(residuals**2, axis=2)
    squared_errors[amplitude <= 0] = np.inf

    best_center_index, best_width_index = np.unravel_index(
        np.argmin(squared_errors),
        squared_errors.shape,
    )
    best_amplitude = amplitude[best_center_index, best_width_index]
    best_center = centers[best_center_index, 0, 0]
    best_width = widths[0, best_width_index, 0]
    best_baseline = baseline[best_center_index, best_width_index]
    fit_values = best_baseline + best_amplitude * gaussian[
        best_center_index, best_width_index
    ]
    total_variation = np.sum((y - y.mean()) ** 2)
    r_squared = 1 - np.sum((y - fit_values) ** 2) / total_variation

    if r_squared < minimum_r_squared:
        return None

    return best_amplitude, best_center, best_width, best_baseline, r_squared
