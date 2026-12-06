from pathlib import Path
from io import StringIO
import re

import numpy as np
import matplotlib.pyplot as plt


data_root = Path(__file__).resolve().parent / "data" / "Day3" / "spectrométrie"

# Display the full wavelength range from each spectrum.
wavelength_range = None

START_MARKER = ">>>>>Begin Processed Spectral Data<<<<<"


def natural_sort_key(path):
    """Sort filenames numerically: 2 before 10."""
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", path.stem)
    ]


def read_spectrum(file_path):
    rows = []
    reading_data = False

    with file_path.open(encoding="utf-8-sig") as file:
        for line in file:
            line = line.strip()

            if line == START_MARKER:
                reading_data = True
                continue

            if not reading_data or not line:
                continue

            if line.startswith(">>>>>"):
                break

            rows.append(line)

    if not rows:
        raise ValueError("No spectral data found")

    data = np.loadtxt(StringIO("\n".join(rows)), ndmin=2)

    if data.shape[1] != 2:
        raise ValueError("Expected exactly two columns")

    if not np.isfinite(data).all():
        raise ValueError("Data contains NaN or infinite values")

    # Sort by wavelength.
    data = data[np.argsort(data[:, 0])]

    return data[:, 0], data[:, 1]

def main():
    for folder_name, parameter_label in (("selonI", "I"), ("selonT", "T")):
        data_folder = data_root / folder_name
        if not data_folder.is_dir():
            raise FileNotFoundError(f"Folder not found: {data_folder}")

        spectra = []

        for file_path in sorted(
            data_folder.glob("*.txt"),
            key=natural_sort_key,
        ):
            try:
                wavelength, intensity = read_spectrum(file_path)

                if wavelength_range is not None:
                    lower, upper = wavelength_range
                    mask = (wavelength >= lower) & (wavelength <= upper)
                    wavelength = wavelength[mask]
                    intensity = intensity[mask]

                if wavelength.size < 2:
                    raise ValueError("Not enough points in the selected range")

                name = f"{parameter_label} = {file_path.stem.replace('_', '.')}"
                spectra.append((name, wavelength, intensity))

            except (ValueError, OSError) as error:
                print(f"Skipped {file_path.name}: {error}")

        if not spectra:
            raise ValueError(f"No valid spectra found in: {data_folder}")

        fig, axes = plt.subplots(
            nrows=len(spectra),
            ncols=1,
            sharex=True,
            figsize=(10, max(4, 1.8 * len(spectra))),
            squeeze=False,
        )

        colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]

        for index, (name, wavelength, intensity) in enumerate(spectra):
            ax = axes[index, 0]
            ax.plot(
                wavelength,
                intensity,
                color=colors[index % len(colors)],
                linewidth=1,
            )
            ax.text(
                0.98,
                0.85,
                name,
                transform=ax.transAxes,
                ha="right",
                va="top",
                fontsize=9,
            )
            ax.grid(True, alpha=0.25)
            ax.ticklabel_format(
                axis="y",
                style="sci",
                scilimits=(0, 0),
                useMathText=True,
            )

        if wavelength_range is not None:
            axes[-1, 0].set_xlim(*wavelength_range)

        axes[-1, 0].set_xlabel(r"$\lambda$ [nm]")
        fig.supylabel("Intensity [counts]")
        fig.tight_layout()
        fig.subplots_adjust(hspace=0.12)

        output_path = data_folder / "vertically_stacked_spectra.png"
        fig.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Saved: {output_path}")

    plt.show()


if __name__ == "__main__":
    main()
