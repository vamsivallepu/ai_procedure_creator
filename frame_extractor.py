"""Frame extraction module for video processing."""

import cv2
from pathlib import Path
from typing import List, Dict, Any

from config import Config
from utils import timestamp_to_seconds, seconds_to_timestamp
from constants import FRAME_IMAGE_FORMAT


class FrameExtractor:
    """Extracts frames from video files."""

    def __init__(self, config: Config):
        """
        Initialize frame extractor.

        Args:
            config: Configuration object
        """
        self.config = config

    def extract_frames(
        self,
        video_path: str,
        output_dir: Path,
        interval_seconds: int = None
    ) -> List[Dict[str, Any]]:
        """
        Extract frames from video at regular intervals.

        Args:
            video_path: Path to video file
            output_dir: Directory to save extracted frames
            interval_seconds: Interval between frames in seconds (uses config default if None)

        Returns:
            List of dictionaries containing frame information:
                - frame_number: Sequential frame number
                - filename: Frame filename
                - timestamp: Timestamp in MM:SS format
                - video_frame: Original video frame number

        Raises:
            ValueError: If video cannot be opened
        """
        if interval_seconds is None:
            interval_seconds = self.config.frame_extraction_interval

        # Ensure output directory exists
        output_dir.mkdir(parents=True, exist_ok=True)

        # Open video
        capture = cv2.VideoCapture(video_path)
        if not capture.isOpened():
            raise ValueError(f"Unable to open video: {video_path}")

        fps = capture.get(cv2.CAP_PROP_FPS)
        total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_interval = int(interval_seconds * fps)

        print(f"Extracting frames from {video_path}")
        print(f"Video FPS: {fps}, Total frames: {total_frames}")
        print(f"Extracting every {interval_seconds} seconds (every {frame_interval} frames)")

        extracted_frames = []
        frame_count = 0
        current_frame = 0

        while current_frame < total_frames:
            capture.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
            ret, frame = capture.read()

            if not ret:
                print(f"Unable to extract frame at position {current_frame}")
                break

            # Save frame
            frame_filename = f"frame_{frame_count}.{FRAME_IMAGE_FORMAT}"
            frame_path = output_dir / frame_filename
            cv2.imwrite(str(frame_path), frame)

            # Calculate timestamp
            timestamp_seconds = current_frame / fps
            timestamp_str = seconds_to_timestamp(timestamp_seconds)

            extracted_frames.append({
                "frame_number": frame_count,
                "filename": frame_filename,
                "timestamp": timestamp_str,
                "video_frame": current_frame
            })

            frame_count += 1
            current_frame += frame_interval

        capture.release()
        print(f"Extracted {frame_count} frames to {output_dir}")

        return extracted_frames

    def extract_screenshots(
        self,
        video_path: str,
        output_dir: Path,
        steps: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Extract screenshots at specific timestamps for each step.

        Args:
            video_path: Path to video file
            output_dir: Directory to save screenshots
            steps: List of step dictionaries with 'timestamp' and 'step_number' fields

        Returns:
            List of screenshot filenames

        Raises:
            ValueError: If video cannot be opened
        """
        # Ensure output directory exists
        output_dir.mkdir(parents=True, exist_ok=True)

        # Open video
        capture = cv2.VideoCapture(video_path)
        if not capture.isOpened():
            raise ValueError(f"Unable to open video: {video_path}")

        fps = capture.get(cv2.CAP_PROP_FPS)
        screenshot_paths = []

        print(f"Extracting screenshots for {len(steps)} steps")

        for step in steps:
            timestamp = step.get("timestamp")
            step_num = step.get("step_number")

            if not timestamp:
                print(f"Warning: Step {step_num} has no timestamp, skipping")
                continue

            try:
                time_seconds = timestamp_to_seconds(timestamp)
                frame_number = int(time_seconds * fps)

                capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
                ret, frame = capture.read()

                if ret:
                    screenshot_filename = f"step_{step_num}.{FRAME_IMAGE_FORMAT}"
                    screenshot_path = output_dir / screenshot_filename

                    cv2.imwrite(str(screenshot_path), frame)
                    screenshot_paths.append(screenshot_filename)

                    print(f"Step {step_num}: {screenshot_filename} saved successfully")
                else:
                    print(f"Failed to extract screenshot for step {step_num}")
            except Exception as e:
                print(f"Error extracting screenshot for step {step_num}: {e}")

        capture.release()
        print(f"Extracted {len(screenshot_paths)} screenshots to {output_dir}")

        return screenshot_paths
