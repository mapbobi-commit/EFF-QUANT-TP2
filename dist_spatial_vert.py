from pathlib import Path
import re

import matplotlib.pyplot as plt
import numpy as np

from bell_curve_fit import fit_bell_curve


vertical_folder = Path(__file__).resolve().parent / "data" / "Day2" / "vertical"
i_groups = [10, 15, 20, 25]
t_groups = [15, 20, 30, 40]

i_pattern = re.compile(
    r"angle(?P<angle>-?\d+(?:\.\d+)?)_I(?P<group>\d+(?:\.\d+)?)",
    re.IGNORECASE,
)
t_pattern = re.compile(
    r"angle(?P<angle>-?\d+(?:\.\d+)?)_deg_(?P<group>\d+(?:\.\d+)?)",
    re.IGNORECASE,
)


def mean_y(file_path: Path) -> float:
    data = np.loadtxt(file_path, ndmin=2)

    if data.shape[0] == 0 or data.shape[1] != 2:
        raise ValueError("Expected non-empty data with exactly 2 columns")

    if not np.isfinite(data).all():
        raise ValueError("Data contains NaN or infinite values")

    return float(data[:, 1].mean())


def collect_groups(
    data_folder: Path,
    pattern: re.Pattern[str],
    group_values: list[int],
) -> dict[float, list[tuple[float, float]]]:
    if not data_folder.is_dir():
        raise FileNotFoundError(f"Data folder not found: {data_folder}")

    groups = {float(value): [] for value in group_values}

    for file_path in sorted(data_folder.glob("*.xls")):
        match = pattern.fullmatch(file_path.stem)
        if match is None:
            print(f"Skipped {file_path.name}: unrecognised filename")
            continue

        angle = float(match.group("angle"))
        group_value = float(match.group("group"))

        if group_value not in groups:
            print(f"Skipped {file_path.name}: unexpected group {group_value:g}")
            continue

        try:
            groups[group_value].append((angle, mean_y(file_path)))
        except (ValueError, OSError) as error:
            print(f"Skipped {file_path.name}: {error}")

    if not any(groups.values()):
        raise ValueError(f"No valid matching data files found in: {data_folder}")

    return groups


def plot_groups(
    data_folder: Path,
    groups: dict[float, list[tuple[float, float]]],
    group_values: list[int],
    group_label: str,
    group_unit: str,
) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)

    for ax, group_value in zip(axes.flat, group_values):
        points = sorted(groups[float(group_value)])
        if points:
            angles, y_means = zip(*points)
            ax.plot(angles, y_means, "o-", markersize=5, linewidth=1)

            fit = fit_bell_curve(angles, y_means, minimum_r_squared=0.88)
            if fit is not None:
                amplitude, center, width, baseline, r_squared = fit
                fit_angles = np.linspace(angles[0], angles[-1], 300)
                fit_values = baseline + amplitude * np.exp(
                    -0.5 * ((fit_angles - center) / width) ** 2
                )
                ax.plot(
                    fit_angles,
                    fit_values,
                    "--",
                    color="black",
                    linewidth=1.5,
                    label=f"Gaussian fit ($R^2={r_squared:.3f}$)",
                )
                ax.legend()
        else:
            ax.text(
                0.5,
                0.5,
                "No matching files",
                transform=ax.transAxes,
                ha="center",
                va="center",
            )

        ax.set_title(f"{group_label} = {group_value:g}{group_unit}")
        ax.set_xlabel("Angle (°)")
        ax.set_ylabel("Mean y")
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    output_path = data_folder / "mean_y_vs_angle_with_fits.png"
    fig.savefig(output_path, dpi=300)
    print(f"Saved: {output_path}")


i_folder = vertical_folder / "angle_I_noir"
t_folder = vertical_folder / "angle_T_noir"
i_data = collect_groups(i_folder, i_pattern, i_groups)
t_data = collect_groups(t_folder, t_pattern, t_groups)

plot_groups(i_folder, i_data, i_groups, "I", "")
plot_groups(t_folder, t_data, t_groups, "T", "°")
plt.show()
