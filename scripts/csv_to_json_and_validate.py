# scripts/csv_to_json_and_process.py
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # project root

DATA = [
    ("adventures", "adventures_template.csv"),
    ("beaches", "beaches_template.csv"),
    ("cultural_villages", "cultural_villages_template.csv"),
    ("historical_sites", "historical_sites_template.csv"),
    ("national_parks", "national_parks_template.csv"),
    ("urban_activites", "urban_activites_template.csv"),
    ("viewpoints", "viewpoints_template.csv"),
    ("waterfalls", "waterfalls_template.csv"),
]

def run(cmd):
    print("Running:", " ".join(cmd))
    print()
    subprocess.run(cmd, check=True)

def main():
    for name, csv_file in DATA:
        csv_path = ROOT / "data" / "raw" / csv_file
        json_path = ROOT / "data" / "processed" / f"{name}.json"

        # CSV → JSON
        run([
            "python",
            str(ROOT / "scripts" / "csv_to_json.py"),
            str(csv_path),
            str(json_path),
        ])

        # Validate JSON
        run([
            "python",
            str(ROOT / "scripts" / "validate_json.py"),
            str(json_path),
        ])

if __name__ == "__main__":
    main()