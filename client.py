"""Google Gemini API client initialization."""

from google import genai
from config import Config


class APIClient:
    """Wrapper for Google Gemini API client."""

    def __init__(self, config: Config):
        """
        Initialize API client with configuration.

        Args:
            config: Configuration object
        """
        self.config = config
        self.client = genai.Client()
        self.model_name = config.model_name

    def get_client(self) -> genai.Client:
        """
        Get the underlying Gemini client.

        Returns:
            Gemini client instance
        """
        return self.client

    def get_model_name(self) -> str:
        """
        Get the configured model name.

        Returns:
            Model name string
        """
        return self.model_name
