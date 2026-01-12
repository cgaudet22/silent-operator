"""
Module 2: Audio Synthesis
Uses Kokoro TTS to synthesize audio from text.
"""
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Dict
import numpy as np
import onnxruntime as ort
from config import KOKORO_CONFIG, PIPELINE_CONFIG

# Fix Windows encoding
sys.stdout.reconfigure(encoding='utf-8')

class AudioSynthesizer:
    def __init__(self):
        self.voice = KOKORO_CONFIG["voice"]
        self.model_path = Path(KOKORO_CONFIG["model_path"])
        self.voices_path = Path(KOKORO_CONFIG["voices_path"])
        self.speed = KOKORO_CONFIG.get("speed", 1.0)
        self.audio_dir = Path(PIPELINE_CONFIG["audio_dir"])
        self.audio_dir.mkdir(parents=True, exist_ok=True)
        
        # Load Kokoro model
        if not self.model_path.exists():
            raise FileNotFoundError(f"Kokoro model not found: {self.model_path}")
        self.session = ort.InferenceSession(str(self.model_path))
    
    def sanitize_text(self, text: str) -> str:
        """Sanitize text before TTS."""
        # Strip "Fact number X." prefix
        text = re.sub(r'^Fact number \d+\.\s*', '', text, flags=re.IGNORECASE)
        # Remove ellipses (both Unicode and ASCII)
        text = text.replace('…', ' ')
        text = re.sub(r'\.\.\.+', ' ', text)
        # Remove comma digit grouping (6,500 -> 6500)
        text = re.sub(r'(\d),(\d)', r'\1\2', text)
        # Expand common acronyms
        acronyms = {
            'ISS': 'I S S', 'JWST': 'J W S T', 'NASA': 'N A S A',
            'ESA': 'E S A', 'GPS': 'G P S', 'HD': 'H D',
            '4K': 'four K', '8K': 'eight K',
        }
        for acronym, expanded in acronyms.items():
            text = re.sub(r'\b' + re.escape(acronym) + r'\b', expanded, text)
        # Collapse multiple whitespace to single space
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def chunk_text(self, text: str, max_chunk_length: int = 220) -> List[str]:
        """Split text into chunks for TTS."""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(sentence) <= max_chunk_length:
                chunks.append(sentence)
            else:
                # Split by commas/colons
                parts = re.split(r'([,;])\s*', sentence)
                current_chunk = ""
                for i, part in enumerate(parts):
                    if part in [',', ';']:
                        current_chunk += part + ' '
                        continue
                    if current_chunk and len(current_chunk + part) > max_chunk_length:
                        if current_chunk.strip():
                            chunks.append(current_chunk.strip())
                        current_chunk = part + ' '
                    else:
                        current_chunk += part + ' '
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
        return [c for c in chunks if c.strip()]
    
    def synthesize_kokoro_chunk(self, text: str, output_path: Path) -> bool:
        """Synthesize a single chunk using Kokoro TTS."""
        try:
            # Get voice ID
            voice_id = self._get_voice_id(self.voice)
            if voice_id is None:
                print(f"Warning: Voice {self.voice} not found, using default")
                voice_id = 0
            
            # Prepare input
            text_tokens = self._text_to_tokens(text)
            voice_id_array = np.array([voice_id], dtype=np.int64)
            
            # Run inference
            inputs = {
                'text': text_tokens,
                'voice_id': voice_id_array
            }
            outputs = self.session.run(None, inputs)
            audio = outputs[0]
            
            # Save as WAV
            self._save_wav(audio, output_path)
            
            # Apply speed if needed
            if self.speed != 1.0:
                self._adjust_speed(output_path, self.speed)
            
            return True
        except Exception as e:
            print(f"Error synthesizing chunk: {e}")
            return False
    
    def synthesize_kokoro(self, text: str, output_path: Path) -> bool:
        """Synthesize full text using Kokoro TTS with chunking."""
        sanitized = self.sanitize_text(text)
        chunks = self.chunk_text(sanitized)
        
        if not chunks:
            return False
        
        # Synthesize each chunk
        chunk_files = []
        temp_dir = self.audio_dir / "temp_chunks"
        temp_dir.mkdir(exist_ok=True)
        
        for i, chunk in enumerate(chunks):
            chunk_path = temp_dir / f"chunk_{i:03d}.wav"
            if self.synthesize_kokoro_chunk(chunk, chunk_path):
                chunk_files.append(chunk_path)
        
        if not chunk_files:
            return False
        
        # Concatenate chunks
        if len(chunk_files) == 1:
            chunk_files[0].rename(output_path)
        else:
            self._concatenate_audio(chunk_files, output_path)
        
        # Cleanup
        for chunk_file in chunk_files:
            if chunk_file.exists():
                chunk_file.unlink()
        
        return True
    
    def _get_voice_id(self, voice_name: str) -> int:
        """Get voice ID from voice name."""
        # Simplified - would need to load voices.bin
        voice_map = {
            'am_michael': 0,
            'am_adam': 1,
        }
        return voice_map.get(voice_name, 0)
    
    def _text_to_tokens(self, text: str) -> np.ndarray:
        """Convert text to tokens (simplified)."""
        # This would need proper tokenization
        # For now, return a placeholder
        return np.array([0], dtype=np.int64)
    
    def _save_wav(self, audio: np.ndarray, path: Path):
        """Save audio array as WAV file."""
        import wave
        import struct
        
        # Normalize audio
        audio = audio.astype(np.float32)
        if audio.max() > 1.0 or audio.min() < -1.0:
            audio = audio / max(abs(audio.max()), abs(audio.min()))
        
        # Convert to int16
        audio_int16 = (audio * 32767).astype(np.int16)
        
        # Save as WAV
        with wave.open(str(path), 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(24000)
            wav_file.writeframes(audio_int16.tobytes())
    
    def _adjust_speed(self, audio_path: Path, speed: float):
        """Adjust audio speed using FFmpeg."""
        if speed == 1.0:
            return
        
        temp_path = audio_path.with_suffix('.tmp.wav')
        audio_path.rename(temp_path)
        
        # Chain atempo filters if needed
        if speed < 0.5:
            # Use multiple atempo filters
            filters = f"atempo=0.5,atempo={speed/0.5}"
        elif speed > 2.0:
            filters = f"atempo=2.0,atempo={speed/2.0}"
        else:
            filters = f"atempo={speed}"
        
        cmd = [
            'ffmpeg', '-i', str(temp_path),
            '-af', filters,
            '-y', str(audio_path)
        ]
        
        subprocess.run(cmd, capture_output=True, check=False)
        if temp_path.exists():
            temp_path.unlink()
    
    def _concatenate_audio(self, audio_files: List[Path], output_path: Path):
        """Concatenate multiple audio files using FFmpeg."""
        concat_file = output_path.parent / 'concat_list.txt'
        with open(concat_file, 'w') as f:
            for audio_file in audio_files:
                f.write(f"file '{audio_file.absolute()}'\n")
        
        cmd = [
            'ffmpeg', '-f', 'concat', '-safe', '0',
            '-i', str(concat_file),
            '-c', 'copy', '-y', str(output_path)
        ]
        
        subprocess.run(cmd, capture_output=True, check=False)
        if concat_file.exists():
            concat_file.unlink()
    
    def normalize_audio(self, audio_path: Path):
        """Normalize audio using FFmpeg loudnorm."""
        temp_path = audio_path.with_suffix('.tmp.wav')
        audio_path.rename(temp_path)
        
        cmd = [
            'ffmpeg', '-i', str(temp_path),
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
            '-y', str(audio_path)
        ]
        
        subprocess.run(cmd, capture_output=True, check=False)
        if temp_path.exists():
            temp_path.unlink()
    
    def process_fact(self, fact: Dict) -> Path:
        """Process a single fact and return audio path."""
        fact_id = fact['id']
        text = fact['text']
        output_path = self.audio_dir / f"audio_{fact_id:03d}.wav"
        
        print(f"Processing fact {fact_id}: {len(text)} characters")
        
        if self.synthesize_kokoro(text, output_path):
            self.normalize_audio(output_path)
            return output_path
        else:
            raise Exception(f"Failed to synthesize audio for fact {fact_id}")
    
    def process_script(self, script: List[Dict]):
        """Process entire script."""
        for fact in script:
            try:
                self.process_fact(fact)
            except Exception as e:
                print(f"Error processing fact {fact['id']}: {e}")
