from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


data_path = (
    Path(__file__).resolve().parent
    / "data"
    / "Day3"
    / "V-I-resistance-interne.txt"
)
data = np.loadtxt(data_path, delimiter="-", skiprows=3, ndmin=2)

if data.shape[1] != 2:
    raise ValueError(f"Expected 2 columns in {data_path}, found {data.shape[1]}")

current_a = data[:, 0] / 1000
voltage_v = data[:, 1]
slope_v_per_a, intercept_v = np.polyfit(current_a, voltage_v, 1)
current_fit_a = np.linspace(0, current_a.max(), 200)
voltage_fit_v = slope_v_per_a * current_fit_a + intercept_v

fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(current_a, voltage_v, color="black", label="Data")
ax.plot(
    current_fit_a,
    voltage_fit_v,
    "--",
    color="blue",
    label=f"V = {slope_v_per_a:.2f} I {intercept_v:+.3f}",
)
ax.set_xlim(left=0)
ax.set_xlabel("Current (A)")
ax.set_ylabel("Voltage (V)")
ax.legend()
ax.grid(True, alpha=0.3)


fig.tight_layout()
output_path = data_path.parent / "V-I-resistance-interne.png"
fig.savefig(output_path, dpi=300)
plt.close(fig)

print(f"Saved: {output_path}")
