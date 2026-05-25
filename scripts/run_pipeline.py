import subprocess
import sys


COMMANDS = [
    ["python", "scripts/generate_data.py"],
    ["python", "scripts/load_source_db.py"],
    ["python", "spark_jobs/transform_orders.py"],
    ["python", "scripts/check_data_quality.py"],
]


def run_command(command: list[str]) -> None:
    print(f"Running: {' '.join(command)}")

    result = subprocess.run(command)

    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(command)}")

    print("Done")


def main() -> None:
    for command in COMMANDS:
        run_command(command)

    print("Pipeline finished successfully")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Pipeline failed: {error}")
        sys.exit(1)
