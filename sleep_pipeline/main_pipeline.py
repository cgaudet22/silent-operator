"""
Main pipeline orchestrator for Silent Operator.
"""
import argparse
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from module1_script_generator import ScriptGenerator
from module2_audio_synthesis import AudioSynthesizer
from module3_visual_retrieval import VisualRetriever
from module4_ffmpeg_assembly import VideoAssembler
from module5_metadata import MetadataGenerator
from module6_youtube_upload import YouTubeUploader
from config import PIPELINE_CONFIG

def load_script(script_path: Path):
    """Load script JSON file."""
    with open(script_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def main():
    parser = argparse.ArgumentParser(description='Silent Operator Pipeline')
    parser.add_argument('--topic', type=str, required=True, help='Topic for video generation')
    parser.add_argument('--resume', action='store_true', help='Resume from last checkpoint')
    parser.add_argument('--no-upload', action='store_true', help='Skip YouTube upload')
    args = parser.parse_args()
    
    output_dir = Path(PIPELINE_CONFIG['output_dir'])
    output_dir.mkdir(exist_ok=True)
    
    script_path = output_dir / 'script.json'
    
    # Module 1: Generate script
    if not args.resume or not script_path.exists():
        print("Module 1: Generating script...")
        generator = ScriptGenerator()
        script = generator.generate_script(args.topic)
        with open(script_path, 'w', encoding='utf-8') as f:
            json.dump(script, f, indent=2)
        print(f"Script saved to {script_path}")
    else:
        print(f"Loading existing script from {script_path}")
        script = load_script(script_path)
    
    # Module 2: Audio synthesis
    print("\nModule 2: Synthesizing audio...")
    audio_synth = AudioSynthesizer()
    audio_synth.process_script(script)
    
    # Module 3: Visual retrieval
    print("\nModule 3: Retrieving visuals...")
    visual_ret = VisualRetriever()
    visual_ret.process_script(script)
    
    # Module 4: Video assembly
    print("\nModule 4: Assembling video...")
    assembler = VideoAssembler()
    video_path = assembler.assemble_video(script)
    print(f"Video saved to {video_path}")
    
    # Module 5: Generate metadata
    print("\nModule 5: Generating metadata...")
    metadata_gen = MetadataGenerator()
    metadata = metadata_gen.generate_metadata(script, args.topic)
    
    # Module 6: YouTube upload (optional)
    if not args.no_upload:
        print("\nModule 6: Uploading to YouTube...")
        uploader = YouTubeUploader()
        uploader.upload_video(video_path, metadata)
    
    print("\nPipeline complete!")

if __name__ == '__main__':
    main()
