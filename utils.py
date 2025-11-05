"""Utility functions for AI Procedure Creator."""

import json
from typing import Any, Dict
from constants import JSON_CODE_BLOCK_START, CODE_BLOCK_START, CODE_BLOCK_END


def timestamp_to_seconds(timestamp: str) -> float:
    """
    Convert timestamp string to seconds.

    Args:
        timestamp: Timestamp in format MM:SS or HH:MM:SS

    Returns:
        Time in seconds

    Raises:
        ValueError: If timestamp format is invalid
    """
    parts = timestamp.split(":")

    if len(parts) == 2:  # MM:SS
        minutes, seconds = map(float, parts)
        return minutes * 60 + seconds

    elif len(parts) == 3:  # HH:MM:SS
        hours, minutes, seconds = map(float, parts)
        return hours * 3600 + minutes * 60 + seconds

    else:
        raise ValueError(f"Invalid timestamp format: {timestamp}. Expected MM:SS or HH:MM:SS")


def seconds_to_timestamp(seconds: float) -> str:
    """
    Convert seconds to timestamp string in MM:SS format.

    Args:
        seconds: Time in seconds

    Returns:
        Timestamp string in MM:SS format
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def clean_json_response(response_text: str) -> str:
    """
    Clean JSON response text by removing markdown code blocks.

    Args:
        response_text: Raw response text that may contain markdown code blocks

    Returns:
        Cleaned JSON string
    """
    text = response_text.strip()

    # Remove ```json prefix
    if text.startswith(JSON_CODE_BLOCK_START):
        text = text[len(JSON_CODE_BLOCK_START):]

    # Remove ``` prefix
    if text.startswith(CODE_BLOCK_START):
        text = text[len(CODE_BLOCK_START):]

    # Remove ``` suffix
    if text.endswith(CODE_BLOCK_END):
        text = text[:-len(CODE_BLOCK_END)]

    return text.strip()


def parse_json_response(response_text: str) -> Dict[str, Any]:
    """
    Parse JSON response after cleaning markdown code blocks.

    Args:
        response_text: Raw response text

    Returns:
        Parsed JSON as dictionary

    Raises:
        json.JSONDecodeError: If response is not valid JSON
        ValueError: If response parsing fails
    """
    cleaned_text = clean_json_response(response_text)

    try:
        return json.loads(cleaned_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response: {e}\nResponse text: {cleaned_text}")


def format_steps_text(steps: list) -> str:
    """
    Format steps list into readable text for prompts.

    Args:
        steps: List of step dictionaries

    Returns:
        Formatted steps text
    """
    return "\n".join([
        f"Step {step['step_number']}: {step['description']}"
        for step in steps
    ])


def format_frames_text(frames: list) -> str:
    """
    Format frames list into readable text for prompts.

    Args:
        frames: List of frame dictionaries

    Returns:
        Formatted frames text
    """
    return "\n".join([
        f"Frame {frame['frame_number']}: {frame['filename']} (timestamp: {frame['timestamp']})"
        for frame in frames
    ])
