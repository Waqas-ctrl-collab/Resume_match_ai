from pathlib import Path
from src.matcher.data_gen import generate_dataset


def test_dataset_reproducibility():
    generate_dataset(seed=42)

    files = [
        Path("data/synthetic/candidates.csv"),
        Path("data/synthetic/jobs.csv"),
        Path("data/synthetic/applications.csv")
    ]

    first_run = [file.read_bytes() for file in files]

    generate_dataset(seed=42)

    second_run = [file.read_bytes() for file in files]

    assert first_run == second_run