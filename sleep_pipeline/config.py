"""
Configuration file for Silent Operator pipeline.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# TTS Configuration
KOKORO_CONFIG = {
    "enabled": True,
    "voice": "am_michael",
    "model_path": "models/kokoro-v1.0.onnx",
    "voices_path": "models/voices-v1.0.bin",
    "speed": 1.0,
}

OPENAI_TTS_CONFIG = {
    "enabled": False,
    "voice": "onyx",
    "api_key": os.getenv("OPENAI_API_KEY"),
}

# Pipeline Configuration
PIPELINE_CONFIG = {
    "output_dir": "output",
    "assets_dir": "assets",
    "audio_dir": "assets/audio_speech",
    "temp_video_dir": "assets/temp_video",
    "num_facts": 101,
    "fact_duration_seconds": 8,
}

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
YOUTUBE_CLIENT_SECRETS = os.getenv("YOUTUBE_CLIENT_SECRETS", "youtube_credentials.json")
