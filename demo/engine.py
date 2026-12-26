import importlib
import json
import sqlite3

WORKFLOWS = {
    "inventory": "workflows.inventory",
}


def execute_batch(db_path, site, batch_id, workflow):
    if workflow not in WORKFLOWS:
        raise ValueError("Unknown workflow")

    module = importlib.import_module(WORKFLOWS[workflow])

    connection = sqlite3.connect(db_path)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS batches (
                site TEXT NOT NULL,
                batch_id TEXT NOT NULL,
                workflow TEXT NOT NULL,
                result TEXT NOT NULL,
                PRIMARY KEY (site, batch_id, workflow)
            )
        """)

        connection.commit()
        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute(
            "SELECT result FROM batches "
            "WHERE site=? AND batch_id=? AND workflow=?",
            (site, batch_id, workflow),
        ).fetchone()

        if existing:
            connection.commit()
            return {
                "status": "SKIPPED",
                "records": json.loads(existing[0]),
            }

        records = module.run()
        unique = {}

        for record in records:
            unique.setdefault(record["id"], record)

        result = list(unique.values())

        connection.execute(
            "INSERT INTO batches VALUES (?, ?, ?, ?)",
            (site, batch_id, workflow, json.dumps(result)),
        )

        connection.commit()

        return {
            "status": "COMPLETED",
            "records": result,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
