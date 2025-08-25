#!/usr/bin/env python3
"""
Clip Generator - AI Video Creator with Music Sync

This script generates videos using Luma Labs AI API and synchronizes them with music
for YouTube-ready content.

Usage:
    python main.py --prompt "your video prompt" --audio path/to/audio.mp3
    python main.py --interactive  # Interactive mode
    python main.py --list-audio   # List available audio files
"""

import argparse
import os
import sys
from typing import Optional

from luma_generator import LumaVideoGenerator
try:
    from audio_analyzer import AudioAnalyzer
except ImportError:
    # Fallback for Python 3.13+ compatibility
    from audio_analyzer_alt import AudioAnalyzerAlt as AudioAnalyzer
    print("📝 Using alternative audio analyzer (Python 3.13+ compatibility)")
from video_processor import VideoProcessor
from config import MUSIC_FOLDER, VIDEO_FOLDER, OUTPUT_FOLDER


class ClipGenerator:
    """
    Main class that orchestrates video generation and music synchronization.
    """
    
    def __init__(self):
        """Initialize the ClipGenerator with all necessary components."""
        self.luma_generator = LumaVideoGenerator()
        self.audio_analyzer = AudioAnalyzer()
        self.video_processor = VideoProcessor()
    
    def generate_clip(self, prompt: str, audio_path: str, 
                     output_filename: str = None, youtube_ready: bool = True,
                     video_duration: float = 12.0, extension_prompts: list = None) -> Optional[str]:
        """
        Generate a complete video clip with music synchronization.
        
        Args:
            prompt (str): Text prompt for video generation
            audio_path (str): Path to the audio file
            output_filename (str): Custom output filename
            youtube_ready (bool): Whether to create YouTube-optimized video
            video_duration (float): Target video duration before looping (default: 12s)
            extension_prompts (list): Custom prompts for video extensions
            
        Returns:
            str: Path to the final video file, or None if failed
        """
        print("🚀 Starting clip generation process...")
        print(f"📝 Prompt: {prompt}")
        print(f"🎵 Audio: {os.path.basename(audio_path)}")
        
        # Step 1: Validate audio file
        if not self.audio_analyzer.validate_audio_file(audio_path):
            print("❌ Audio validation failed")
            return None
        
        # Step 2: Get audio information
        audio_info = self.audio_analyzer.get_audio_info(audio_path)
        if "error" in audio_info:
            print(f"❌ Audio analysis failed: {audio_info['error']}")
            return None
        
        print(f"📊 Audio duration: {audio_info['duration_formatted']}")
        
        # Step 3: Generate video with Luma Labs
        print(f"\n🎬 Generating {video_duration}s video with Luma Labs...")
        video_path = self.luma_generator.generate_video(
            prompt=prompt,
            aspect_ratio="16:9",
            loop=True,  # Request loop-friendly video
            target_duration=video_duration,
            extension_prompts=extension_prompts,
            output_filename=f"generated_{hash(prompt) % 10000}.mp4"
        )
        
        if not video_path:
            print("❌ Video generation failed")
            return None
        
        # Step 4: Process video to match audio
        print("\n🔧 Processing video to match audio...")
        
        if youtube_ready:
            final_video = self.video_processor.create_youtube_ready_video(
                video_path=video_path,
                audio_path=audio_path,
                output_filename=output_filename
            )
        else:
            final_video = self.video_processor.loop_video_to_audio(
                video_path=video_path,
                audio_path=audio_path,
                output_filename=output_filename
            )
        
        if final_video:
            print(f"\n🎉 Clip generation complete!")
            print(f"📁 Output: {final_video}")
            
            # Show final video info
            video_info = self.video_processor.get_video_info(final_video)
            if "error" not in video_info:
                print(f"📊 Final video: {video_info['width']}x{video_info['height']}, {video_info['duration']:.1f}s")
            
            return final_video
        else:
            print("❌ Video processing failed")
            return None
    
    def interactive_mode(self):
        """Run the clip generator in interactive mode."""
        print("🎯 Welcome to Clip Generator Interactive Mode!")
        print("=" * 50)
        
        while True:
            print("\n📋 Available options:")
            print("1. Generate new clip")
            print("2. List available audio files")
            print("3. Process existing video with audio")
            print("4. Quit")
            
            choice = input("\n👉 Enter your choice (1-4): ").strip()
            
            if choice == "1":
                self._interactive_generate_clip()
            elif choice == "2":
                self._list_audio_files()
            elif choice == "3":
                self._interactive_process_existing()
            elif choice == "4":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1-4.")
    
    def _interactive_generate_clip(self):
        """Interactive clip generation."""
        print("\n🎬 Generate New Clip")
        print("-" * 20)
        
        # Get prompt
        prompt = input("📝 Enter video prompt: ").strip()
        if not prompt:
            print("❌ Prompt cannot be empty")
            return
        
        # List and select audio
        audio_files = self.audio_analyzer.find_music_files()
        if not audio_files:
            print("❌ No audio files found. Add music files to the music folder.")
            return
        
        print("\n🎵 Available audio files:")
        for i, audio_file in enumerate(audio_files, 1):
            print(f"{i}. {os.path.basename(audio_file)}")
        
        try:
            audio_choice = int(input(f"\n👉 Select audio file (1-{len(audio_files)}): "))
            if 1 <= audio_choice <= len(audio_files):
                selected_audio = audio_files[audio_choice - 1]
            else:
                print("❌ Invalid selection")
                return
        except ValueError:
            print("❌ Please enter a valid number")
            return
        
        # Get video duration
        duration_input = input("⏱️ Video duration before looping (12s default, press Enter to use default): ").strip()
        try:
            video_duration = float(duration_input) if duration_input else 12.0
            if video_duration < 5.0:
                print("⚠️ Minimum duration is 5 seconds, using 5s")
                video_duration = 5.0
            elif video_duration > 30.0:
                print("⚠️ Maximum recommended duration is 30 seconds for API limits")
        except ValueError:
            print("⚠️ Invalid duration, using 12s default")
            video_duration = 12.0
        
        # Get extension prompts if needed
        extension_prompts = None
        if video_duration > 5.0:
            extensions_needed = int((video_duration - 5.0) / 5.0)
            if (video_duration - 5.0) % 5.0 > 0:
                extensions_needed += 1
            
            if extensions_needed > 0:
                custom_extensions = input(f"🎨 Add custom extension prompts? ({extensions_needed} needed, y/N): ").strip().lower()
                if custom_extensions == 'y':
                    extension_prompts = []
                    for i in range(extensions_needed):
                        ext_prompt = input(f"📝 Extension {i+1} prompt (describe how the scene evolves): ").strip()
                        if ext_prompt:
                            extension_prompts.append(ext_prompt)
                        else:
                            print("🤖 Will use auto-generated continuation")
                            break
        
        # Get output filename
        output_name = input("📁 Output filename (optional, press Enter for auto): ").strip()
        if not output_name:
            output_name = None
        
        # Generate clip
        result = self.generate_clip(
            prompt=prompt,
            audio_path=selected_audio,
            output_filename=output_name,
            video_duration=video_duration,
            extension_prompts=extension_prompts
        )
        
        if result:
            print(f"\n✅ Success! Video saved to: {result}")
        else:
            print("\n❌ Clip generation failed")
    
    def _interactive_process_existing(self):
        """Interactive processing of existing video with audio."""
        print("\n🔧 Process Existing Video")
        print("-" * 25)
        
        # List video files
        video_files = []
        if os.path.exists(VIDEO_FOLDER):
            for file in os.listdir(VIDEO_FOLDER):
                if file.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
                    video_files.append(os.path.join(VIDEO_FOLDER, file))
        
        if not video_files:
            print("❌ No video files found in videos folder")
            return
        
        print("🎬 Available video files:")
        for i, video_file in enumerate(video_files, 1):
            print(f"{i}. {os.path.basename(video_file)}")
        
        try:
            video_choice = int(input(f"\n👉 Select video file (1-{len(video_files)}): "))
            if 1 <= video_choice <= len(video_files):
                selected_video = video_files[video_choice - 1]
            else:
                print("❌ Invalid selection")
                return
        except ValueError:
            print("❌ Please enter a valid number")
            return
        
        # Select audio
        audio_files = self.audio_analyzer.find_music_files()
        if not audio_files:
            print("❌ No audio files found")
            return
        
        print("\n🎵 Available audio files:")
        for i, audio_file in enumerate(audio_files, 1):
            print(f"{i}. {os.path.basename(audio_file)}")
        
        try:
            audio_choice = int(input(f"\n👉 Select audio file (1-{len(audio_files)}): "))
            if 1 <= audio_choice <= len(audio_files):
                selected_audio = audio_files[audio_choice - 1]
            else:
                print("❌ Invalid selection")
                return
        except ValueError:
            print("❌ Please enter a valid number")
            return
        
        # Process
        result = self.video_processor.create_youtube_ready_video(
            video_path=selected_video,
            audio_path=selected_audio
        )
        
        if result:
            print(f"\n✅ Success! Processed video saved to: {result}")
        else:
            print("\n❌ Video processing failed")
    
    def _list_audio_files(self):
        """List all available audio files with details."""
        print("\n🎵 Available Audio Files")
        print("-" * 25)
        
        audio_files = self.audio_analyzer.find_music_files()
        
        if not audio_files:
            print("❌ No audio files found")
            print(f"📁 Add music files to: {MUSIC_FOLDER}")
            return
        
        for audio_file in audio_files:
            info = self.audio_analyzer.get_audio_info(audio_file)
            if "error" not in info:
                print(f"\n📄 {info['filename']}")
                print(f"   ⏱️  Duration: {info['duration_formatted']}")
                print(f"   🔊 Quality: {info['sample_rate']}Hz, {info['channels']} channels")
                print(f"   💾 Size: {info['file_size_mb']:.1f} MB")


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Generate AI videos synchronized with music for YouTube",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --prompt "A peaceful sunset over the ocean" --audio music/song.mp3
  python main.py --prompt "Dancing animals" --audio music/song.mp3 --duration 12
  python main.py --interactive
  python main.py --list-audio
        """
    )
    
    parser.add_argument(
        "--prompt", "-p",
        help="Text prompt for video generation"
    )
    
    parser.add_argument(
        "--audio", "-a",
        help="Path to audio file"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Output filename (optional)"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    
    parser.add_argument(
        "--list-audio", "-l",
        action="store_true",
        help="List available audio files"
    )
    
    parser.add_argument(
        "--no-youtube-format",
        action="store_true",
        help="Skip YouTube formatting (1920x1080 resize)"
    )
    
    parser.add_argument(
        "--duration", "-d",
        type=float,
        default=12.0,
        help="Video duration in seconds before looping (default: 12s)"
    )
    
    args = parser.parse_args()
    
    # Initialize clip generator
    try:
        clip_gen = ClipGenerator()
    except Exception as e:
        print(f"❌ Failed to initialize Clip Generator: {e}")
        print("💡 Make sure you have set your LUMA_API_KEY in a .env file")
        sys.exit(1)
    
    # Handle different modes
    if args.interactive:
        clip_gen.interactive_mode()
    elif args.list_audio:
        clip_gen._list_audio_files()
    elif args.prompt and args.audio:
        if not os.path.exists(args.audio):
            print(f"❌ Audio file not found: {args.audio}")
            sys.exit(1)
        
        # Validate duration
        if args.duration < 5.0:
            print("⚠️ Minimum duration is 5 seconds, using 5s")
            args.duration = 5.0
        elif args.duration > 30.0:
            print("⚠️ Maximum recommended duration is 30 seconds for API limits")
        
        result = clip_gen.generate_clip(
            prompt=args.prompt,
            audio_path=args.audio,
            output_filename=args.output,
            youtube_ready=not args.no_youtube_format,
            video_duration=args.duration
        )
        
        if result:
            print(f"\n🎉 Video generation successful!")
            print(f"📁 Output file: {result}")
            sys.exit(0)
        else:
            print("\n❌ Video generation failed")
            sys.exit(1)
    else:
        parser.print_help()
        print("\n💡 Use --interactive for guided mode")


if __name__ == "__main__":
    main()
