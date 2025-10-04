import logging
import sys
from .config import settings

def setup_logging():
    level = getattr(logging, settings.log_level.upper(), logging.INFO)
    root = logging.getLogger()
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s %(name)s - %(message)s'
    )
    handler.setFormatter(formatter)
    root.setLevel(level)
    root.addHandler(handler)

setup_logging()
logger = logging.getLogger("multi-channel-hub")
