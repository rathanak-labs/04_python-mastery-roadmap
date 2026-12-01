import logging
import os


logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)


def required_setting(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"required configuration missing: {name}")
    return value


logger.info("service starting")
# Never log secret values; load them from the runtime environment/secret manager.
