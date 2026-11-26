from src.client import get_client_request
from src.config import load_github_token
from src.logger import logs_config

if __name__ == "__main__":
    logs_config()
    get_client_request(load_github_token())
