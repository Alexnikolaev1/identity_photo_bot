"""
Централизованный логгер проекта.
"""


import logging

from config import settings



def setup_logger():

    logging.basicConfig(

        level=settings.LOG_LEVEL,

        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        )

    )


    return logging.getLogger(
        "IDENTITY_AI"
    )



logger = setup_logger()