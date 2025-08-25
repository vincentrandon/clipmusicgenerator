import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Luma Labs API Configuration
LUMA_API_KEY = os.getenv('LUMA_API_KEY')
LUMA_API_URL = os.getenv('LUMA_API_URL', 'https://api.lumalabs.ai/dream-machine/v1')

# OpenAI API Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# File paths
MUSIC_FOLDER = os.getenv('MUSIC_FOLDER', './music')
VIDEO_FOLDER = os.getenv('VIDEO_FOLDER', './videos')
OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', './output')

# Ensure directories exist
os.makedirs(MUSIC_FOLDER, exist_ok=True)
os.makedirs(VIDEO_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
