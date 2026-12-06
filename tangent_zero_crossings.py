from pathlib import Path
import runpy


runpy.run_path(
    Path(__file__).with_name("tangent_zero_crossings_day3.py"),
    run_name="__main__",
)
