# AI Procedure Creator

This project uses Google's Gemini AI model to automatically generate step-by-step documentation from video tutorials. It analyzes video content, extracts key steps, matches frames to steps, and creates a markdown document with screenshots for each step.

## Features

- **Video analysis using Gemini AI** - Automatically extracts procedure steps from videos
- **Configurable frame extraction** - Extract frames at customizable intervals
- **Intelligent frame-to-step matching** - AI-powered matching of frames to procedure steps
- **Markdown documentation generation** - Creates professional documentation with embedded images
- **Fully configurable** - All settings managed through YAML configuration
- **Modular architecture** - Clean, maintainable code structure
- **Command-line interface** - Easy to use with flexible options

## Prerequisites

- Python 3.12 or higher
- Google Gemini AI API access
- OpenCV for video processing

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai_procedure_creator
   ```

2. **Create a `.env` file with your Google Gemini AI API credentials**
   ```bash
   # .env file
   GOOGLE_API_KEY=your_api_key_here
   ```

3. **Install dependencies**
   ```bash
   # Using uv (recommended)
   uv sync

   # Or using pip
   pip install -e .
   ```

## Configuration

The application is configured through `config.yaml`. You can customize:

### Model Configuration
- `model.name` - AI model to use (default: "gemini-2.5-flash")
- `model.upload_polling_interval` - Polling interval for file uploads (default: 5 seconds)

### Video Processing
- `video.frame_extraction_interval` - Seconds between frame extractions (default: 2)
- `video.default_input_path` - Default video file path (default: "video.mp4")

### Output Directories
- `output.frames_directory` - Where to save extracted frames (default: "./frames/")
- `output.screenshots_directory` - Where to save screenshots (default: "./screenshots/")
- `output.default_document_path` - Default output markdown path (default: "procedure.md")

### Prompts
- `prompts.video_analysis` - Prompt template for video analysis
- `prompts.frame_matching` - Prompt template for frame-to-step matching

**Example config.yaml:**
```yaml
model:
  name: "gemini-2.5-flash"
  upload_polling_interval: 5

video:
  frame_extraction_interval: 2
  default_input_path: "video.mp4"

output:
  frames_directory: "./frames/"
  screenshots_directory: "./screenshots/"
  default_document_path: "procedure.md"
```

## Usage

### Basic Usage

Process a video using default settings from config:
```bash
python main.py
```

Process a specific video:
```bash
python main.py path/to/your/video.mp4
```

### Command-Line Options

```bash
python main.py [video] [options]

Arguments:
  video                 Path to the video file (optional, uses config default)

Options:
  -o, --output PATH     Output markdown file path (defaults to config value)
  -c, --config PATH     Path to configuration file (default: config.yaml)
  -s, --save-intermediate  Save intermediate JSON results
  -h, --help           Show help message
```

### Examples

```bash
# Process video with custom output path
python main.py tutorial.mp4 -o documentation.md

# Save intermediate JSON results for debugging
python main.py tutorial.mp4 -s

# Use custom configuration file
python main.py tutorial.mp4 -c custom_config.yaml
```

## Project Structure

```
ai_procedure_creator/
├── main.py                    # Main application entry point
├── config.py                  # Configuration management
├── config.yaml                # Configuration file
├── client.py                  # API client wrapper
├── video_analyzer.py          # Video analysis module
├── frame_extractor.py         # Frame extraction module
├── frame_matcher.py           # Frame-to-step matching module
├── markdown_generator.py      # Documentation generation module
├── utils.py                   # Utility functions
├── constants.py               # Application constants
├── .env                       # Environment variables (API keys)
├── pyproject.toml            # Project metadata and dependencies
├── frames/                   # Extracted video frames (auto-created)
├── screenshots/              # Final screenshots (auto-created)
└── README.md                 # This file
```

## How It Works

The application follows a four-step process:

1. **Video Analysis** (`video_analyzer.py`)
   - Uploads video to Gemini AI
   - Extracts step-by-step procedure with descriptions
   - Returns structured JSON with steps

2. **Frame Extraction** (`frame_extractor.py`)
   - Extracts frames at configured intervals (default: every 2 seconds)
   - Saves frames with timestamps
   - Creates frame metadata for matching

3. **Frame Matching** (`frame_matcher.py`)
   - Uses AI to analyze all extracted frames
   - Matches the best frame to each procedure step
   - Provides reasoning for each match

4. **Documentation Generation** (`markdown_generator.py`)
   - Creates markdown document with title and steps
   - Embeds matched frames as screenshots
   - Includes step descriptions and timestamps

## Module Documentation

### `AIProcedureGenerator` (main.py)
Main application class that orchestrates the entire workflow.

**Key Methods:**
- `generate_documentation(video_path, output_path, save_intermediate)` - Complete workflow

### `VideoAnalyzer` (video_analyzer.py)
Handles video upload and AI-based step extraction.

**Key Methods:**
- `analyze_video(video_path)` - Returns dict with title and steps

### `FrameExtractor` (frame_extractor.py)
Extracts frames from videos at specified intervals.

**Key Methods:**
- `extract_frames(video_path, output_dir, interval_seconds)` - Returns list of frame info
- `extract_screenshots(video_path, output_dir, steps)` - Extract frames at specific timestamps

### `FrameMatcher` (frame_matcher.py)
Matches extracted frames to procedure steps using AI.

**Key Methods:**
- `match_frames_to_steps(steps, frames, frames_dir)` - Returns matched steps
- `merge_steps_with_frames(steps, matched_result)` - Merges frame info into steps

### `MarkdownGenerator` (markdown_generator.py)
Generates markdown documentation from steps.

**Key Methods:**
- `generate_markdown_with_frames(title, steps_with_frames, frames_dir, output_path)` - Creates markdown file

## Output Format

The generated markdown document includes:
- **Title** - Descriptive title from video analysis
- **Step-by-step instructions** - Numbered steps with detailed descriptions
- **Visual aids** - Embedded frames showing each step
- **Timestamps** - Time references for each step
- **Match reasoning** - Explanation of why each frame was selected

## Troubleshooting

### Common Issues

1. **"Configuration file not found"**
   - Ensure `config.yaml` exists in the project directory
   - Use `-c` option to specify a custom config path

2. **"Video file not found"**
   - Check the video path is correct
   - Ensure the file exists and is readable

3. **API errors**
   - Verify your `.env` file contains a valid `GOOGLE_API_KEY`
   - Check your API quota and permissions

4. **Frame extraction fails**
   - Ensure OpenCV is properly installed
   - Check video file is not corrupted
   - Verify video format is supported by OpenCV

## Development

### Adding Custom Prompts

Edit `config.yaml` to customize the AI prompts:

```yaml
prompts:
  video_analysis: |
    Your custom video analysis prompt here...

  frame_matching: |
    Your custom frame matching prompt here...
    Use {steps_text} and {frames_text} placeholders.
```

### Extending Functionality

The modular architecture makes it easy to extend:
- Add new analyzers in separate modules
- Create custom frame extraction strategies
- Implement different output formats (PDF, HTML, etc.)
- Add preprocessing or post-processing steps

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
