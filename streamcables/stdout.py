from datetime import datetime

from .logger import logging


def publish(info):
    print()
    print(datetime.now().astimezone())
    print("Now playing:", info["now"])


def register():
    logging.info("[stdout] writer registered.")
    return publish
