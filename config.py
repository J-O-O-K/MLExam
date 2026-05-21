import os
from dotenv import load_dotenv


load_dotenv()


MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-latest")


def validate_config() -> None:
    """
    Checks that required environment variables exist.
    """
    if not MISTRAL_API_KEY:
        raise ValueError(
            "Missing MISTRAL_API_KEY. Add it to your .env file."
        )