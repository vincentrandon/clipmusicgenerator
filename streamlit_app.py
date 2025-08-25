#!/usr/bin/env python3
"""
Clip Generator - Streamlit Web App
AI Video Creator with Music Sync and ChatGPT Integration
"""

import streamlit as st
import os
import tempfile
import time
from typing import Optional, List
import openai
from datetime import datetime

# Import our existing modules
from luma_generator import LumaVideoGenerator
try:
    from audio_analyzer import AudioAnalyzer
except ImportError:
    from audio_analyzer_alt import AudioAnalyzerAlt as AudioAnalyzer
    st.info("📝 Using alternative audio analyzer (Python 3.13+ compatibility)")
from video_processor import VideoProcessor
from config import MUSIC_FOLDER, VIDEO_FOLDER, OUTPUT_FOLDER

# Page configuration
st.set_page_config(
    page_title="🎬 Clip Generator",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .feature-box {
        background: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .error-box {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .video-container {
        border: 2px solid #667eea;
        border-radius: 10px;
        padding: 20px;
        margin: 20px 0;
    }
</style>
""", unsafe_allow_html=True)


class StreamlitClipGenerator:
    """Streamlit version of the Clip Generator with enhanced UI."""
    
    def __init__(self):
        """Initialize the Streamlit Clip Generator."""
        self.init_session_state()
        
        # Initialize components
        try:
            self.luma_generator = LumaVideoGenerator()
            self.audio_analyzer = AudioAnalyzer()
            self.video_processor = VideoProcessor()
        except Exception as e:
            st.error(f"❌ Failed to initialize components: {e}")
            st.info("💡 Make sure you have set your LUMA_API_KEY in a .env file")
            st.stop()
    
    def init_session_state(self):
        """Initialize Streamlit session state."""
        if 'generated_videos' not in st.session_state:
            st.session_state.generated_videos = []
        if 'current_audio_file' not in st.session_state:
            st.session_state.current_audio_file = None
        if 'generation_in_progress' not in st.session_state:
            st.session_state.generation_in_progress = False
        if 'chatgpt_prompts' not in st.session_state:
            st.session_state.chatgpt_prompts = []
        if 'music_generation_result' not in st.session_state:
            st.session_state.music_generation_result = None
    
    def render_header(self):
        """Render the main header."""
        st.markdown("""
        <div class="main-header">
            <h1>🎬 AI Clip Generator</h1>
            <p>Create music with AI and generate stunning videos synchronized with your sound using Luma Labs</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Quick workflow guide
        with st.expander("🚀 Workflow rapide", expanded=False):
            st.markdown("""
            **Option 1 - Création complète avec IA:**
            1. 🎼 Générez votre musique avec l'IA (thème + prompt Suno)
            2. 🎵 Créez votre musique sur Suno AI
            3. 📤 Uploadez le fichier audio créé
            4. 🤖 Générez des prompts vidéo adaptés
            5. 🎬 Créez votre clip final!
            
            **Option 2 - Upload musique existante:**
            1. 📤 Uploadez votre fichier audio
            2. 🤖 Générez ou écrivez vos prompts vidéo
            3. 🎬 Créez votre clip!
            """)
    
    def render_sidebar(self):
        """Render the sidebar with configuration options."""
        st.sidebar.header("⚙️ Configuration")
        
        # API Keys section
        st.sidebar.subheader("🔑 API Keys")
        
        # Luma API Key
        luma_key = st.sidebar.text_input(
            "Luma Labs API Key",
            value=os.getenv('LUMA_API_KEY', ''),
            type="password",
            help="Your Luma Labs API key for video generation"
        )
        if luma_key and luma_key != os.getenv('LUMA_API_KEY'):
            os.environ['LUMA_API_KEY'] = luma_key
        
        # OpenAI API Key
        openai_key = st.sidebar.text_input(
            "OpenAI API Key (for ChatGPT prompts)",
            value=os.getenv('OPENAI_API_KEY', ''),
            type="password",
            help="Your OpenAI API key for prompt generation"
        )
        if openai_key:
            os.environ['OPENAI_API_KEY'] = openai_key
            openai.api_key = openai_key
        
        st.sidebar.divider()
        
        # Video settings
        st.sidebar.subheader("🎥 Video Settings")
        
        video_duration = st.sidebar.slider(
            "Video Duration (seconds)",
            min_value=5.0,
            max_value=30.0,
            value=12.0,
            step=1.0,
            help="Duration of the generated video before looping"
        )
        
        aspect_ratio = st.sidebar.selectbox(
            "Aspect Ratio",
            ["16:9", "9:16", "1:1"],
            index=0,
            help="Video aspect ratio"
        )
        
        youtube_ready = st.sidebar.checkbox(
            "YouTube Ready (1920x1080)",
            value=True,
            help="Resize video to YouTube recommended dimensions"
        )
        
        st.sidebar.divider()
        
        # Statistics
        st.sidebar.subheader("📊 Statistics")
        st.sidebar.metric("Generated Videos", len(st.session_state.generated_videos))
        
        if st.session_state.current_audio_file:
            st.sidebar.info(f"🎵 Current Audio: {os.path.basename(st.session_state.current_audio_file)}")
        
        return {
            'video_duration': video_duration,
            'aspect_ratio': aspect_ratio,
            'youtube_ready': youtube_ready,
            'luma_key': luma_key,
            'openai_key': openai_key
        }
    
    def music_generation_section(self, settings):
        """Render the music generation section for creating music with AI."""
        st.header("🎼 Step 1: Generate Your Music (Optional)")
        
        # Toggle between music generation and upload
        music_mode = st.radio(
            "Choose your music approach:",
            ["📤 Upload existing music", "🎼 Generate new music with AI"],
            horizontal=True
        )
        
        if music_mode == "🎼 Generate new music with AI":
            return self.render_music_generation_interface(settings)
        else:
            return self.audio_upload_section()
    
    def render_music_generation_interface(self, settings):
        """Render the AI music generation interface."""
        st.subheader("🤖 AI Music Generation")
        
        if not settings['openai_key']:
            st.warning("⚠️ OpenAI API key required for music generation. Add it in the sidebar.")
            st.info("This feature uses ChatGPT to help you create music prompts and lyrics.")
            return None
        
        # Music theme input
        col1, col2 = st.columns([2, 1])
        
        with col1:
            music_theme = st.text_area(
                "Décris le thème de ta musique",
                placeholder="ex: 'Une chanson énergique sur l'été, la liberté et les vacances à la plage'",
                help="Décris l'ambiance, le style et le message que tu veux dans ta musique"
            )
            
            music_style = st.selectbox(
                "Style musical",
                [
                    "Pop énergique",
                    "Électro dansante", 
                    "Hip-hop moderne",
                    "Rock alternatif",
                    "R&B smooth",
                    "Reggaeton",
                    "Afrobeat",
                    "Synthwave",
                    "Indie folk",
                    "Trap mélodique",
                    "Personnalisé"
                ]
            )
            
            if music_style == "Personnalisé":
                custom_style = st.text_input(
                    "Style personnalisé",
                    placeholder="Décris ton style musical unique"
                )
                music_style = custom_style if custom_style else "Pop énergique"
        
        with col2:
            st.subheader("🎛️ Paramètres")
            
            language = st.selectbox(
                "Langue des paroles",
                ["Français", "English", "Español", "Deutsch", "Italiano"]
            )
            
            song_length = st.selectbox(
                "Durée de la chanson",
                ["Court (1-2 min)", "Moyen (2-3 min)", "Long (3-4 min)"]
            )
            
            include_lyrics = st.checkbox(
                "Inclure des paroles",
                value=True,
                help="Générer des paroles en plus du prompt musical"
            )
        
        # Generate music prompts button
        if st.button("🎵 Générer les prompts musicaux", type="primary", disabled=not music_theme):
            if music_theme:
                with st.spinner("🎼 Génération des prompts musicaux avec ChatGPT..."):
                    music_result = self.generate_music_prompts(
                        theme=music_theme,
                        style=music_style,
                        language=language,
                        length=song_length,
                        include_lyrics=include_lyrics,
                        api_key=settings['openai_key']
                    )
                    
                    if music_result:
                        st.session_state.music_generation_result = music_result
                        st.success("✅ Prompts musicaux générés!")
                    else:
                        st.error("❌ Échec de la génération. Vérifiez votre clé API OpenAI.")
        
        # Display generated music prompts
        if hasattr(st.session_state, 'music_generation_result') and st.session_state.music_generation_result:
            self.display_music_generation_result(st.session_state.music_generation_result)
        
        st.info("💡 Une fois que vous avez vos prompts, utilisez Suno AI ou un autre générateur de musique pour créer votre audio, puis revenez l'uploader ci-dessous.")
        
        # Still show upload section for the generated music
        return self.audio_upload_section()
    
    def generate_music_prompts(self, theme: str, style: str, language: str, 
                             length: str, include_lyrics: bool, api_key: str) -> dict:
        """Generate music prompts and lyrics using ChatGPT."""
        try:
            openai.api_key = api_key
            
            # Create system prompt for music generation
            system_prompt = f"""Tu es un expert en création musicale, spécialisé dans les prompts pour Suno AI et l'écriture de paroles professionnelles.

CONTEXTE: L'utilisateur veut créer une musique avec ces paramètres:
- Thème: {theme}
- Style: {style}  
- Langue: {language}
- Durée: {length}
- Avec paroles: {include_lyrics}

MISSION: Créer un contenu musical professionnel et créatif.

INSTRUCTIONS STRICTES:

## 1. PROMPT SUNO AI
Génère un prompt technique précis avec:
- Style musical exact (ex: "trap mélodique, 808s, hi-hats rapides, piano mélancolique")
- Instruments spécifiques (ex: "acoustic guitar, soft drums, warm bass, strings")
- Ambiance/mood (ex: "nostalgic, melancholic, uplifting, energetic")
- Tempo et structure (ex: "120 BPM, verse-chorus structure")
- Production style (ex: "lo-fi production, reverb vocals, compressed drums")

Format: Liste d'éléments séparés par des virgules, style professionnel.

## 2. PAROLES {"COMPLÈTES" if include_lyrics else "PAS DEMANDÉES"}
{"Écris des paroles complètes et créatives avec:" if include_lyrics else ""}
{"- Structure EXACTE: [Intro], [Couplet 1], [Refrain], [Couplet 2], [Refrain], [Pont], [Refrain Final], [Outro]" if include_lyrics else ""}
{"- RIMES OBLIGATOIRES: Chaque fin de ligne doit rimer (ABAB, AABB, ou ABCB)" if include_lyrics else ""}
{"- PARAGRAPHES: Sépare chaque section par une ligne vide" if include_lyrics else ""}
{"- FLOW NATUREL: Respecte la métrique et le rythme" if include_lyrics else ""}
{"- Émotion et storytelling authentiques" if include_lyrics else ""}
{"- Cohérence thématique avec le style musical" if include_lyrics else ""}

## 3. CONSEILS TECHNIQUES
- Paramètres Suno optimaux
- Astuces de production
- Variations possibles

QUALITÉ REQUISE: Niveau professionnel, créatif, détaillé."""
            
            user_prompt = f"Génère-moi une musique sur le thème: '{theme}'. Tu me donnes les paroles ainsi que le prompt à donner à Suno. Style musical: {style}."
            
            response = openai.chat.completions.create(
                model="gpt-5-nano",  # Use GPT-5 nano
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_completion_tokens=15000  # GPT-5 nano needs more tokens for reasoning + output
            )
            
            content = response.choices[0].message.content
            
            # Debug: check if content is empty
            if not content or content.strip() == "":
                st.error("🐛 Réponse vide de GPT-5 nano - Le modèle a utilisé tous ses tokens pour le raisonnement interne.")
                st.write(f"Debug - Finish reason: {response.choices[0].finish_reason}")
                st.write(f"Debug - Reasoning tokens: {response.usage.completion_tokens_details.reasoning_tokens}")
                st.write(f"Debug - Total completion tokens: {response.usage.completion_tokens}")
                st.warning("💡 Essayez d'augmenter max_completion_tokens ou de simplifier le prompt.")
                return None
            
            # Parse the response into structured sections
            return self.parse_music_generation_response(content, include_lyrics)
            
        except Exception as e:
            st.error(f"Erreur lors de la génération musicale: {e}")
            return None
    
    def parse_music_generation_response(self, content: str, include_lyrics: bool) -> dict:
        """Parse the ChatGPT response into structured music data."""
        result = {
            'suno_prompt': '',
            'lyrics': '',
            'tips': '',
            'full_response': content
        }
        
        # Split content into major sections
        sections = content.split('\n\n')  # Double line breaks separate sections
        
        current_section = None
        suno_content = []
        lyrics_content = []
        tips_content = []
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
                
            section_lower = section.lower()
            
            # Identify section type
            if any(keyword in section_lower for keyword in ['prompt suno', 'suno ai']):
                current_section = 'suno'
                # Extract the actual prompt (usually after the header)
                lines = section.split('\n')
                for line in lines[1:]:  # Skip header
                    line = line.strip()
                    if line and ',' in line:  # Looks like comma-separated prompt
                        suno_content.append(line)
                        
            elif any(keyword in section_lower for keyword in ['paroles complètes', 'paroles', 'lyrics']):
                current_section = 'lyrics'
                # Extract lyrics, keeping structure
                lines = section.split('\n')
                in_lyrics = False
                for line in lines:
                    line = line.strip()
                    if line.startswith('[') or in_lyrics:  # Start of lyrics or continuation
                        in_lyrics = True
                        lyrics_content.append(line)
                        
            elif any(keyword in section_lower for keyword in ['conseils techniques', 'conseils', 'tips']):
                current_section = 'tips'
                tips_content.append(section)
                
            else:
                # Continue adding to current section
                if current_section == 'suno' and ',' in section:
                    suno_content.append(section)
                elif current_section == 'lyrics' and ('[' in section or any(x in section_lower for x in ['couplet', 'refrain', 'intro', 'outro', 'pont'])):
                    lyrics_content.append(section)
                elif current_section == 'tips':
                    tips_content.append(section)
        
        # Clean and format results
        if suno_content:
            # Take the longest comma-separated line as the main prompt
            best_prompt = max(suno_content, key=lambda x: x.count(','))
            result['suno_prompt'] = best_prompt.strip()
        
        if lyrics_content:
            # Format lyrics with proper line breaks
            formatted_lyrics = []
            for content in lyrics_content:
                lines = content.split('\n')
                current_part = []
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                        
                    if line.startswith('['):  # New section
                        if current_part:
                            formatted_lyrics.append('\n'.join(current_part))
                            current_part = []
                        current_part.append(line)
                    else:
                        current_part.append(line)
                
                if current_part:
                    formatted_lyrics.append('\n'.join(current_part))
            
            result['lyrics'] = '\n\n'.join(formatted_lyrics)
        
        if tips_content:
            result['tips'] = '\n\n'.join(tips_content)
        
        return result
    
    def display_music_generation_result(self, music_result: dict):
        """Display the generated music prompts and lyrics."""
        st.subheader("🎼 Résultats de la génération musicale")
        
        # Suno AI Prompt
        with st.expander("🎵 Prompt pour Suno AI", expanded=True):
            if music_result.get('suno_prompt'):
                st.text_area(
                    "Copiez ce prompt dans Suno AI:",
                    value=music_result['suno_prompt'],
                    height=100,
                    key="suno_prompt_display"
                )
                if st.button("📋 Copier le prompt Suno", key="copy_suno"):
                    st.success("✅ Prompt copié! (Copiez manuellement le texte ci-dessus)")
            else:
                st.write(music_result.get('full_response', 'Aucun prompt généré'))
        
        # Lyrics
        if music_result.get('lyrics'):
            with st.expander("🎤 Paroles générées", expanded=True):
                st.text_area(
                    "Paroles de votre chanson:",
                    value=music_result['lyrics'],
                    height=200,
                    key="lyrics_display"
                )
                if st.button("📋 Copier les paroles", key="copy_lyrics"):
                    st.success("✅ Paroles copiées! (Copiez manuellement le texte ci-dessus)")
        
        # Tips
        if music_result.get('tips'):
            with st.expander("💡 Conseils d'optimisation"):
                st.markdown(music_result['tips'])
        
        # Full response fallback
        if not any([music_result.get('suno_prompt'), music_result.get('lyrics'), music_result.get('tips')]):
            with st.expander("📝 Réponse complète"):
                st.markdown(music_result.get('full_response', 'Aucune réponse générée'))
        
        # Quick actions
        st.subheader("🚀 Étapes suivantes")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("1️⃣ **Suno AI**\nUtilisez le prompt généré dans Suno AI pour créer votre musique")
        
        with col2:
            st.info("2️⃣ **Télécharger**\nTéléchargez votre musique générée")
        
        with col3:
            st.info("3️⃣ **Upload**\nRevenez uploader votre fichier audio ci-dessous")

    def audio_upload_section(self):
        """Render the audio upload section with drag and drop."""
        st.header("🎵 Step 2: Upload Your Music")
        
        # File uploader with drag and drop
        uploaded_file = st.file_uploader(
            "Drag and drop your audio file here or click to browse",
            type=['mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a', 'wma'],
            help="Supported formats: MP3, WAV, FLAC, AAC, OGG, M4A, WMA"
        )
        
        if uploaded_file is not None:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                temp_audio_path = tmp_file.name
            
            st.session_state.current_audio_file = temp_audio_path
            
            # Display audio info
            audio_info = self.audio_analyzer.get_audio_info(temp_audio_path)
            
            if "error" not in audio_info:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Duration", audio_info['duration_formatted'])
                
                with col2:
                    st.metric("Sample Rate", f"{audio_info['sample_rate']} Hz")
                
                with col3:
                    st.metric("Channels", audio_info['channels'])
                
                # Audio player
                st.audio(uploaded_file.getvalue(), format=f"audio/{uploaded_file.name.split('.')[-1]}")
                
                st.success(f"✅ Audio file loaded: {uploaded_file.name}")
                return temp_audio_path
            else:
                st.error(f"❌ Error analyzing audio: {audio_info['error']}")
                return None
        
        # Alternative: Select from existing files
        st.subheader("📁 Or select from existing files")
        existing_files = self.audio_analyzer.find_music_files()
        
        if existing_files:
            selected_file = st.selectbox(
                "Choose an existing audio file",
                options=[None] + existing_files,
                format_func=lambda x: "Select a file..." if x is None else os.path.basename(x)
            )
            
            if selected_file:
                st.session_state.current_audio_file = selected_file
                
                # Display info for selected file
                audio_info = self.audio_analyzer.get_audio_info(selected_file)
                if "error" not in audio_info:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Duration", audio_info['duration_formatted'])
                    
                    with col2:
                        st.metric("Sample Rate", f"{audio_info['sample_rate']} Hz")
                    
                    with col3:
                        st.metric("Channels", audio_info['channels'])
                    
                    # Audio player for existing file
                    st.audio(selected_file)
                    st.success(f"✅ Selected: {os.path.basename(selected_file)}")
                    
                return selected_file
        else:
            st.info("No existing audio files found. Upload a new file above.")
        
        return None
    
    def chatgpt_prompt_section(self, settings):
        """Render the ChatGPT prompt generation section."""
        st.header("🤖 Step 3: Generate Video Prompts with AI")
        
        if not settings['openai_key']:
            st.warning("⚠️ OpenAI API key required for AI prompt generation. Add it in the sidebar.")
            return self.manual_prompt_section()
        
        # Check if we have music generation context
        music_context = ""
        if hasattr(st.session_state, 'music_generation_result') and st.session_state.music_generation_result:
            st.info("🎼 Utilisation du contexte musical généré précédemment pour créer des prompts vidéo adaptés!")
            music_context = f"Musique générée: {st.session_state.music_generation_result.get('suno_prompt', '')}"
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if music_context:
                music_description = st.text_area(
                    "Description musicale (pré-remplie à partir de votre génération)",
                    value=music_context,
                    help="Cette description est basée sur votre musique générée. Vous pouvez la modifier."
                )
            else:
                music_description = st.text_area(
                    "Describe your music style/mood",
                    placeholder="e.g., 'Upbeat electronic dance music with heavy bass' or 'Calm acoustic guitar with nature sounds'",
                    help="Describe the style, mood, and characteristics of your music"
                )
            
            video_style = st.selectbox(
                "Video Style",
                [
                    "Abstract/Artistic",
                    "Nature/Landscape", 
                    "Urban/City",
                    "Space/Cosmic",
                    "Underwater",
                    "Digital/Tech",
                    "Retro/Vintage",
                    "Minimalist",
                    "Cinematic",
                    "Custom"
                ]
            )
            
            if video_style == "Custom":
                custom_style = st.text_input(
                    "Custom Style",
                    placeholder="Describe your custom video style"
                )
                video_style = custom_style if custom_style else "Cinematic"
        
        with col2:
            st.subheader("🎨 AI Options")
            
            num_prompts = st.slider(
                "Number of prompts to generate",
                min_value=1,
                max_value=5,
                value=3
            )
            
            creativity = st.slider(
                "Creativity Level",
                min_value=0.1,
                max_value=2.0,
                value=0.8,
                step=0.1,
                help="Higher values = more creative/unusual prompts"
            )
        
        # Generate prompts button
        if st.button("🚀 Generate AI Prompts", type="primary", disabled=not music_description):
            if music_description:
                with st.spinner("🤖 Generating creative prompts with ChatGPT..."):
                    prompts = self.generate_chatgpt_prompts(
                        music_description, 
                        video_style, 
                        num_prompts,
                        creativity,
                        settings['openai_key']
                    )
                    
                    if prompts:
                        st.session_state.chatgpt_prompts = prompts
                        st.success(f"✅ Generated {len(prompts)} prompts!")
                    else:
                        st.error("❌ Failed to generate prompts. Check your OpenAI API key.")
        
        # Display generated prompts
        if st.session_state.chatgpt_prompts:
            st.subheader("🎯 Generated Prompts")
            
            selected_prompt = st.radio(
                "Choose a prompt for your video:",
                options=st.session_state.chatgpt_prompts,
                help="Select the prompt that best matches your vision"
            )
            
            # Option to edit the selected prompt
            final_prompt = st.text_area(
                "Edit your chosen prompt (optional)",
                value=selected_prompt,
                help="You can modify the prompt before generating the video"
            )
            
            return final_prompt
        
        # Fallback to manual prompt if no AI prompts
        return self.manual_prompt_section()
    
    def manual_prompt_section(self):
        """Fallback manual prompt input section."""
        st.subheader("✍️ Manual Prompt Entry")
        
        prompt = st.text_area(
            "Enter your video prompt",
            placeholder="e.g., 'A peaceful sunset over the ocean with gentle waves, perfect for looping'",
            help="Describe the video you want to generate"
        )
        
        # Prompt suggestions
        with st.expander("💡 Prompt Ideas"):
            st.write("""
            **Nature:** Sunset over mountains, ocean waves, forest path, falling leaves
            **Abstract:** Flowing particles, geometric patterns, color gradients, liquid motion
            **Urban:** City lights at night, busy street time-lapse, neon reflections
            **Space:** Rotating galaxy, nebula clouds, asteroid field, planet surface
            **Cinematic:** Epic landscape reveal, dramatic lighting, slow-motion sequences
            """)
        
        return prompt
    
    def generate_chatgpt_prompts(self, music_description: str, video_style: str, 
                                num_prompts: int, creativity: float, api_key: str) -> List[str]:
        """Generate video prompts using ChatGPT."""
        try:
            openai.api_key = api_key
            
            system_prompt = f"""You are a creative video prompt generator for AI video generation. 
            Create {num_prompts} distinct, visually rich prompts for videos that will be synchronized with music.
            
            Music description: {music_description}
            Video style preference: {video_style}
            
            Guidelines:
            - Each prompt should be 1-2 sentences max
            - Focus on visual elements, movement, and atmosphere
            - Make prompts loop-friendly (good for repeating)
            - Avoid text, faces, or complex narratives
            - Include lighting, color, and mood descriptors
            - Consider the music's energy and style
            
            Return only the prompts, numbered 1-{num_prompts}."""
            
            response = openai.chat.completions.create(
                model="gpt-5-nano",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Generate {num_prompts} creative video prompts."}
                ],
                max_completion_tokens=10000  # More tokens for reasoning + video prompts
            )
            
            content = response.choices[0].message.content
            
            # Parse the numbered prompts
            prompts = []
            for line in content.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    # Remove numbering and clean up
                    prompt = line.split('.', 1)[-1].split('-', 1)[-1].strip()
                    if prompt:
                        prompts.append(prompt)
            
            return prompts[:num_prompts]
            
        except Exception as e:
            st.error(f"Error generating prompts: {e}")
            # Debug info for video prompts
            st.write(f"Debug - Video prompt error: {type(e).__name__}: {str(e)}")
            return []
    
    def video_generation_section(self, settings, audio_file, prompt):
        """Render the video generation section."""
        st.header("🎬 Step 4: Generate Your Video")
        
        if not audio_file:
            st.warning("⚠️ Please upload an audio file first.")
            return
        
        if not prompt:
            st.warning("⚠️ Please enter or generate a video prompt.")
            return
        
        # Display current settings
        with st.expander("📋 Generation Settings", expanded=False):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**Duration:** {settings['video_duration']}s")
                st.write(f"**Aspect Ratio:** {settings['aspect_ratio']}")
            with col2:
                st.write(f"**YouTube Ready:** {'Yes' if settings['youtube_ready'] else 'No'}")
                st.write(f"**Audio:** {os.path.basename(audio_file)}")
            with col3:
                st.write(f"**Prompt:** {prompt[:50]}...")
        
        # Extension prompts for longer videos
        extension_prompts = None
        if settings['video_duration'] > 5.0:
            extensions_needed = int((settings['video_duration'] - 5.0) / 5.0)
            if (settings['video_duration'] - 5.0) % 5.0 > 0:
                extensions_needed += 1
            
            if extensions_needed > 0:
                st.subheader("🎨 Video Extensions")
                st.info(f"Your {settings['video_duration']}s video needs {extensions_needed} extension(s). Add custom prompts or use auto-generated ones.")
                
                use_custom_extensions = st.checkbox("Use custom extension prompts")
                
                if use_custom_extensions:
                    extension_prompts = []
                    for i in range(extensions_needed):
                        ext_prompt = st.text_input(
                            f"Extension {i+1} prompt",
                            placeholder=f"Describe how the scene evolves in part {i+2}...",
                            key=f"ext_prompt_{i}"
                        )
                        if ext_prompt:
                            extension_prompts.append(ext_prompt)
                    
                    if len(extension_prompts) < extensions_needed:
                        st.info(f"Will use auto-generated prompts for remaining {extensions_needed - len(extension_prompts)} extensions.")
        
        # Generate video button
        if st.button("🚀 Generate Video", type="primary", disabled=st.session_state.generation_in_progress):
            st.session_state.generation_in_progress = True
            
            # Generate video with progress tracking
            result = self.generate_video_with_progress(
                prompt=prompt,
                audio_path=audio_file,
                settings=settings,
                extension_prompts=extension_prompts
            )
            
            st.session_state.generation_in_progress = False
            
            if result:
                st.session_state.generated_videos.append(result)
                st.success("🎉 Video generated successfully!")
                
                # Display the generated video
                self.display_video_result(result)
            else:
                st.error("❌ Video generation failed. Check the logs for details.")
    
    def generate_video_with_progress(self, prompt: str, audio_path: str, 
                                   settings: dict, extension_prompts: list = None) -> Optional[str]:
        """Generate video with progress updates."""
        
        # Create progress containers
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Step 1: Validate audio
            status_text.text("🎵 Validating audio file...")
            progress_bar.progress(10)
            
            if not self.audio_analyzer.validate_audio_file(audio_path):
                status_text.error("❌ Audio validation failed")
                return None
            
            # Step 2: Get audio information
            status_text.text("📊 Analyzing audio...")
            progress_bar.progress(20)
            
            audio_info = self.audio_analyzer.get_audio_info(audio_path)
            if "error" in audio_info:
                status_text.error(f"❌ Audio analysis failed: {audio_info['error']}")
                return None
            
            # Step 3: Generate video
            status_text.text("🎬 Generating video with Luma Labs...")
            progress_bar.progress(30)
            
            # Generate output filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"clip_{timestamp}.mp4"
            
            video_path = self.luma_generator.generate_video(
                prompt=prompt,
                aspect_ratio=settings['aspect_ratio'],
                loop=True,
                target_duration=settings['video_duration'],
                extension_prompts=extension_prompts,
                output_filename=output_filename
            )
            
            if not video_path:
                status_text.error("❌ Video generation failed")
                return None
            
            progress_bar.progress(70)
            
            # Step 4: Process video
            status_text.text("🔧 Processing video to match audio...")
            
            if settings['youtube_ready']:
                final_video = self.video_processor.create_youtube_ready_video(
                    video_path=video_path,
                    audio_path=audio_path,
                    output_filename=f"final_{output_filename}"
                )
            else:
                final_video = self.video_processor.loop_video_to_audio(
                    video_path=video_path,
                    audio_path=audio_path,
                    output_filename=f"final_{output_filename}"
                )
            
            progress_bar.progress(100)
            status_text.success("✅ Video generation complete!")
            
            # Clean up progress indicators
            time.sleep(2)
            progress_bar.empty()
            status_text.empty()
            
            return final_video
            
        except Exception as e:
            status_text.error(f"❌ Error during generation: {e}")
            return None
    
    def display_video_result(self, video_path: str):
        """Display the generated video result."""
        st.markdown("""
        <div class="video-container">
            <h3>🎬 Your Generated Video</h3>
        </div>
        """, unsafe_allow_html=True)
        
        if os.path.exists(video_path):
            # Display video
            st.video(video_path)
            
            # Video information
            video_info = self.video_processor.get_video_info(video_path)
            
            if "error" not in video_info:
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Duration", f"{video_info['duration']:.1f}s")
                
                with col2:
                    st.metric("Resolution", f"{video_info['width']}x{video_info['height']}")
                
                with col3:
                    st.metric("FPS", f"{video_info['fps']:.1f}")
                
                with col4:
                    st.metric("File Size", f"{video_info['file_size_mb']:.1f} MB")
            
            # Download button
            with open(video_path, 'rb') as file:
                st.download_button(
                    label="📥 Download Video",
                    data=file.read(),
                    file_name=os.path.basename(video_path),
                    mime="video/mp4"
                )
        else:
            st.error(f"❌ Video file not found: {video_path}")
    
    def video_gallery_section(self):
        """Display gallery of generated videos."""
        if st.session_state.generated_videos:
            st.header("🎬 Your Video Gallery")
            
            # Display videos in a grid
            cols = st.columns(2)
            
            for i, video_path in enumerate(st.session_state.generated_videos):
                with cols[i % 2]:
                    if os.path.exists(video_path):
                        st.subheader(f"Video {i+1}")
                        st.video(video_path)
                        
                        # Download button for each video
                        with open(video_path, 'rb') as file:
                            st.download_button(
                                label=f"📥 Download Video {i+1}",
                                data=file.read(),
                                file_name=os.path.basename(video_path),
                                mime="video/mp4",
                                key=f"download_{i}"
                            )
                    else:
                        st.error(f"Video {i+1} not found")
            
            # Clear gallery button
            if st.button("🗑️ Clear Gallery"):
                st.session_state.generated_videos = []
                st.rerun()
    
    def run(self):
        """Run the Streamlit app."""
        self.render_header()
        
        # Sidebar settings
        settings = self.render_sidebar()
        
        # Main content
        # Step 1: Music generation or upload
        audio_file = self.music_generation_section(settings)
        
        st.divider()
        
        # Step 2: Prompt generation (integrated with music context)
        prompt = self.chatgpt_prompt_section(settings)
        
        st.divider()
        
        # Step 3: Video generation
        self.video_generation_section(settings, audio_file, prompt)
        
        st.divider()
        
        # Video gallery
        self.video_gallery_section()


def main():
    """Main entry point for the Streamlit app."""
    try:
        app = StreamlitClipGenerator()
        app.run()
    except Exception as e:
        st.error(f"❌ Application error: {e}")
        st.info("💡 Make sure all dependencies are installed and API keys are configured.")


if __name__ == "__main__":
    main()
