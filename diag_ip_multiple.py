from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

# Folder containing the data files.
data_folder = Path(__file__).resolve().parent / "data" / 'Day3' / 'IP'

# If the data files are next to this script, use instead:
# data_folder = Path(__file__).resolve().parent

files = sorted(data_folder.glob("*.xls"))

fig, ax = plt.subplots(figsize=(10, 6))
plotted_count = 0

for file_path in files:
    try:
        degree = file_path.stem.removesuffix("_deg")
        # Same two-column text format as in the previous script.
        data = np.loadtxt(file_path, ndmin=2)

        if data.shape[1] != 2 or data.shape[0] == 0:
            raise ValueError("Expected non-empty data with exactly 2 columns")

        x = data[:, 0]
        y = data[:, 1]

        # Sort by intensity so "last" corresponds to the high-intensity section.
        order = np.argsort(x)
        x = x[order]/20
        y = y[order]/(200*0.4)

        stable_sample_count = max(5, int(0.2 * len(y)))
        y = y - np.median(y[:stable_sample_count])

        ax.plot(x, y, linewidth=1, label=f"T = {degree}°")
        plotted_count += 1

    except (ValueError, OSError) as error:
        print(f"Skipped {file_path.name}: {error}")

if plotted_count:
    ax.set_xlabel("Intensité[A]", fontsize=20)  # Replace with quantity and units
    ax.set_ylabel("P[W]", fontsize=20)  # Replace with quantity and units
    ax.grid(True, alpha=0.3)
    ax.legend( fontsize=12, loc="best")
    fig.tight_layout()

    output_path = data_folder / "all_measurements.png"
    fig.savefig(output_path, dpi=300)

    print(f"Plotted {plotted_count} files.")
    print(f"Saved: {output_path}")

    plt.show()
else:
    plt.close(fig)
    print(f"No valid .xls data files found in: {data_folder}")