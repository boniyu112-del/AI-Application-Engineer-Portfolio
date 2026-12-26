from pathlib import Path
from tempfile import TemporaryDirectory
from engine import execute_batch


def main():
    with TemporaryDirectory() as directory:
        database = Path(directory) / "demo.db"

        first = execute_batch(
            database, "SITE-A", "BATCH-001", "inventory"
        )

        repeated = execute_batch(
            database, "SITE-A", "BATCH-001", "inventory"
        )

        independent = execute_batch(
            database, "SITE-B", "BATCH-001", "inventory"
        )

        print("First execution:", first)
        print("Repeated execution:", repeated)
        print("Independent site:", independent)


if __name__ == "__main__":
    main()
