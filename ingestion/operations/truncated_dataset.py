import logging
import os
from pathlib import Path

from django.db import models

from ingestion.file_ingestion import _upload_data_as_file
from ingestion.metrics_interface.interface import MetricsAPIInterface
from ingestion.operations.concurrency import run_with_multiple_processes
from metrics.api.settings import ROOT_LEVEL_BASE_DIR

"""
This file contains operation-like (write) functionality for interacting with the database layer.
This shall only include functionality which is used to write to the database.

NOTE: This contains the functionality used to seed the database with the truncated test dataset only
"""

logger = logging.getLogger(__name__)

default_content = """# Add directories here

# Within the directory (existing source data)
## 'source_data'

# Relative to home directory
## '~/my_source_data/measles'

# Relative to this directory
## '../my_data_directory/lead'
"""

target_file = ".source_data"

def _gather_test_data_source_file_paths() -> list[Path]:

    base_dir = Path(ROOT_LEVEL_BASE_DIR)
    config_file = base_dir / target_file

    if (not config_file.exists()):
        config_file.parent.mkdir(parents=True, exist_ok=True)
        config_file.write_text(default_content, encoding="utf-8")
        print(f"Created default file: {config_file}")

    # Default to the existing source data
    # incase .source_data is empty
    directories = [f"{ROOT_LEVEL_BASE_DIR}/source_data"]

    if config_file.is_file():
        for line in config_file.read_text(encoding="utf-8").splitlines():
            clean_line = line.strip()
            if not clean_line or clean_line.startswith("#"):
                continue

            # Handle ~
            raw_path = Path(clean_line).expanduser()

            # Resolve "../"
            target_dir = (
                raw_path.resolve()
                if raw_path.is_absolute()
                else (base_dir / raw_path).resolve()
            )
            directories.append(target_dir)

    json_files = []
    for directory in dict.fromkeys(directories):
        print(f"Truncating {directory}")
        dir_path = Path(directory)
        if dir_path.is_dir():
            json_files.extend(dir_path.glob("*.json"))

    return json_files


def collect_all_metric_model_managers() -> tuple[models.Manager, ...]:
    """Collects all model managers associated with the metrics app"""
    return (
        MetricsAPIInterface.get_core_headline_manager(),
        MetricsAPIInterface.get_api_headline_manager(),
        MetricsAPIInterface.get_core_timeseries_manager(),
        MetricsAPIInterface.get_api_timeseries_manager(),
        MetricsAPIInterface.get_metric_manager(),
        MetricsAPIInterface.get_metric_group_manager(),
        MetricsAPIInterface.get_age_manager(),
        MetricsAPIInterface.get_geography_manager(),
        MetricsAPIInterface.get_geography_type_manager(),
        MetricsAPIInterface.get_stratum_manager(),
        MetricsAPIInterface.get_topic_manager(),
        MetricsAPIInterface.get_theme_manager(),
        MetricsAPIInterface.get_sub_theme_manager(),
    )


def clear_metrics_tables() -> None:
    """Deletes all records in the metric tables

    Notes:
        This deletes all records in the following tables:
            - Theme
            - SubTheme
            - Topic
            - Metric
            - MetricGroup
            - Geography
            - GeographyType
            - Age
            - Sex
            - Stratum
            - CoreHeadline
            - APIHeadline
            - CoreTimeSeries
            - APITimeSeries

    Returns:
         None

    """
    model_managers: tuple[models.Manager] = collect_all_metric_model_managers()

    for model_manager in model_managers:
        logger.info("Deleting records of %s", model_manager.model.__name__)
        model_manager.all().delete()

    logger.info("Completed deleting existing metrics records")


def upload_truncated_test_data(*, multiprocessing_enabled: bool = True) -> None:
    """Uploads the truncated test data set to the database after clearing existing metrics records

    Args:
        multiprocessing_enabled: Whether to upload the truncated test data
            by making use of N processes on the current machine.
            Whereby the N == No. of cores on the current machine.
            Otherwise, upload synchronously.

    Notes:
        This will create records for all `CoreHeadline`, `CoreTimeSeries`
        and `APITimeSeries` tables as well as all supporting core models.

        Upload will continue even if 1 file fails to be uploaded.

        Existing metrics records will be deleted prior to the upload commencing.

    Returns:
        None

    """
    clear_metrics_tables()

    test_source_data_file_paths: list[Path] = _gather_test_data_source_file_paths()

    if multiprocessing_enabled:
        run_with_multiple_processes(
            upload_function=_upload_data_as_file, items=test_source_data_file_paths
        )
    else:
        for test_source_data_file_path in test_source_data_file_paths:
            _upload_data_as_file(filepath=test_source_data_file_path)

    logger.info("Completed truncated dataset upload")
