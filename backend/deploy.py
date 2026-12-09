"""Apply safe, forward-only Alembic migrations before the web server starts.

Legacy databases are stamped at the baseline only when every core table from
that baseline exists. Partial or unknown schemas fail closed for manual review.
"""
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.database import engine

BACKEND_DIR = Path(__file__).resolve().parent
BASELINE_REVISION = "7c77ef4180df"
BASELINE_TABLES = {
    "admins", "categories", "ornaments", "rates", "enquiries", "ornament_media",
}


def main() -> None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    tables = set(inspect(engine).get_table_names())

    if "alembic_version" not in tables:
        existing_core = tables.intersection(BASELINE_TABLES)
        if existing_core and not BASELINE_TABLES.issubset(tables):
            missing = sorted(BASELINE_TABLES - tables)
            raise RuntimeError(
                "Partial legacy schema; refusing to stamp baseline. Missing: "
                + ", ".join(missing)
            )
        if BASELINE_TABLES.issubset(tables):
            print("Complete legacy schema found; stamping Alembic baseline.")
            command.stamp(config, BASELINE_REVISION)
        else:
            print("No application schema found; creating it from migrations.")

    command.upgrade(config, "head")
    print("Database migrations are up to date.")


if __name__ == "__main__":
    main()
