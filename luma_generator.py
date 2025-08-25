import requests
import time
import json
import os
from typing import Optional, Dict, Any
from config import LUMA_API_KEY, LUMA_API_URL, VIDEO_FOLDER


class LumaVideoGenerator:
    """
    A class to interact with Luma Labs API for video generation.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the Luma Video Generator.
        
        Args:
            api_key (str): Luma Labs API key. If None, uses config.
        """
        self.api_key = api_key or LUMA_API_KEY
        self.base_url = LUMA_API_URL
        self._last_generation_id = None  # For tracking extensions
        
        if not self.api_key:
            raise ValueError("Luma API key is required. Set LUMA_API_KEY in your environment or .env file")
        
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def generate_video(self, prompt: str, aspect_ratio: str = "16:9", 
                      loop: bool = False, output_filename: str = None, 
                      target_duration: float = 5.0, extension_prompts: list = None) -> Optional[str]:
        """
        Generate a video using Luma Labs API with optional extension for longer duration.
        
        Args:
            prompt (str): Text prompt for video generation
            aspect_ratio (str): Video aspect ratio (default: "16:9")
            loop (bool): Whether the video should be loop-friendly
            output_filename (str): Custom filename for the output video
            target_duration (float): Target duration in seconds (will extend if > 5s)
            extension_prompts (list): List of prompts for extensions (optional)
            
        Returns:
            str: Path to the downloaded video file, or None if failed
        """
        print(f"🎬 Starting video generation with prompt: '{prompt}'")
        print(f"🎯 Target duration: {target_duration}s")
        
        # Determine if we need to extend the video
        need_extension = target_duration > 5.0
        
        if need_extension:
            print(f"📏 Video will be extended to reach {target_duration}s duration")
        
        # Step 1: Generate initial video (5 seconds)
        initial_video_path = self._generate_initial_video(prompt, aspect_ratio, loop, generation_id=None)
        
        if not initial_video_path:
            return None
        
        # Step 2: Extend video if needed
        if need_extension:
            # Calculate how many extensions we need (each extension adds ~5s)
            extensions_needed = int((target_duration - 5.0) / 5.0)
            if (target_duration - 5.0) % 5.0 > 0:
                extensions_needed += 1
                
            print(f"🔄 Need {extensions_needed} extension(s) to reach target duration")
            
            final_video_path = self._extend_video_multiple_times(
                initial_video_path, prompt, extensions_needed, output_filename, extension_prompts
            )
            
            return final_video_path
        else:
            # Just rename the initial video if no extension needed
            if output_filename:
                import shutil
                final_path = os.path.join(VIDEO_FOLDER, output_filename)
                shutil.move(initial_video_path, final_path)
                return final_path
            return initial_video_path
    
    def _generate_initial_video(self, prompt: str, aspect_ratio: str, loop: bool, generation_id: str = None) -> Optional[str]:
        """Generate the initial 5-second video."""
        try:
            # Step 1: Create generation request
            generation_data = {
                "model": "ray-2",
                "prompt": prompt,
                "aspect_ratio": aspect_ratio,
                "loop": loop
            }
            
            # Submit generation request
            response = requests.post(
                f"{self.base_url}/generations",
                headers=self.headers,
                json=generation_data
            )
            
            if response.status_code != 201:
                print(f"❌ Failed to create generation: {response.status_code} - {response.text}")
                return None
                
            generation_response = response.json()
            generation_id = generation_response.get('id')
            
            if not generation_id:
                print("❌ No generation ID received")
                return None
                
            print(f"✅ Initial generation created with ID: {generation_id}")
            
            # Step 2: Poll for completion
            video_url = self._wait_for_completion(generation_id)
            
            if not video_url:
                return None
            
            # Step 3: Download the video
            video_path = self._download_video(video_url, f"initial_{generation_id}.mp4")
            
            # Store the generation ID for potential extensions
            if video_path:
                self._last_generation_id = generation_id
                
            return video_path
            
        except Exception as e:
            print(f"❌ Error generating initial video: {e}")
            return None
    
    def _extend_video_multiple_times(self, initial_video_path: str, prompt: str, 
                                   extensions_needed: int, output_filename: str = None, 
                                   extension_prompts: list = None) -> Optional[str]:
        """Extend a video multiple times to reach the target duration."""
        current_generation_id = self._last_generation_id
        current_video_path = initial_video_path
        
        for i in range(extensions_needed):
            print(f"🔄 Creating extension {i+1}/{extensions_needed}")
            
            # Use custom extension prompt if provided, otherwise generate one
            if extension_prompts and i < len(extension_prompts):
                extension_prompt = extension_prompts[i]
                print(f"📝 Using custom extension prompt: '{extension_prompt}'")
            else:
                # Generate automatic continuation prompt
                extension_prompt = self._generate_continuation_prompt(prompt, i+1)
                print(f"📝 Generated continuation prompt: '{extension_prompt}'")
            
            extended_video_path = self._extend_video(current_generation_id, extension_prompt, i+1)
            
            if not extended_video_path:
                print(f"❌ Failed to create extension {i+1}")
                return current_video_path
            
            current_video_path = extended_video_path
            current_generation_id = self._last_generation_id
        
        # Rename final video if needed
        if output_filename and current_video_path:
            import shutil
            final_path = os.path.join(VIDEO_FOLDER, output_filename)
            try:
                shutil.move(current_video_path, final_path)
                return final_path
            except Exception as e:
                print(f"⚠️ Failed to rename final video: {e}")
                return current_video_path
        
        return current_video_path
    
    def _extend_video(self, generation_id: str, prompt: str, extension_number: int) -> Optional[str]:
        """Extend a specific video generation."""
        try:
            # Create extension request using keyframes
            extension_data = {
                "model": "ray-2",
                "prompt": prompt,
                "keyframes": {
                    "frame0": {
                        "type": "generation",
                        "id": generation_id
                    }
                }
            }
            
            response = requests.post(
                f"{self.base_url}/generations",
                headers=self.headers,
                json=extension_data
            )
            
            if response.status_code != 201:
                print(f"❌ Failed to create extension: {response.status_code} - {response.text}")
                return None
                
            extension_response = response.json()
            new_generation_id = extension_response.get('id')
            
            if not new_generation_id:
                print("❌ No extension generation ID received")
                return None
                
            print(f"✅ Extension created with ID: {new_generation_id}")
            
            # Wait for completion
            video_url = self._wait_for_completion(new_generation_id)
            
            if not video_url:
                return None
            
            # Download the extended video
            extended_video_path = self._download_video(
                video_url, 
                f"extended_{extension_number}_{new_generation_id}.mp4"
            )
            
            # Update the generation ID for next extension
            if extended_video_path:
                self._last_generation_id = new_generation_id
                
            return extended_video_path
            
        except Exception as e:
            print(f"❌ Error extending video: {e}")
            return None
    
    def _generate_continuation_prompt(self, original_prompt: str, extension_number: int) -> str:
        """Generate intelligent continuation prompts based on the original."""
        # Common continuation patterns
        continuation_patterns = {
            1: [
                "camera slowly zooms in",
                "scene transitions smoothly",
                "movement becomes more dynamic",
                "lighting gradually changes",
                "perspective shifts slightly"
            ],
            2: [
                "camera pulls back to reveal more",
                "action intensifies",
                "colors become more vibrant",
                "scene reaches its climax",
                "final dramatic moment"
            ]
        }
        
        # Extract key themes from the original prompt
        themes = {
            "nature": ["forest", "ocean", "mountain", "sunset", "landscape", "tree", "flower", "sky"],
            "urban": ["city", "street", "building", "neon", "traffic", "modern"],
            "abstract": ["particle", "flowing", "geometric", "pattern", "digital", "fluid"],
            "people": ["person", "human", "character", "portrait", "face", "dancing"],
            "animals": ["animal", "bird", "fish", "wildlife", "pet", "creature"]
        }
        
        # Detect theme
        prompt_lower = original_prompt.lower()
        detected_theme = "general"
        for theme, keywords in themes.items():
            if any(keyword in prompt_lower for keyword in keywords):
                detected_theme = theme
                break
        
        # Theme-specific continuations
        theme_continuations = {
            "nature": {
                1: "the scene evolves with gentle natural movement, wind through leaves",
                2: "nature reaches its peak beauty, golden hour lighting intensifies"
            },
            "urban": {
                1: "city life becomes more vibrant, lights start to glow",
                2: "urban energy peaks, bustling activity and bright illumination"
            },
            "abstract": {
                1: "patterns flow and transform elegantly, colors shift",
                2: "abstract forms reach crescendo, dynamic final transformation"
            },
            "people": {
                1: "subjects move with more expression and energy",
                2: "emotional peak, powerful final gestures and expressions"
            },
            "animals": {
                1: "animals become more active and playful",
                2: "wildlife in full motion, natural behaviors intensify"
            },
            "general": {
                1: "scene develops with smooth progression and enhanced details",
                2: "reaches dramatic peak with full visual impact"
            }
        }
        
        # Get theme-specific continuation or fallback to pattern
        if detected_theme in theme_continuations and extension_number in theme_continuations[detected_theme]:
            continuation = theme_continuations[detected_theme][extension_number]
        elif extension_number in continuation_patterns:
            import random
            continuation = random.choice(continuation_patterns[extension_number])
        else:
            continuation = "scene continues to evolve naturally"
        
        # Combine original prompt with continuation
        return f"{original_prompt}, {continuation}"
    
    def _wait_for_completion(self, generation_id: str, max_wait_time: int = 600) -> Optional[str]:
        """
        Wait for video generation to complete.
        
        Args:
            generation_id (str): The generation ID to check
            max_wait_time (int): Maximum time to wait in seconds
            
        Returns:
            str: Video URL if successful, None otherwise
        """
        print("⏳ Waiting for video generation to complete...")
        
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            try:
                response = requests.get(
                    f"{self.base_url}/generations/{generation_id}",
                    headers=self.headers
                )
                
                if response.status_code != 200:
                    print(f"❌ Failed to check status: {response.status_code}")
                    return None
                
                status_data = response.json()
                state = status_data.get('state')
                
                print(f"📊 Current state: {state}")
                
                if state == 'completed':
                    video_url = status_data.get('assets', {}).get('video')
                    if video_url:
                        print("✅ Video generation completed!")
                        return video_url
                    else:
                        print("❌ Video completed but no URL found")
                        return None
                        
                elif state == 'failed':
                    failure_reason = status_data.get('failure_reason', 'Unknown error')
                    print(f"❌ Video generation failed: {failure_reason}")
                    return None
                
                # Still processing, wait before next check
                time.sleep(10)
                
            except Exception as e:
                print(f"❌ Error checking status: {e}")
                time.sleep(10)
        
        print("❌ Video generation timed out")
        return None
    
    def _download_video(self, video_url: str, filename: str) -> Optional[str]:
        """
        Download the generated video.
        
        Args:
            video_url (str): URL of the video to download
            filename (str): Name of the file to save
            
        Returns:
            str: Path to the downloaded file, or None if failed
        """
        print(f"⬇️ Downloading video: {filename}")
        
        try:
            response = requests.get(video_url, stream=True)
            
            if response.status_code != 200:
                print(f"❌ Failed to download video: {response.status_code}")
                return None
            
            file_path = os.path.join(VIDEO_FOLDER, filename)
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            print(f"✅ Video downloaded successfully: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"❌ Error downloading video: {e}")
            return None
    
    def get_generation_status(self, generation_id: str) -> Dict[str, Any]:
        """
        Get the status of a specific generation.
        
        Args:
            generation_id (str): The generation ID to check
            
        Returns:
            dict: Generation status data
        """
        try:
            response = requests.get(
                f"{self.base_url}/generations/{generation_id}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}: {response.text}"}
                
        except Exception as e:
            return {"error": str(e)}


if __name__ == "__main__":
    # Example usage
    generator = LumaVideoGenerator()
    
    # Example prompt
    test_prompt = "A serene sunset over a calm ocean with gentle waves, perfect for looping"
    
    video_path = generator.generate_video(
        prompt=test_prompt,
        aspect_ratio="16:9",
        loop=True,
        output_filename="test_video.mp4"
    )
    
    if video_path:
        print(f"🎉 Video generated successfully: {video_path}")
    else:
        print("❌ Video generation failed")
