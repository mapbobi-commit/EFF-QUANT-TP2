from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

# Folder containing the Day 3 angle measurements.
data_folder = Path(__file__).resolve().parent / "data" / 'Day3' / 'Polarisateur'


def mean_y(file_path):
    """Return the mean of the second column."""
    data = np.loadtxt(file_path, ndmin=2)

    if data.shape[0] == 0 or data.shape[1] != 2:
        raise ValueError("Expected non-empty data with exactly 2 columns")

    if not np.isfinite(data).all():
        raise ValueError("Data contains NaN or infinite values")

    return data[:, 1].mean()


points = []

for file_path in data_folder.glob("*.xls"):
    try:
        # Example: "20.xls" → 20 degrees.
        angle = float(file_path.stem)

        if not 0 <= angle <= 360:
            print(f"Skipped {file_path.name}: angle outside 0–360°")
            continue

        points.append((angle, mean_y(file_path)))

    except (ValueError, OSError) as error:
        print(f"Skipped {file_path.name}: {error}")

if not points:
    raise ValueError(f"No valid angle data files found in: {data_folder}")

# Sort numerically by angle.
points.sort()
angles, mean_values = zip(*points)

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(angles, mean_values, "o-", markersize=4, linewidth=1)

ax.set_xlabel("Angle (°)")
ax.set_ylabel("Mean y")
ax.set_title("Mean measurement versus angle")
ax.set_xlim(0, 360)
ax.set_xticks(np.arange(0, 361, 30))
ax.grid(True, alpha=0.3)

fig.tight_layout()
fig.savefig(data_folder / "mean_y_vs_angle.png", dpi=300)
plt.show()