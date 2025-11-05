"""Markdown documentation generator."""

from pathlib import Path
from typing import List, Dict, Any


class MarkdownGenerator:
    """Generates markdown documentation from procedure steps."""

    def __init__(self, screenshots_dir: Path = None):
        """
        Initialize markdown generator.

        Args:
            screenshots_dir: Relative path to screenshots directory for markdown links
        """
        self.screenshots_dir = screenshots_dir or Path("./screenshots/")

    def generate_markdown(
        self,
        title: str,
        steps: List[Dict[str, Any]],
        output_path: Path
    ) -> None:
        """
        Generate markdown documentation from steps.

        Args:
            title: Document title
            steps: List of step dictionaries with description and optional frame_filename
            output_path: Path to save the markdown file
        """
        markdown_content = self._build_markdown_content(title, steps)

        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Write markdown file
        output_path.write_text(markdown_content)
        print(f"Markdown document created successfully: {output_path}")

    def _build_markdown_content(self, title: str, steps: List[Dict[str, Any]]) -> str:
        """
        Build markdown content from title and steps.

        Args:
            title: Document title
            steps: List of step dictionaries

        Returns:
            Markdown formatted string
        """
        markdown_lines = [
            f"# {title}",
            "",
            "---",
            ""
        ]

        for step in steps:
            step_num = step.get("step_number", "?")
            description = step.get("description", "No description")
            frame_filename = step.get("frame_filename")
            timestamp = step.get("timestamp", "N/A")

            # Add step header
            markdown_lines.append(f"## Step {step_num}")
            markdown_lines.append("")

            # Add description
            markdown_lines.append(description)
            markdown_lines.append("")

            # Add screenshot if available
            if frame_filename:
                # Copy frame to screenshots directory name
                screenshot_path = self.screenshots_dir / frame_filename
                markdown_lines.append(f"![Step {step_num} - {timestamp}]({screenshot_path})")
                markdown_lines.append("")

            # Add separator
            markdown_lines.append("---")
            markdown_lines.append("")

        return "\n".join(markdown_lines)

    def generate_markdown_with_frames(
        self,
        title: str,
        steps_with_frames: List[Dict[str, Any]],
        frames_dir: Path,
        output_path: Path
    ) -> None:
        """
        Generate markdown using the frames directory directly.

        This method uses frames instead of separate screenshots,
        making it compatible with the frame matching workflow.

        Args:
            title: Document title
            steps_with_frames: List of steps with frame information
            frames_dir: Directory containing frame images
            output_path: Path to save the markdown file
        """
        markdown_lines = [
            f"# {title}",
            "",
            "---",
            ""
        ]

        for step in steps_with_frames:
            step_num = step.get("step_number", "?")
            description = step.get("description", "No description")
            frame_filename = step.get("frame_filename")
            timestamp = step.get("timestamp", "N/A")
            match_reason = step.get("match_reason")

            # Add step header
            markdown_lines.append(f"## Step {step_num}")
            markdown_lines.append("")

            # Add description
            markdown_lines.append(description)
            markdown_lines.append("")

            # Add frame image if available
            if frame_filename:
                frame_path = frames_dir / frame_filename
                markdown_lines.append(f"![Step {step_num} - {timestamp}]({frame_path})")
                markdown_lines.append("")

                # Add matching reason if available
                if match_reason:
                    markdown_lines.append(f"*Frame selected: {match_reason}*")
                    markdown_lines.append("")

            # Add separator
            markdown_lines.append("---")
            markdown_lines.append("")

        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Write markdown file
        output_path.write_text("\n".join(markdown_lines))
        print(f"Markdown document created successfully: {output_path}")
