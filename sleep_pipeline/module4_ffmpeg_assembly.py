"""
Module 4: FFmpeg Video Assembly
Assembles final video from audio and images.
"""
import subprocess
from pathlib import Path
from typing import List, Dict
from config import PIPELINE_CONFIG

def _long_path(path: Path) -> str:
    """Convert Windows path to long-path format."""
    path_str = str(path.resolve())
    if path_str.startswith('\\\\?\\'):
        return path_str
    return f'\\\\?\\{path_str}'

class VideoAssembler:
    def __init__(self):
        self.output_dir = Path(PIPELINE_CONFIG["output_dir"])
        self.audio_dir = Path(PIPELINE_CONFIG["audio_dir"])
        self.images_dir = Path(PIPELINE_CONFIG["assets_dir"]) / "images"
        self.temp_video_dir = Path(PIPELINE_CONFIG["temp_video_dir"])
        self.temp_video_dir.mkdir(parents=True, exist_ok=True)
    
    def create_fact_video(self, fact: Dict, audio_path: Path, image_paths: List[Path]) -> Path:
        """Create video segment for a single fact."""
        fact_id = fact['id']
        duration = fact.get('duration_estimate', 8)
        
        output_path = self.temp_video_dir / f"fact_{fact_id:03d}.mp4"
        
        # Use first image or placeholder
        image_path = image_paths[0] if image_paths else None
        if not image_path or not image_path.exists():
            # Create placeholder
            image_path = self._create_placeholder_image(fact_id)
        
        # Create video with Ken Burns effect
        cmd = [
            'ffmpeg',
            '-loop', '1',
            '-i', _long_path(image_path),
            '-i', _long_path(audio_path),
            '-t', str(duration),
            '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,zoompan=z=1.1:d=125:x=iw/2-(iw/zoom/2):y=ih/2-(ih/zoom/2)',
            '-c:v', 'libx264',
            '-c:a', 'aac',
            '-pix_fmt', 'yuv420p',
            '-shortest',
            '-y',
            _long_path(output_path)
        ]
        
        subprocess.run(cmd, capture_output=True, check=False)
        return output_path
    
    def _create_placeholder_image(self, fact_id: int) -> Path:
        """Create a placeholder image."""
        placeholder_path = self.images_dir / f"placeholder_{fact_id:03d}.jpg"
        # Use FFmpeg to create a solid color image
        cmd = [
            'ffmpeg',
            '-f', 'lavfi',
            '-i', 'color=c=black:s=1920x1080:d=1',
            '-frames:v', '1',
            '-y',
            _long_path(placeholder_path)
        ]
        subprocess.run(cmd, capture_output=True, check=False)
        return placeholder_path
    
    def concatenate_videos(self, video_paths: List[Path], output_path: Path):
        """Concatenate multiple video files."""
        concat_file = output_path.parent / 'concat_list.txt'
        with open(concat_file, 'w', encoding='utf-8') as f:
            for video_path in video_paths:
                f.write(f"file '{_long_path(video_path)}'\n")
        
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', _long_path(concat_file),
            '-c', 'copy',
            '-y',
            _long_path(output_path)
        ]
        
        subprocess.run(cmd, capture_output=True, check=False)
        if concat_file.exists():
            concat_file.unlink()
    
    def assemble_video(self, script: List[Dict]) -> Path:
        """Assemble complete video from script."""
        video_segments = []
        
        for fact in script:
            fact_id = fact['id']
            audio_path = self.audio_dir / f"audio_{fact_id:03d}.wav"
            
            if not audio_path.exists():
                print(f"Warning: Audio not found for fact {fact_id}")
                continue
            
            # Get images for this fact
            image_paths = list(self.images_dir.glob(f"fact_{fact_id:03d}_*.jpg"))
            
            # Create video segment
            segment_path = self.create_fact_video(fact, audio_path, image_paths)
            if segment_path.exists():
                video_segments.append(segment_path)
        
        # Concatenate all segments
        output_path = self.output_dir / "final_video.mp4"
        self.concatenate_videos(video_segments, output_path)
        
        return output_path
