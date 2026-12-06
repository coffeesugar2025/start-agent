import logging

from app.core.config import settings


def setup_logging() -> None:

    logging.basicConfig(
        level=settings.log_level.upper(),

        format=(
            "%(asctime)s "
            "%(levelname)s "
            "%(name)s "
            "%(messaging)s"
        ),

        datefmt="%Y-%m-%d %H:%M:%S",
    )


def get_logger(name: str) -> logging.Logger:

    return logging.getLogger(name)