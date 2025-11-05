"""Video analysis module for extracting steps from video tutorials."""

import time
from typing import Dict, Any
from pathlib import Path

from client import APIClient
from config import Config
from constants import FILE_STATE_ACTIVE
from utils import parse_json_response


class VideoAnalyzer:
    """Analyzes video tutorials and extracts step-by-step procedures."""

    def __init__(self, api_client: APIClient, config: Config):
        """
        Initialize video analyzer.

        Args:
            api_client: API client instance
            config: Configuration object
        """
        self.client = api_client.get_client()
        self.model_name = api_client.get_model_name()
        self.config = config
        self.polling_interval = config.upload_polling_interval

    def _upload_video(self, video_path: str):
        """
        Upload video to Gemini API.

        Args:
            video_path: Path to video file

        Returns:
            Uploaded file object

        Raises:
            ValueError: If video upload fails
        """
        print(f"Uploading video: {video_path}")
        video_file = self.client.files.upload(file=video_path)

        print(f"Upload status: {video_file.state}")

        # Wait for video processing to complete
        while video_file.state.name != FILE_STATE_ACTIVE:
            print(f"Processing video... Status: {video_file.state.name}")
            time.sleep(self.polling_interval)
            video_file = self.client.files.get(name=video_file.name)

        print("Video upload and processing completed!")
        return video_file

    def analyze_video(self, video_path: str) -> Dict[str, Any]:
        """
        Analyze video and extract step-by-step procedure.

        Args:
            video_path: Path to video file

        Returns:
            Dictionary containing:
                - title: Tutorial title
                - steps: List of step dictionaries with step_number and description

        Raises:
            ValueError: If video analysis fails or response is invalid
            FileNotFoundError: If video file doesn't exist
        """
        # Validate video file exists
        if not Path(video_path).exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        # Upload video
        video_file = self._upload_video(video_path)

        # Get analysis prompt from config
        prompt = self.config.video_analysis_prompt

        # Analyze video
        print("Analyzing video content...")
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=[video_file, prompt]
        )

        # Parse response
        try:
            result = parse_json_response(response.text)
            print(f"Analysis complete! Found {len(result.get('steps', []))} steps")
            return result
        except Exception as e:
            print(f"Error parsing video analysis response: {e}")
            raise ValueError(f"Failed to analyze video: {e}")
