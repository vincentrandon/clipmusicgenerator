#!/usr/bin/env python3
"""
Example usage of the Clip Generator

This script demonstrates how to use the different components of the Clip Generator.
"""

import os
from luma_generator import LumaVideoGenerator
from audio_analyzer import AudioAnalyzer
from video_processor import VideoProcessor


def example_audio_analysis():
    """Example: Analyze audio files."""
    print("🎵 Audio Analysis Example")
    print("=" * 30)
    
    analyzer = AudioAnalyzer()
    
    # Find all audio files
    audio_files = analyzer.find_music_files()
    
    if audio_files:
        # Analyze the first audio file
        audio_info = analyzer.get_audio_info(audio_files[0])
        
        if "error" not in audio_info:
            print(f"📊 Analysis of {audio_info['filename']}:")
            print(f"   Duration: {audio_info['duration_formatted']}")
            print(f"   Sample Rate: {audio_info['sample_rate']} Hz")
            print(f"   Channels: {audio_info['channels']}")
            print(f"   File Size: {audio_info['file_size_mb']:.2f} MB")
        else:
            print(f"❌ Error: {audio_info['error']}")
    else:
        print("📝 No audio files found. Add some music to the 'music' folder.")


def example_video_generation():
    """Example: Generate a video using Luma Labs API."""
    print("\n🎬 Video Generation Example")
    print("=" * 30)
    
    try:
        generator = LumaVideoGenerator()
        
        # Example prompt for a loop-friendly video
        prompt = "Gentle waves on a peaceful beach at sunset, calm and serene"
        
        print(f"📝 Generating video with prompt: '{prompt}'")
        print("⏳ This may take a few minutes...")
        
        video_path = generator.generate_video(
            prompt=prompt,
            aspect_ratio="16:9",
            loop=True,
            output_filename="example_video.mp4"
        )
        
        if video_path:
            print(f"✅ Video generated: {video_path}")
            return video_path
        else:
            print("❌ Video generation failed")
            return None
            
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        print("💡 Make sure to set your LUMA_API_KEY in the .env file")
        return None


def example_video_processing(video_path: str, audio_path: str):
    """Example: Process video with audio synchronization."""
    print("\n🔧 Video Processing Example")
    print("=" * 30)
    
    processor = VideoProcessor()
    
    # Get video information
    video_info = processor.get_video_info(video_path)
    if "error" not in video_info:
        print(f"📊 Video info:")
        print(f"   Size: {video_info['width']}x{video_info['height']}")
        print(f"   Duration: {video_info['duration']:.2f}s")
        print(f"   FPS: {video_info['fps']}")
    
    # Create YouTube-ready video
    print("🎯 Creating YouTube-ready video...")
    final_video = processor.create_youtube_ready_video(
        video_path=video_path,
        audio_path=audio_path,
        output_filename="example_final.mp4"
    )
    
    if final_video:
        print(f"✅ Final video created: {final_video}")
        return final_video
    else:
        print("❌ Video processing failed")
        return None


def full_workflow_example():
    """Example: Complete workflow from prompt to final video."""
    print("\n🚀 Full Workflow Example")
    print("=" * 30)
    
    # Step 1: Check for audio files
    analyzer = AudioAnalyzer()
    audio_files = analyzer.find_music_files()
    
    if not audio_files:
        print("❌ No audio files found")
        print("📝 Add music files to the 'music' folder and try again")
        return
    
    audio_path = audio_files[0]
    print(f"🎵 Using audio: {os.path.basename(audio_path)}")
    
    # Step 2: Generate video
    video_path = example_video_generation()
    if not video_path:
        return
    
    # Step 3: Process video with audio
    final_video = example_video_processing(video_path, audio_path)
    
    if final_video:
        print(f"\n🎉 Workflow complete! Final video: {final_video}")
        
        # Show final stats
        processor = VideoProcessor()
        final_info = processor.get_video_info(final_video)
        if "error" not in final_info:
            print(f"📊 Final video stats:")
            print(f"   Resolution: {final_info['width']}x{final_info['height']}")
            print(f"   Duration: {final_info['duration']:.1f} seconds")
            print(f"   File size: {final_info['file_size_mb']:.1f} MB")
            print(f"🎯 Ready for YouTube upload!")


def main():
    """Run all examples."""
    print("🎬 Clip Generator Examples")
    print("=" * 40)
    
    # Example 1: Audio Analysis
    example_audio_analysis()
    
    # Example 2: Check if we have what we need for video generation
    if not os.getenv('LUMA_API_KEY'):
        print("\n⚠️ Skipping video generation examples")
        print("💡 Set LUMA_API_KEY in .env file to run video examples")
        return
    
    # Example 3: Full workflow (if audio files exist)
    analyzer = AudioAnalyzer()
    if analyzer.find_music_files():
        full_workflow_example()
    else:
        print("\n📝 Add music files to run the full workflow example")
    
    print("\n✅ Examples complete!")
    print("💡 Run 'python main.py --interactive' for the full experience")


if __name__ == "__main__":
    main()
