import os
import sys
from loguru import logger

def setup_logger():
    os.makedirs("logs", exist_ok=True)
    logger.remove()
    logger.add(sys.stdout, colorize=True, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | {message}")
    logger.add("logs/app.log", rotation="500 KB", retention="10 days", level="INFO", enqueue=True)
    return logger
