import yaml
from pathlib import Path


with open(Path(__file__).resolve().parent / "config.yaml", "r") as file:
    config = yaml.safe_load(file)
