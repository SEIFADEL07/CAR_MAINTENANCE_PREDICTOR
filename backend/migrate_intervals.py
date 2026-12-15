import sqlite3

from datetime import datetime
from pathlib import Path
from database import get_connection


connection = get_connection()

try:

    # Backup database
    db_file = Path(
        connection.execute("PRAGMA database_list").fetchone()[2]
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    backup_path = db_file.with_name(
        f"backup_{timestamp}.db"
    )

    backup = sqlite3.connect(backup_path)

    try:
        connection.backup(backup)
    finally:
        backup.close()

    print(f"Backup created: {backup_path}")

    # Start migration
    connection.execute("BEGIN IMMEDIATE")

    connection.execute("""
        CREATE TABLE maintenance_intervals_new (
            interval_id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_type TEXT NOT NULL UNIQUE,

            interval_km INTEGER CHECK(interval_km > 0),
            interval_months INTEGER CHECK(interval_months > 0),

            CHECK(
                interval_km IS NOT NULL
                OR interval_months IS NOT NULL
            )
        )
    """)

    # Copy existing records
    connection.execute("""
        INSERT INTO maintenance_intervals_new
        (
            interval_id,
            service_type,
            interval_km,
            interval_months
        )
        SELECT
            interval_id,
            service_type,
            interval_km,
            interval_months
        FROM maintenance_intervals
    """)

    # Replace old table
    connection.execute("""
        DROP TABLE maintenance_intervals
    """)

    connection.execute("""
        ALTER TABLE maintenance_intervals_new
        RENAME TO maintenance_intervals
    """)

    connection.commit()

    print("Migration completed successfully")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()