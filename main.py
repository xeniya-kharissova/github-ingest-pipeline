import logging

from src.config import load_github_token
from src.logger import logs_config

logger = logging.getLogger(__name__)
if __name__ == "__main__":
    logs_config()
    load_github_token()
