# 🎬 Clip Generator

An AI-powered video generator that creates videos using Luma Labs API and synchronizes them with music for YouTube-ready content. Now available as both a command-line tool and a beautiful web app!

## ✨ Features

- 🤖 **AI Video Generation**: Generate videos using Luma Labs Dream Machine API
- 🎵 **Music Synchronization**: Automatically loop videos to match audio duration
- 📐 **YouTube Optimization**: Output videos in YouTube-recommended format (1920x1080)
- 🔄 **Seamless Looping**: Smart video looping with crossfade transitions
- 📊 **Audio Analysis**: Comprehensive audio file analysis and validation
- 🎛️ **Interactive Mode**: User-friendly command-line interface
- 🌐 **Streamlit Web App**: Beautiful drag-and-drop web interface
- 🤖 **ChatGPT Integration**: AI-powered prompt generation
- 📤 **Drag & Drop**: Easy audio file upload
- 🎯 **Batch Processing**: Process multiple files efficiently

## 🚀 Quick Start

### 1. Setup

```bash
# Clone or download the project
cd clipgenerator

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Edit your existing `.env` file and ensure you have:
```env
# Required
LUMA_API_KEY=your_actual_api_key_here

# Optional (for ChatGPT prompt generation)
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Choose Your Interface

**🌐 Web App (Recommended - New!):**
```bash
# Launch the Streamlit web app
python run_streamlit.py
# Or directly: streamlit run streamlit_app.py
```

**🎛️ Command Line:**
```bash
# Interactive mode
python main.py --interactive

# Direct command
python main.py --prompt "A serene sunset over calm waters" --audio music/my_song.mp3
```

## 📋 Requirements

- Python 3.7+
- FFmpeg (for video/audio processing)
- Luma Labs API key

### Dependencies

All Python dependencies are listed in `requirements.txt`:
- `requests` - API communication
- `moviepy` - Video processing
- `pydub` - Audio processing
- `python-dotenv` - Environment management
- `pillow` - Image processing
- `streamlit` - Web application framework (NEW!)
- `openai` - ChatGPT integration for prompt generation (NEW!)

## 🌐 Streamlit Web App

The new web interface provides an intuitive way to create AI videos:

### Features
- **🎵 Drag & Drop Audio**: Simply drag your music files into the app
- **🤖 AI Prompt Generation**: Use ChatGPT to generate creative video prompts
- **⚙️ Easy Configuration**: Set all parameters through a friendly interface
- **📊 Real-time Progress**: Watch your video generation progress live
- **🎬 Instant Preview**: View and download your videos immediately
- **📂 Video Gallery**: Keep track of all your generated videos

### How to Use
1. **Launch**: Run `python run_streamlit.py`
2. **Configure**: Add your API keys in the sidebar
3. **Upload Audio**: Drag and drop your music file
4. **Generate Prompts**: Let AI create video prompts or write your own
5. **Create Video**: Click generate and watch the magic happen!
6. **Download**: Get your finished video instantly

### Web App Screenshots
The app features a modern, responsive design with:
- Clean, intuitive interface
- Progress indicators for long operations
- Built-in audio and video players
- Downloadable results
- Settings panel for customization

## 🎛️ Command Line Usage

### Command Line Options

```bash
# Interactive mode (recommended for beginners)
python main.py --interactive

# Generate with specific prompt and audio
python main.py --prompt "Your video description" --audio path/to/audio.mp3

# List available audio files
python main.py --list-audio

# Custom output filename
python main.py --prompt "Video prompt" --audio audio.mp3 --output my_video.mp4

# Skip YouTube formatting
python main.py --prompt "Video prompt" --audio audio.mp3 --no-youtube-format
```

### Interactive Mode Features

1. **Generate New Clip**: Create videos from text prompts
2. **List Audio Files**: View all available music with details
3. **Process Existing Video**: Sync existing videos with new audio
4. **Guided Setup**: Step-by-step video creation

## 📁 Project Structure

