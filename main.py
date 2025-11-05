"""AI Procedure Creator - Main application."""

import argparse
import json
from pathlib import Path
import dotenv

from config import load_config
from client import APIClient
from video_analyzer import VideoAnalyzer
from frame_extractor import FrameExtractor
from frame_matcher import FrameMatcher
from markdown_generator import MarkdownGenerator


# Load environment variables
dotenv.load_dotenv()


class AIProcedureGenerator:
    """Main application class for generating procedure documentation from videos."""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize the procedure generator.

        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = load_config(config_path)

        # Ensure output directories exist
        self.config.ensure_directories()

        # Initialize components
        self.api_client = APIClient(self.config)
        self.video_analyzer = VideoAnalyzer(self.api_client, self.config)
        self.frame_extractor = FrameExtractor(self.config)
        self.frame_matcher = FrameMatcher(self.api_client, self.config)
        self.markdown_generator = MarkdownGenerator()

    def generate_documentation(
        self,
        video_path: str,
        output_path: str = None,
        save_intermediate: bool = False
    ) -> None:
        """
        Generate complete documentation from video.

        Args:
            video_path: Path to input video file
            output_path: Path to output markdown file (uses config default if None)
            save_intermediate: Whether to save intermediate JSON results
        """
        if output_path is None:
            output_path = self.config.default_document_path

        print("=" * 60)
        print("AI Procedure Generator - Starting")
        print("=" * 60)

        # Step 1: Analyze video to extract steps
        print("\n[1/4] Analyzing video to extract procedure steps...")
        analysis_result = self.video_analyzer.analyze_video(video_path)

        if save_intermediate:
            json_path = Path("analysis_result.json")
            json_path.write_text(json.dumps(analysis_result, indent=2))
            print(f"Saved analysis result to {json_path}")

        # Extract title and steps
        title = analysis_result.get("title", "Procedure Documentation")
        steps = analysis_result.get("steps", [])

        if not steps:
            print("Error: No steps found in video analysis")
            return

        # Step 2: Extract frames from video
        print("\n[2/4] Extracting frames from video...")
        frames_dir = self.config.frames_directory
        frames = self.frame_extractor.extract_frames(
            video_path,
            frames_dir,
            self.config.frame_extraction_interval
        )

        if save_intermediate:
            frames_json_path = Path("frames_info.json")
            frames_json_path.write_text(json.dumps(frames, indent=2))
            print(f"Saved frames info to {frames_json_path}")

        # Step 3: Match frames to steps
        print("\n[3/4] Matching frames to steps using AI...")
        matched_result = self.frame_matcher.match_frames_to_steps(
            steps,
            frames,
            frames_dir
        )

        if save_intermediate:
            matched_json_path = Path("matched_frames.json")
            matched_json_path.write_text(json.dumps(matched_result, indent=2))
            print(f"Saved matched frames to {matched_json_path}")

        # Merge steps with frame information
        steps_with_frames = self.frame_matcher.merge_steps_with_frames(
            steps,
            matched_result
        )

        # Step 4: Generate markdown documentation
        print("\n[4/4] Generating markdown documentation...")
        output_file = Path(output_path)
        self.markdown_generator.generate_markdown_with_frames(
            title,
            steps_with_frames,
            frames_dir,
            output_file
        )

        print("\n" + "=" * 60)
        print("Documentation generation complete!")
        print(f"Output: {output_file}")
        print("=" * 60)


def main():
    """Main entry point with command-line argument parsing."""
    parser = argparse.ArgumentParser(
        description="Generate step-by-step procedure documentation from video tutorials"
    )

    parser.add_argument(
        "video",
        nargs="?",
        help="Path to the video file (defaults to config value)"
    )

    parser.add_argument(
        "-o", "--output",
        help="Output markdown file path (defaults to config value)"
    )

    parser.add_argument(
        "-c", "--config",
        default="config.yaml",
        help="Path to configuration file (default: config.yaml)"
    )

    parser.add_argument(
        "-s", "--save-intermediate",
        action="store_true",
        help="Save intermediate JSON results"
    )

    args = parser.parse_args()

    try:
        # Initialize generator
        generator = AIProcedureGenerator(config_path=args.config)

        # Determine video path
        video_path = args.video or generator.config.default_video_path

        # Generate documentation
        generator.generate_documentation(
            video_path=video_path,
            output_path=args.output,
            save_intermediate=args.save_intermediate
        )

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
