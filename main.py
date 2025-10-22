from google.genai import types
from google import genai

# from google.genai import

import cv2
import os
import dotenv
import json
import time
from pathlib import Path

dotenv.load_dotenv()


class AIProcedureGenerator:

    def __init__(self):
        self.client = genai.Client()
        self.model_name = "gemini-2.5-flash"

    def analyse_video(self, video_path):

        my_video = self.client.files.upload(file=video_path)

        print(my_video.state)
        while my_video.state.name != "ACTIVE":
            print("Still uploading the video", my_video.state.name)
            time.sleep(5)
            my_video = self.client.files.get(name=my_video.name)
        print("Video upload completed !!")

        prompt = """Analyse this video tutorial carefully and create a step-by-step procedure document. 
        For each distinct step you identify in the video:
        1. Provide a clear, concise description of what's happening. 
        2. Make the description detailed and actionable. 

        Return your response as a JSON object with the following structure:
        {
            "title" : "A desciptive title for this tutorial",
            "steps" : [
                {
                    "step_number" : 1,
                    "description" : "Detailed description of the step",
                }
            ]
        }

        Focus on capturing the key actions and transitions in the video. Each step should be actionable and clear.
        """
        response = self.client.models.generate_content(
            model=self.model_name, contents=[my_video, prompt]
        )

        response_text = response.text.strip()

        if response_text.startswith("```json"):
            response_text = response_text[7:]

        if response_text.startswith("```"):
            response_text = response_text[3:]

        if response_text.endswith("```"):
            response_text = response_text[:-3]

        try:
            result = json.loads(response_text)

        except Exception as e:
            print(e)
            return -1
        return result

    def timestamp_to_secs(self, timestamp):
        parts = timestamp.split(":")

        if len(parts) == 2:  # MM:SS
            minutes, seconds = map(float, parts)
            return minutes * 60 + seconds

        elif len(parts) == 3:  ## HH:MM:SS
            hours, minutes, seconds = map(float, parts)
            return hours * 3600 + minutes * 60 + seconds

        else:
            raise ValueError("Improper timestam")

    def extract_screenshots(self, video_path, output_dir, steps):
        capture = cv2.VideoCapture(video_path)
        if not capture.isOpened():
            raise ValueError("Unable to open and process the video")

        fps = capture.get(cv2.CAP_PROP_FPS)
        screenshot_paths = []

        for step in steps:
            timestamp = step["timestamp"]
            step_num = step["step_number"]

            time_seconds = self.timestamp_to_secs(timestamp)
            frame_number = int(time_seconds * fps)

            capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = capture.read()

            if ret:
                screenshot_filename = f"step_{step_num}.png"
                screenshot_path = output_dir + screenshot_filename

                cv2.imwrite(str(screenshot_path), frame)
                screenshot_paths.append(screenshot_filename)

                print(f"Step {step_num}: {screenshot_filename} saved successfully")
            else:
                print(f"Faild to extract the screenshot of the step {step_num}")

        capture.release()
        return screenshot_paths
    
    def extract_frames(self, video_path, output_dir, interval_seconds):
        capture = cv2.VideoCapture(video_path)
        if not capture.isOpened():
            raise ValueError("Unable to open and process the video")
        
        fps = capture.get(cv2.CAP_PROP_FPS)
        total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_interval = int(interval_seconds*fps)

        extracted_frames = []
        frame_count = 0
        current_frame = 0

        while current_frame<total_frames:
            capture.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
            ret, frame = capture.read()

            if not ret:
                print("unable to extract the frame ")
                break

            frame_filename = f"frame_{frame_count}.png"
            frame_path = output_dir+frame_filename
            cv2.imwrite(frame_path, frame)

            timestamp_seconds = current_frame/fps
            timestamp_str = f"{int(timestamp_seconds//60):02d}:{int(timestamp_seconds%60):02d}"

            extracted_frames.append({
                "frame_number" : frame_count,
                "filename" : frame_filename,
                "timestamp" : timestamp_str,
                "video_frame": current_frame
            })

            frame_count += 1
            current_frame += frame_interval
        capture.release()
        return extracted_frames

    def match_frames_to_steps(self, steps, frames, video_path, frames_dir):
        
        uploaded_frames = []
        for frame_info in frames:
            frame_path = frames_dir+frame_info['filename']

            with open(frame_path, 'rb') as f:
                frame_bytes = f.read()
            
            uploaded_frames.append({
                "data":frame_bytes,
                "mime_type": "image/png",
                "frame_info" : frame_info
            })
        
        steps_text = "\n".join([
            f"step {step['step_number']} : {step['description']}"
            for step in steps
        ])

        frames_text = "\n".join([
            f"Frame {frame_info['frame_number']}: {frame_info['filename']} (timestamp: {frame_info['timestamp']})"
            for frame_info in frames
        ])

        prompt = f"""You are analysing a sequence of frames extracted from a video tutorial. 
Here are the steps identified in the tutorial:
{steps_text}

Here are the frames available (with their proper & exact timestamps)
{frames_text}

For each step, determine which frame best represents or illustrates that step. 
Return your response as a JSON object with the following structure:
{{
    "matched_steps": [
    {{
        "step_number" : 1,
        "frame_number" : 3,
        "frame_filename" : "frame_3.png",
        "reason" : "proper reason for choosing the frame for this step"
    }}
    ]
}}

Choose the frame that best illustrates each step . If no frame perfectly matches a step, choose the closest one.
"""
        content_parts = []

        for frame_data_dict in uploaded_frames:
            content_parts.append(
                types.Part.from_bytes(
                    data=frame_data_dict['data'],
                    mime_type=frame_data_dict['mime_type']
                )
            )
        
        content_parts.append(prompt)

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=content_parts
        )

        response_text = response.text.strip()

        return response_text

    def generate_markdown(self, result, screenshots_path, document_path):

        title = result["title"]
        steps = result["steps"]

        markdown_content = f"""#{title}

"""
        for i, step in enumerate(steps):
            step_num = step["step_number"]
            description = step["description"]
            time_stamp = step["timestamp"]

            markdown_content += f"## Step {step_num}\n\n"
            markdown_content += f"{description}\n\n"

            markdown_content += f"![{time_stamp}](./screenshots/{screenshots_path[i]} '{title}')\n\n"
            markdown_content += "---\n\n"

        document = Path(document_path)
        document.write_text(markdown_content)
        print("Document create successfully")

    def generate_documentation(self, video_path, document_path):

        result = self.analyse_video(video_path)
        # screenshots_path = self.extract_screenshots(
        #     video_path, "./screenshots/", result["steps"]
        # )

        frames_dir = "./frames/"
        frames = self.extract_frames(video_path, frames_dir, 2)

        steps_with_frames = self.match_frames_to_steps(result["steps"], frames, video_path, frames_dir)
        print(steps_with_frames)

        # self.generate_markdown(result, screenshots_path, "procedure.md")

        # print(result)


def main():
    video_path = "video.mp4"
    document_path = "procedure.md"

    ai_procedure_gen = AIProcedureGenerator()
    ai_procedure_gen.generate_documentation(video_path, document_path)


if __name__ == "__main__":
    main()


# save all the frames 
# frames + steps -> llm -> ask it to find the right frame for each step