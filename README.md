# AI Procedure Creator

This project uses Google's Gemini AI model to automatically generate step-by-step documentation from video tutorials. It analyzes video content, extracts key steps, and creates a markdown document with screenshots for each step.

## Features

- Video analysis using Gemini AI
- Automatic frame extraction at specified intervals
- Intelligent frame-to-step matching
- Markdown documentation generation with embedded screenshots
- Support for various video formats

## Prerequisites

- Python 3.x
- Google Gemini AI API access
- Required Python packages:
  - google.genai
  - opencv-python (cv2)
  - python-dotenv
  - pathlib

## Setup

1. Clone the repository
2. Create a `.env` file with your Google Gemini AI API credentials
3. Install the required dependencies:
```bash
pip install google.genai opencv-python python-dotenv
```

## Usage

1. Place your video file in the project directory
2. Update the video path in `main.py` if needed
3. Run the script:
```bash
python main.py
```

The script will:
1. Analyze the video using Gemini AI
2. Extract frames at 2-second intervals
3. Match the most relevant frames to each identified step
4. Generate a markdown document with the procedure

## Project Structure

- `main.py`: Main script containing the `AIProcedureGenerator` class
- `frames/`: Directory where extracted frames are stored
- `screenshots/`: Directory where final step screenshots are saved
- `procedure.md`: Generated documentation file

## Class: AIProcedureGenerator

Main methods:
- `analyse_video()`: Processes the video and generates step-by-step instructions
- `extract_frames()`: Extracts frames from the video at specified intervals
- `match_frames_to_steps()`: Uses AI to match frames to procedure steps
- `generate_markdown()`: Creates the final documentation with embedded images

## Output Format

The generated markdown document includes:
- A descriptive title
- Numbered steps with detailed descriptions
- Screenshots illustrating each step
- Timestamps for each step

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Add your chosen license here]
