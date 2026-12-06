from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


data_folder = Path(__file__).resolve().parent / "data" / "Day3" / "IP"
individual_plots_folder = data_folder / "tangent_plots"
files = sorted(data_folder.glob("*.xls"))
individual_plots_folder.mkdir(parents=True, exist_ok=True)

temperatures = []
zero_crossings = []

for file_path in files:
    try:
        temperature = float(file_path.stem.split("_", maxsplit=1)[0])
        data = np.loadtxt(file_path, ndmin=2)

        if data.shape[1] != 2 or data.shape[0] < 3:
            raise ValueError("Expected at least 3 rows and exactly 2 columns")

        order = np.argsort(data[:, 0])
        current_a = data[order, 0] / 20
        power_w = data[order, 1] / (200 * 0.4)

        stable_count = max(5, int(0.2 * power_w.size))
        baseline = np.median(power_w[:stable_count])
        power_w = power_w - baseline
        stable_noise = 1.4826 * np.median(np.abs(power_w[:stable_count]))
        rise_threshold = max(5 * stable_noise, 1e-12)

        consecutive_count = 5
        onset = next(
            (
                index
                for index in range(power_w.size - consecutive_count + 1)
                if np.all(
                    power_w[index : index + consecutive_count] > rise_threshold
                )
            ),
            None,
        )
        if onset is None:
            raise ValueError("Could not detect a sustained rise above the baseline")

        fit_count = max(15, int(0.1 * power_w.size))
        peak = int(np.argmax(power_w))
        minimum_fit_range = max(10 * stable_noise, 0.05 * np.max(power_w))
        best_fit = None

        for fit_start in range(onset, peak - fit_count + 1):
            fit_end = fit_start + fit_count
            fit_x = current_a[fit_start:fit_end]
            fit_y = power_w[fit_start:fit_end]
            if np.ptp(fit_y) < minimum_fit_range:
                continue

            candidate_slope, candidate_intercept = np.polyfit(fit_x, fit_y, 1)
            if candidate_slope <= 0:
                continue

            residual_sum = np.sum(
                (fit_y - (candidate_slope * fit_x + candidate_intercept)) ** 2
            )
            total_sum = np.sum((fit_y - np.mean(fit_y)) ** 2)
            if total_sum == 0:
                continue

            r_squared = 1 - residual_sum / total_sum
            if best_fit is None or r_squared > best_fit[0]:
                best_fit = (
                    r_squared,
                    fit_end,
                    candidate_slope,
                    candidate_intercept,
                )

        if best_fit is None:
            raise ValueError("Could not find a sufficiently linear rising segment")

        _, fit_end, slope, intercept = best_fit

        zero_crossing_a = -intercept / slope
        tangent_current_a = np.linspace(
            min(zero_crossing_a, current_a[fit_end - 1]),
            max(zero_crossing_a, current_a[fit_end - 1]),
            200,
        )

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(current_a, power_w, linewidth=1, label="Baseline-corrected data")
        ax.axhline(0, color="gray", linewidth=0.8)
        ax.plot(
            tangent_current_a,
            slope * tangent_current_a + intercept,
            "--",
            color="black",
            linewidth=1.5,
            label="Tangent on linear region",
        )
        ax.plot(zero_crossing_a, 0, "ro", label=f"y = 0 at I = {zero_crossing_a:.4g} A")
        ax.set_title(f"Tangent zero crossing - {temperature:g}°C")
        ax.set_xlabel("Intensity [A]")
        ax.set_ylabel("Baseline-corrected power [W]")
        ax.grid(True, alpha=0.3)
        ax.legend()
        fig.tight_layout()
        individual_output_path = (
            individual_plots_folder / f"{file_path.stem}_tangent.png"
        )
        fig.savefig(individual_output_path, dpi=300)
        plt.close(fig)

        temperatures.append(temperature)
        zero_crossings.append(zero_crossing_a)
        print(
            f"{temperature:g}°C: tangent crosses y = 0 at "
            f"I = {zero_crossing_a:.6g} A"
        )

    except (ValueError, OSError) as error:
        print(f"Skipped {file_path.name}: {error}")

if not temperatures:
    raise SystemExit(f"No valid .xls measurements found in: {data_folder}")

order = np.argsort(temperatures)
temperatures_k = np.asarray(temperatures)[order] + 273.15
zero_crossings = np.asarray(zero_crossings)[order]
if np.any(zero_crossings <= 0):
    raise ValueError("Current zero crossings must be positive to take a logarithm")

log_zero_crossings = np.log(zero_crossings)
(slope, intercept), covariance = np.polyfit(
    temperatures_k, log_zero_crossings, 1, cov=True
)
if slope <= 0:
    raise ValueError("The log-current fit must have a positive slope")

# ln(I_th) = T / T0 + constant, so the fitted slope is 1 / T0.
temperature_scale_k = 1 / slope
temperature_scale_uncertainty_k = np.sqrt(covariance[0, 0]) / slope**2
fit_temperature_k = np.linspace(temperatures_k.min(), temperatures_k.max(), 200)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(temperatures_k, log_zero_crossings, "o", markersize=5, label="Data")
ax.plot(
    fit_temperature_k,
    slope * fit_temperature_k + intercept,
    "--",
    color="black",
    label=f"ln(I_th) = {slope:.3g} T {intercept:+.3g}",
)
ax.set_xlabel("Temperature [K]")
ax.set_ylabel(r"$\ln(I_{\mathrm{th}})$")
ax.set_title(
    rf"$T_0 = {temperature_scale_k:.1f} \pm "
    rf"{temperature_scale_uncertainty_k:.1f}\,\mathrm{{K}}$"
)
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()

output_path = data_folder / "tangent_zero_crossings_vs_temperature.png"
fig.savefig(output_path, dpi=300)
print(f"Saved: {output_path}")
plt.show()
