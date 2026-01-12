# Silent Operator

Automated sleep and relaxation video generation pipeline.

## Overview

Silent Operator generates long-form educational videos perfect for sleep, relaxation, and background ambiance. The pipeline:

1. Generates 101 facts about a topic using AI
2. Synthesizes natural-sounding narration using Kokoro TTS
3. Retrieves relevant images from Pexels
4. Assembles everything into a polished video with FFmpeg
5. Optionally uploads to YouTube

## Features

- **AI-Powered Script Generation**: Creates 101 engaging facts about any topic
- **High-Quality TTS**: Uses Kokoro TTS with natural voices (am_michael)
- **Automatic Visual Retrieval**: Fetches relevant images from Pexels
- **Professional Video Assembly**: Ken Burns effects, smooth transitions
- **YouTube Integration**: Automatic upload with metadata

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Download Kokoro TTS models:
   - Place `kokoro-v1.0.onnx` in `sleep_pipeline/models/`
   - Place `voices-v1.0.bin` in `sleep_pipeline/models/`

3. Create `.env` file:
```
OPENAI_API_KEY=your_key_here
PEXELS_API_KEY=your_key_here
```

4. For YouTube upload, set up OAuth credentials:
   - Download from Google Cloud Console
   - Save as `youtube_credentials.json`

## Usage

```bash
python sleep_pipeline/main_pipeline.py --topic "Space"
```

Options:
- `--topic`: Topic for video generation (required)
- `--resume`: Resume from last checkpoint
- `--no-upload`: Skip YouTube upload

## Pipeline Modules

- **Module 1**: Script Generator - Creates JSON script with facts
- **Module 2**: Audio Synthesis - Kokoro TTS with text sanitization
- **Module 3**: Visual Retrieval - Fetches images from Pexels
- **Module 4**: FFmpeg Assembly - Creates final video
- **Module 5**: Metadata Generator - Creates YouTube metadata
- **Module 6**: YouTube Upload - Uploads to YouTube

## Requirements

- Python 3.8+
- FFmpeg (must be in PATH)
- Kokoro TTS models
- OpenAI API key
- Pexels API key (optional, for images)

## License

MIT
