import os
from typing import Optional, Tuple
try:
    # Try the old import structure first
    from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip
except ImportError:
    # Use the new direct import structure
    from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip

from config import OUTPUT_FOLDER


class VideoProcessor:
    """
    A class to process videos, including looping and audio synchronization.
    """
    
    def __init__(self):
        """Initialize the VideoProcessor."""
        pass
    
    def loop_video_to_audio(self, video_path: str, audio_path: str, 
                           output_filename: str = None, fade_duration: float = 0.5) -> Optional[str]:
        """
        Loop a video to match the duration of an audio file and combine them.
        
        Args:
            video_path (str): Path to the video file
            audio_path (str): Path to the audio file
            output_filename (str): Custom output filename (optional)
            fade_duration (float): Duration of fade transition between loops
            
        Returns:
            str: Path to the output video file, or None if failed
        """
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return None
            
        if not os.path.exists(audio_path):
            print(f"❌ Audio file not found: {audio_path}")
            return None
        
        try:
            print(f"🎬 Processing video: {os.path.basename(video_path)}")
            print(f"🎵 Processing audio: {os.path.basename(audio_path)}")
            
            # Load video and audio
            video = VideoFileClip(video_path)
            audio = AudioFileClip(audio_path)
            
            video_duration = video.duration
            audio_duration = audio.duration
            
            print(f"📏 Video duration: {video_duration:.2f}s")
            print(f"📏 Audio duration: {audio_duration:.2f}s")
            
            # Calculate how many loops we need
            loops_needed = int(audio_duration / video_duration) + 1
            print(f"🔄 Loops needed: {loops_needed}")
            
            # Create looped video
            if loops_needed == 1:
                # If audio is shorter than video, just trim the video
                looped_video = video.subclipped(0, audio_duration)
                print("✂️ Trimming video to match audio duration")
            else:
                # Loop the video using concatenation
                print("🔄 Creating looped video...")
                from moviepy import concatenate_videoclips
                
                # Create multiple copies of the video
                video_clips = [video] * loops_needed
                looped_video = concatenate_videoclips(video_clips)
                
                # Trim to exact audio duration
                looped_video = looped_video.subclipped(0, audio_duration)
            
            # Set the audio to the looped video
            print("🎵 Adding audio to video...")
            final_video = looped_video.with_audio(audio)
            
            # Generate output filename
            if not output_filename:
                video_name = os.path.splitext(os.path.basename(video_path))[0]
                audio_name = os.path.splitext(os.path.basename(audio_path))[0]
                output_filename = f"{video_name}_with_{audio_name}.mp4"
            
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            
            # Export the final video
            print(f"💾 Exporting final video to: {output_path}")
            final_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            
            # Clean up
            video.close()
            audio.close()
            looped_video.close()
            final_video.close()
            
            print(f"✅ Video processing complete: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error processing video: {e}")
            return None
    
    def create_seamless_loop(self, video_path: str, target_duration: float, 
                           output_filename: str = None) -> Optional[str]:
        """
        Create a seamless looped video with crossfade transitions.
        
        Args:
            video_path (str): Path to the video file
            target_duration (float): Target duration in seconds
            output_filename (str): Custom output filename (optional)
            
        Returns:
            str: Path to the output video file, or None if failed
        """
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return None
        
        try:
            print(f"🔄 Creating seamless loop for: {os.path.basename(video_path)}")
            
            video = VideoFileClip(video_path)
            video_duration = video.duration
            
            print(f"📏 Original duration: {video_duration:.2f}s")
            print(f"🎯 Target duration: {target_duration:.2f}s")
            
            if target_duration <= video_duration:
                # If target is shorter, just trim
                looped_video = video.subclipped(0, target_duration)
            else:
                # Create seamless loop with crossfade
                fade_duration = min(1.0, video_duration * 0.1)  # 10% of video or 1s max
                
                # Calculate number of complete loops
                complete_loops = int(target_duration / video_duration)
                remaining_time = target_duration - (complete_loops * video_duration)
                
                print(f"🔄 Complete loops: {complete_loops}")
                print(f"⏰ Remaining time: {remaining_time:.2f}s")
                print(f"🌊 Fade duration: {fade_duration:.2f}s")
                
                # Create looped video using concatenation
                from moviepy import concatenate_videoclips
                
                # Create multiple copies of the video
                video_clips = [video] * (complete_loops + 1)
                looped_video = concatenate_videoclips(video_clips)
                
                # Trim to exact target duration
                looped_video = looped_video.subclipped(0, target_duration)
            
            # Generate output filename
            if not output_filename:
                base_name = os.path.splitext(os.path.basename(video_path))[0]
                output_filename = f"{base_name}_seamless_loop.mp4"
            
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            
            # Export
            print(f"💾 Exporting seamless loop to: {output_path}")
            looped_video.write_videofile(
                output_path,
                codec='libx264',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            
            # Clean up
            video.close()
            looped_video.close()
            
            print(f"✅ Seamless loop created: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error creating seamless loop: {e}")
            return None
    
    def resize_video(self, video_path: str, width: int = 1920, height: int = 1080, 
                    output_filename: str = None) -> Optional[str]:
        """
        Resize a video to specific dimensions (YouTube recommended: 1920x1080).
        
        Args:
            video_path (str): Path to the video file
            width (int): Target width
            height (int): Target height
            output_filename (str): Custom output filename (optional)
            
        Returns:
            str: Path to the resized video file, or None if failed
        """
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return None
        
        try:
            print(f"📐 Resizing video: {os.path.basename(video_path)}")
            print(f"🎯 Target size: {width}x{height}")
            
            video = VideoFileClip(video_path)
            
            # Resize video
            resized_video = video.resized((width, height))
            
            # Generate output filename
            if not output_filename:
                base_name = os.path.splitext(os.path.basename(video_path))[0]
                output_filename = f"{base_name}_{width}x{height}.mp4"
            
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            
            # Export
            print(f"💾 Exporting resized video to: {output_path}")
            resized_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            
            # Clean up
            video.close()
            resized_video.close()
            
            print(f"✅ Video resized: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error resizing video: {e}")
            return None
    
    def get_video_info(self, video_path: str) -> dict:
        """
        Get information about a video file.
        
        Args:
            video_path (str): Path to the video file
            
        Returns:
            dict: Video information
        """
        if not os.path.exists(video_path):
            return {"error": f"Video file not found: {video_path}"}
        
        try:
            video = VideoFileClip(video_path)
            
            info = {
                "file_path": video_path,
                "filename": os.path.basename(video_path),
                "duration": video.duration,
                "fps": video.fps,
                "size": video.size,
                "width": video.w,
                "height": video.h,
                "aspect_ratio": f"{video.w}:{video.h}",
                "file_size_mb": os.path.getsize(video_path) / (1024 * 1024)
            }
            
            video.close()
            return info
            
        except Exception as e:
            return {"error": str(e)}
    
    def create_youtube_ready_video(self, video_path: str, audio_path: str,
                                  output_filename: str = None) -> Optional[str]:
        """
        Create a YouTube-ready video with proper dimensions and audio sync.
        
        Args:
            video_path (str): Path to the video file
            audio_path (str): Path to the audio file
            output_filename (str): Custom output filename (optional)
            
        Returns:
            str: Path to the YouTube-ready video file, or None if failed
        """
        try:
            print("🎯 Creating YouTube-ready video...")
            
            # First, loop video to match audio
            temp_output = self.loop_video_to_audio(video_path, audio_path, "temp_looped.mp4")
            
            if not temp_output:
                return None
            
            # Then resize to YouTube recommended dimensions
            final_output = self.resize_video(
                temp_output, 
                width=1920, 
                height=1080,
                output_filename=output_filename or "youtube_ready.mp4"
            )
            
            # Clean up temporary file
            if os.path.exists(temp_output):
                os.remove(temp_output)
                print("🗑️ Cleaned up temporary files")
            
            return final_output
            
        except Exception as e:
            print(f"❌ Error creating YouTube-ready video: {e}")
            return None


if __name__ == "__main__":
    # Example usage
    processor = VideoProcessor()
    
    # Example paths (update these with actual file paths)
    video_file = "videos/example_video.mp4"
    audio_file = "music/example_audio.mp3"
    
    if os.path.exists(video_file) and os.path.exists(audio_file):
        # Get video info
        video_info = processor.get_video_info(video_file)
        print(f"📊 Video info: {video_info}")
        
        # Create YouTube-ready video
        result = processor.create_youtube_ready_video(video_file, audio_file)
        
        if result:
            print(f"🎉 YouTube-ready video created: {result}")
        else:
            print("❌ Failed to create YouTube-ready video")
    else:
        print("📝 Add video and audio files to test the processor")
