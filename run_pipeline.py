
import subprocess
import sys

# import os

# os.environ["DBT_ENGINE_MANAGE_STATE"] = "false"

import snowflake.connector
from dbt.cli.main import dbtRunner

from logger_config import setup_logger

logger = setup_logger("pipeline")

try:
    logger.info("Pipeline execution started")

    # 1. Extract incremental gold price data
    logger.info("Starting incremental extraction")

    subprocess.run(
        [sys.executable, "incremental_extract_gold.py"],
        check=True
    )

    # 2. Load data into Snowflake RAW
    logger.info("Starting Snowflake ingestion")

    subprocess.run(
        [sys.executable, "load_gold.py"],
        check=True
    )

    # 3. Run dbt transformations and tests
    # Uses our MFA-enabled dbt launcher
    logger.info("Starting dbt transformations")

    subprocess.run(
        [sys.executable, "run_gold_build.py"],
        check=True
    )

    logger.info("Pipeline completed successfully")

except subprocess.CalledProcessError:
    logger.exception("A pipeline step failed")
    raise

except Exception:
    logger.exception("Unexpected pipeline failure")
    raise
