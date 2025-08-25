import os
import subprocess
import json
from typing import Optional, Dict, Any
from config import MUSIC_FOLDER


class AudioAnalyzerAlt:
    """
    Alternative audio analyzer using ffprobe (part of ffmpeg) for Python 3.13+ compatibility.
    This avoids the pydub/audioop dependency issues.
    """
    
    def __init__(self):
        """Initialize the AudioAnalyzerAlt."""
        # Check if ffprobe is available
        if not self._check_ffprobe():
            print("⚠️ Warning: ffprobe not found. Install ffmpeg for full functionality.")
            print("📋 Install ffmpeg: https://ffmpeg.org/download.html")
    
    def _check_ffprobe(self) -> bool:
        """Check if ffprobe is available."""
        try:
            subprocess.check_call(
                ["ffprobe", "-version"], 
                stdout=subprocess.DEVNULL, 
                stderr=subprocess.DEVNULL
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def get_audio_info(self, audio_path: str) -> Dict[str, Any]:
        """
        Get comprehensive information about an audio file using ffprobe.
        
        Args:
            audio_path (str): Path to the audio file
            
        Returns:
            dict: Dictionary containing audio information
        """
        if not os.path.exists(audio_path):
            return {"error": f"Audio file not found: {audio_path}"}
        
        if not self._check_ffprobe():
            return {"error": "ffprobe not available. Please install ffmpeg."}
        
        try:
            print(f"🎵 Analyzing audio file: {os.path.basename(audio_path)}")
            
            # Use ffprobe to get audio information
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                audio_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            # Extract format information
            format_info = data.get("format", {})
            duration_seconds = float(format_info.get("duration", 0))
            duration_minutes = duration_seconds / 60.0
            
            # Extract stream information (first audio stream)
            audio_stream = None
            for stream in data.get("streams", []):
                if stream.get("codec_type") == "audio":
                    audio_stream = stream
                    break
            
            if not audio_stream:
                return {"error": "No audio stream found in file"}
            
            # Build info dictionary
            info = {
                "file_path": audio_path,
                "filename": os.path.basename(audio_path),
                "duration_seconds": duration_seconds,
                "duration_minutes": duration_minutes,
                "duration_formatted": self._format_duration(duration_seconds),
                "sample_rate": int(audio_stream.get("sample_rate", 0)),
                "channels": int(audio_stream.get("channels", 0)),
                "bit_rate": int(format_info.get("bit_rate", 0)),
                "codec": audio_stream.get("codec_name", "unknown"),
                "file_size_mb": os.path.getsize(audio_path) / (1024 * 1024),
                "format": audio_path.split('.')[-1].lower()
            }
            
            print(f"✅ Audio analysis complete:")
            print(f"   📏 Duration: {info['duration_formatted']}")
            print(f"   🔊 Sample rate: {info['sample_rate']} Hz")
            print(f"   📻 Channels: {info['channels']}")
            print(f"   🎵 Codec: {info['codec']}")
            print(f"   💾 File size: {info['file_size_mb']:.2f} MB")
            
            return info
            
        except subprocess.CalledProcessError as e:
            error_msg = f"ffprobe failed: {e}"
            print(f"❌ {error_msg}")
            return {"error": error_msg}
        except json.JSONDecodeError as e:
            error_msg = f"Failed to parse ffprobe output: {e}"
            print(f"❌ {error_msg}")
            return {"error": error_msg}
        except Exception as e:
            error_msg = f"Failed to analyze audio: {str(e)}"
            print(f"❌ {error_msg}")
            return {"error": error_msg}
    
    def get_duration(self, audio_path: str) -> Optional[float]:
        """
        Get the duration of an audio file in seconds.
        
        Args:
            audio_path (str): Path to the audio file
            
        Returns:
            float: Duration in seconds, or None if failed
        """
        info = self.get_audio_info(audio_path)
        return info.get("duration_seconds") if "error" not in info else None
    
    def find_music_files(self, directory: str = None) -> list:
        """
        Find all music files in a directory.
        
        Args:
            directory (str): Directory to search (defaults to MUSIC_FOLDER)
            
        Returns:
            list: List of audio file paths
        """
        search_dir = directory or MUSIC_FOLDER
        
        if not os.path.exists(search_dir):
            print(f"📁 Music directory not found: {search_dir}")
            return []
        
        # Supported audio formats
        audio_extensions = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a', '.wma'}
        
        music_files = []
        
        for file in os.listdir(search_dir):
            if any(file.lower().endswith(ext) for ext in audio_extensions):
                full_path = os.path.join(search_dir, file)
                music_files.append(full_path)
        
        print(f"🎵 Found {len(music_files)} music files in {search_dir}")
        for file in music_files:
            print(f"   • {os.path.basename(file)}")
        
        return sorted(music_files)
    
    def validate_audio_file(self, audio_path: str) -> bool:
        """
        Validate that an audio file can be processed.
        
        Args:
            audio_path (str): Path to the audio file
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not os.path.exists(audio_path):
            print(f"❌ Audio file not found: {audio_path}")
            return False
        
        info = self.get_audio_info(audio_path)
        if "error" in info:
            print(f"❌ Audio file validation failed: {info['error']}")
            return False
        
        duration = info.get("duration_seconds", 0)
        
        if duration <= 0:
            print(f"❌ Invalid audio duration: {duration} seconds")
            return False
        
        if duration > 3600:  # 1 hour limit
            print(f"⚠️ Audio file is very long: {duration/60:.1f} minutes")
            print("   This may result in very large output files.")
        
        print(f"✅ Audio file is valid: {duration:.1f} seconds")
        return True
    
    def _format_duration(self, seconds: float) -> str:
        """
        Format duration in a human-readable format.
        
        Args:
            seconds (float): Duration in seconds
            
        Returns:
            str: Formatted duration string
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
    
    def get_optimal_loop_count(self, audio_duration: float, video_duration: float) -> int:
        """
        Calculate the optimal number of video loops needed to match or exceed audio duration.
        
        Args:
            audio_duration (float): Duration of audio in seconds
            video_duration (float): Duration of video in seconds
            
        Returns:
            int: Number of loops needed
        """
        if video_duration <= 0:
            return 1
        
        loops_needed = int(audio_duration / video_duration) + 1
        print(f"📊 Audio: {audio_duration:.1f}s, Video: {video_duration:.1f}s")
        print(f"🔄 Loops needed: {loops_needed}")
        
        return loops_needed


if __name__ == "__main__":
    # Example usage
    analyzer = AudioAnalyzerAlt()
    
    # Find all music files
    music_files = analyzer.find_music_files()
    
    if music_files:
        # Analyze the first music file found
        audio_info = analyzer.get_audio_info(music_files[0])
        
        if "error" not in audio_info:
            print(f"\n📋 Analysis Summary:")
            print(f"File: {audio_info['filename']}")
            print(f"Duration: {audio_info['duration_formatted']}")
            print(f"Quality: {audio_info['sample_rate']}Hz, {audio_info['channels']} channels")
            print(f"Codec: {audio_info['codec']}")
        
        # Example loop calculation
        example_video_duration = 5.0  # 5 seconds
        loops = analyzer.get_optimal_loop_count(
            audio_info.get('duration_seconds', 0), 
            example_video_duration
        )
        print(f"For a {example_video_duration}s video, you'd need {loops} loops")
    else:
        print("No music files found. Add some audio files to the music folder.")
