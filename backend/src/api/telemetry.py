import os
import logging
from azure.monitor.opentelemetry import configure_azure_monitor

logger = logging.getLogger("brand-guardian-telemetry")


def setup_telemetry() -> None:
    # Reduce noisy Azure SDK logs
    logging.getLogger("azure.core.pipeline.policies.http_logging_policy").setLevel(logging.WARNING)
    logging.getLogger("azure.monitor").setLevel(logging.WARNING)
    logging.getLogger("azure").setLevel(logging.WARNING)

    connection_string = (
        os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
        or os.getenv("APPLICATION_INSIGHTS_CONNECTION_STRING")
    )

    if not connection_string or not connection_string.strip():
        logger.warning("Azure Monitor connection string not found. Telemetry is disabled.")
        return

    try:
        configure_azure_monitor(
            connection_string=connection_string,
            logger_name="brand-guardian-tracing",
        )
        logger.info("Azure Monitor tracking enabled and connected.")
    except Exception as e:
        logger.warning(f"Failed to initialize Azure Monitor: {e}")