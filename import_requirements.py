from pathlib import Path


file_path = Path(__file__).resolve().parent / "requirements.txt"

with file_path.open("r", encoding="utf-8") as requirements_file:
    requirements = requirements_file.read().splitlines()