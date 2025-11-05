"""Frame-to-step matching module using AI."""

from pathlib import Path
from typing import List, Dict, Any

from google.genai import types

from client import APIClient
from config import Config
from utils import format_steps_text, format_frames_text, parse_json_response
from constants import FRAME_MIME_TYPE


class FrameMatcher:
    """Matches extracted frames to procedure steps using AI."""

    def __init__(self, api_client: APIClient, config: Config):
        """
        Initialize frame matcher.

        Args:
            api_client: API client instance
            config: Configuration object
        """
        self.client = api_client.get_client()
        self.model_name = api_client.get_model_name()
        self.config = config

    def _load_frames(self, frames: List[Dict[str, Any]], frames_dir: Path) -> List[Dict[str, Any]]:
        """
        Load frame images from disk.

        Args:
            frames: List of frame information dictionaries
            frames_dir: Directory containing frame images

        Returns:
            List of dictionaries containing frame data and metadata
        """
        uploaded_frames = []

        for frame_info in frames:
            frame_path = frames_dir / frame_info['filename']

            try:
                with open(frame_path, 'rb') as f:
                    frame_bytes = f.read()

                uploaded_frames.append({
                    "data": frame_bytes,
                    "mime_type": FRAME_MIME_TYPE,
                    "frame_info": frame_info
                })
            except Exception as e:
                print(f"Warning: Failed to load frame {frame_info['filename']}: {e}")

        return uploaded_frames

    def match_frames_to_steps(
        self,
        steps: List[Dict[str, Any]],
        frames: List[Dict[str, Any]],
        frames_dir: Path
    ) -> Dict[str, Any]:
        """
        Match extracted frames to procedure steps using AI.

        Args:
            steps: List of step dictionaries from video analysis
            frames: List of frame information dictionaries
            frames_dir: Directory containing frame images

        Returns:
            Dictionary containing matched_steps with frame assignments

        Raises:
            ValueError: If frame matching fails
        """
        print(f"Matching {len(frames)} frames to {len(steps)} steps...")

        # Load frame images
        uploaded_frames = self._load_frames(frames, frames_dir)

        if not uploaded_frames:
            raise ValueError("No frames could be loaded for matching")

        # Format step and frame information for prompt
        steps_text = format_steps_text(steps)
        frames_text = format_frames_text(frames)

        # Get prompt template from config
        prompt_template = self.config.frame_matching_prompt
        prompt = prompt_template.format(
            steps_text=steps_text,
            frames_text=frames_text
        )

        # Prepare content with all frames and prompt
        content_parts = []

        for frame_data_dict in uploaded_frames:
            content_parts.append(
                types.Part.from_bytes(
                    data=frame_data_dict['data'],
                    mime_type=frame_data_dict['mime_type']
                )
            )

        content_parts.append(prompt)

        # Generate frame-to-step matches
        print("Analyzing frames with AI to match steps...")
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=content_parts
        )

        # Parse response
        try:
            result = parse_json_response(response.text)
            matched_steps = result.get('matched_steps', [])
            print(f"Successfully matched {len(matched_steps)} frames to steps")
            return result
        except Exception as e:
            print(f"Error parsing frame matching response: {e}")
            print(f"Raw response: {response.text}")
            raise ValueError(f"Failed to match frames to steps: {e}")

    def merge_steps_with_frames(
        self,
        steps: List[Dict[str, Any]],
        matched_result: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Merge original steps with matched frame information.

        Args:
            steps: Original list of steps
            matched_result: Result from match_frames_to_steps containing matched_steps

        Returns:
            List of steps with added frame information
        """
        matched_steps = matched_result.get('matched_steps', [])

        # Create a mapping of step_number to frame info
        step_to_frame = {}
        for match in matched_steps:
            step_num = match.get('step_number')
            if step_num:
                step_to_frame[step_num] = {
                    'frame_number': match.get('frame_number'),
                    'frame_filename': match.get('frame_filename'),
                    'match_reason': match.get('reason')
                }

        # Merge frame info into steps
        merged_steps = []
        for step in steps:
            step_num = step.get('step_number')
            merged_step = step.copy()

            if step_num in step_to_frame:
                merged_step.update(step_to_frame[step_num])

            merged_steps.append(merged_step)

        return merged_steps
