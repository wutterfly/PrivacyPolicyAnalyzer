import logging
from logging import Formatter, Logger
from typing import Literal

LOGGER_NAME = "privacy_policy_analyzer"


class UTF8SafeFormatter(Formatter):
    """Formatter that safely handles UTF-8 encoding issues."""

    def format(self, record):
        if isinstance(record.msg, str):
            record.msg = record.msg.encode("utf-8", errors="ignore").decode("utf-8")
        return super().format(record)


def get_logger(name: str | None = None) -> Logger:
    """
    Get a logger instance for the given module name.
    """
    if name is None:
        return logging.getLogger(LOGGER_NAME)

    if not name.startswith(LOGGER_NAME):
        if "privacy_policy_analyzer" in name:
            name = name[name.index("privacy_policy_analyzer") :]
        else:
            name = f"{LOGGER_NAME}.{name}"

    return logging.getLogger(name)


def set_logging(
    file: str | None = None,
    level: Literal[50, 40, 30, 20, 10] = logging.INFO,
    include_timestamp: bool = False,
):
    """
    Set up logging for the privacy_policy_analyzer package.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)

    logger.handlers.clear()

    if include_timestamp:
        format_str = "%(asctime)s [%(levelname)-8s] %(name)s: %(message)s"
        date_format = "%Y-%m-%d %H:%M:%S"
    else:
        format_str = "[%(levelname)-8s] %(name)s: %(message)s"
        date_format = None

    formatter = UTF8SafeFormatter(format_str, datefmt=date_format)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if file is not None:
        file_handler = logging.FileHandler(file, encoding="utf-8", errors="ignore")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger.propagate = False

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(logging.CRITICAL + 1)
