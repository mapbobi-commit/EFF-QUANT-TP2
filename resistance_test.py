from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

# Folder containing your data files.
# Here, "data" is a folder next to this Python script.
data_folder = Path(__file__).resolve().parent / "data" / 'day1' / 'bs'

# Save all plots in a subfolder.
output_folder = data_folder / "plots"
output_folder.mkdir(parents=True, exist_ok=True)

files = sorted(data_folder.glob("*.xls"))

if not files:
    print(f"No .xls files found in: {data_folder}")

for file_path in files:
    try:
        data = np.loadtxt(file_path, ndmin=2)

        if data.shape[1] != 2:
            raise ValueError(
                f"Expected 2 columns, found {data.shape[1]}"
            )

        x = data[:, 0]
        y = data[:, 1]

        fig, ax = plt.subplots(figsize=(8, 5))

        ax.plot(x, y, ".-", markersize=3, linewidth=0.8)
        ax.set_xlabel("Column 1")  # Replace with quantity and units
        ax.set_ylabel("Column 2")  # Replace with quantity and units
        ax.set_title(file_path.stem)
        ax.grid(True, alpha=0.3)

        fig.tight_layout()

        output_path = output_folder / f"{file_path.stem}.png"
        fig.savefig(output_path, dpi=300)
        plt.close(fig)

        print(f"Saved: {output_path.name}")

    except (ValueError, OSError) as error:
        print(f"Skipped {file_path.name}: {error}")