```
clipgenerator/
├── main.py              # Command-line application entry point
├── streamlit_app.py     # 🌐 Streamlit web application (NEW!)
├── run_streamlit.py     # 🚀 Launch script for web app (NEW!)
├── luma_generator.py    # Luma Labs API integration
├── audio_analyzer.py    # Audio file analysis
├── video_processor.py   # Video processing and looping
├── config.py           # Configuration management
├── setup.py            # Setup and installation script
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (your existing file)
├── music/             # Your music files
├── videos/            # Generated/source videos
└── output/            # Final processed videos
```

## 🎵 Supported Audio Formats

- MP3
- WAV
- FLAC
- AAC
- OGG
- M4A
- WMA

## 🎬 Supported Video Formats

- MP4 (recommended)
- MOV
- AVI
- MKV

## 🔧 Advanced Configuration

### Environment Variables

Create a `.env` file with the following options:

```env
# Required
LUMA_API_KEY=your_luma_api_key

# Optional (defaults shown)
LUMA_API_URL=https://api.lumalabs.ai/dream-machine/v1
MUSIC_FOLDER=./music
VIDEO_FOLDER=./videos
OUTPUT_FOLDER=./output
```

### Video Generation Parameters

The script automatically optimizes videos for:
- **Aspect Ratio**: 16:9 (YouTube standard)
- **Resolution**: 1920x1080 (Full HD)
- **Codec**: H.264 with AAC audio
- **Loop Compatibility**: Seamless transitions

## 🎯 Best Practices

### For Video Prompts

- Be specific and descriptive
- Include lighting and mood details
- Mention if you want motion or static scenes
- Consider loop-friendly descriptions

**Good Examples:**
- "A peaceful sunset over calm ocean waves, golden hour lighting"
- "Gentle rain drops on a window with soft bokeh background"
- "Abstract flowing particles in deep blue space"

### For Audio

- Use high-quality audio files (at least 128kbps)
- Ensure audio files are properly formatted
- Consider the video length when choosing music
- Test audio files with the analyzer before processing

### For YouTube

- Generated videos are automatically optimized for YouTube
- Use 16:9 aspect ratio prompts when possible
- Keep videos under 15 minutes for best processing
- Ensure audio quality meets platform standards

## 🐛 Troubleshooting

### Common Issues

**FFmpeg not found:**
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

**API Key Issues:**
- Verify your Luma Labs API key is correct
- Check if you have API credits remaining
- Ensure the API key has proper permissions

**Video Generation Fails:**
- Check your internet connection
- Verify the prompt is appropriate (no prohibited content)
- Try a simpler prompt if complex ones fail

**Audio Processing Errors:**
- Ensure audio file is not corrupted
- Check if the file format is supported
- Try converting audio to MP3 format

**Memory Issues:**
- Close other applications
- Use shorter audio files for testing
- Check available disk space

**Streamlit App Issues:**
- If the app won't start, run: `pip install -r requirements.txt`
- For port conflicts, edit `run_streamlit.py` and change the port number
- If uploads fail, check file size limits and format support
- For API key errors, verify keys in both `.env` file and app sidebar

## 📚 API Reference

### LumaVideoGenerator

```python
generator = LumaVideoGenerator(api_key="your_key")
video_path = generator.generate_video(
    prompt="Your prompt",
    aspect_ratio="16:9",
    loop=True,
    output_filename="my_video.mp4"
)
```

### AudioAnalyzer

```python
analyzer = AudioAnalyzer()
audio_info = analyzer.get_audio_info("music/song.mp3")
duration = analyzer.get_duration("music/song.mp3")
```

### VideoProcessor

```python
processor = VideoProcessor()
final_video = processor.create_youtube_ready_video(
    video_path="videos/input.mp4",
    audio_path="music/song.mp3"
)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. Please check with Luma Labs regarding their API terms of service.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the examples
3. Test with simple prompts first
4. Verify all dependencies are installed

## 🔮 Future Features

- [ ] Multiple aspect ratio support
- [ ] Batch processing mode
- [ ] Custom video effects
- [ ] Audio crossfading
- [ ] Preset prompt templates
- [ ] Video quality options
- [ ] Progress indicators
- [ ] Video preview generation

---

Made with ❤️ for content creators
