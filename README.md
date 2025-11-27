# Video Summarizer 🎥

An AI-powered video summarizer that automatically transcribes, analyzes, and summarizes video content with speaker diarization, sentiment analysis, and multi-language support including **Hindi (Devanagari)** and **Hinglish (code-mixed Hindi-English)**.

## 🎯 Features

- **🎥 Multi-Source Input**: Support for local video files (MP4, AVI, MKV, etc.) and YouTube URLs
- **🎤 Speaker Diarization**: Automatically identifies and separates different speakers
- **📝 Advanced Transcription**: Accurate speech-to-text using OpenAI Whisper
  - **🇮🇳 Hindi Support**: Transcribes in Devanagari script (देवनागरी), not Urdu
  - **🔄 Hinglish Detection**: Automatically detects code-switching between Hindi and English
  - **🎯 Language Switching**: Identifies when speakers switch languages mid-conversation
- **😊 Sentiment Analysis**: Analyzes sentiment (positive/negative/neutral) for each segment
- **📄 AI Summarization**: Generates concise summaries using Facebook's BART model
- **🌍 Multi-Language**: Supports Hindi, English, and Japanese with translation capabilities
- **💾 Multiple Output Formats**: TXT, JSON, and SRT subtitle formats
- **⚡ GPU Acceleration**: CUDA support for faster processing
- **🔄 Auto Cleanup**: Automatically removes temporary files after processing
- **📛 Smart Naming**: Output files named after video titles

## ✨ New: Hindi & Hinglish Transcription

### Key Capabilities:
- ✅ **Devanagari Script**: Hindi always transcribed in देवनागरी, never Urdu/Arabic script
- ✅ **Code-Switching**: Detects when speakers mix Hindi and English (Hinglish)
- ✅ **Auto-Detection**: Automatically identifies language switches mid-conversation
- ✅ **Segment-Level Language**: Each segment labeled with its detected language
- ✅ **Script Validation**: Warns if incorrect script detected

For detailed usage, see [HINDI_HINGLISH_GUIDE.md](HINDI_HINGLISH_GUIDE.md)

## 📋 Requirements

- Python 3.9+
- NVIDIA GPU with CUDA support (recommended)
- FFmpeg
- 8GB+ RAM (16GB recommended)
- Internet connection (for downloading models)

## 🚀 Quick Start

### 1. Setup Environment

```powershell
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
# Install PyTorch with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other packages
pip install openai-whisper pyannote.audio transformers deep-translator yt-dlp moviepy pydub sentencepiece
```

### 3. Get HuggingFace Token

1. Create account: https://huggingface.co
2. Accept model terms:
   - https://huggingface.co/pyannote/speaker-diarization-3.1
   - https://huggingface.co/pyannote/segmentation-3.0
3. Get token: https://huggingface.co/settings/tokens

### 4. Run

```powershell
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --hf-token YOUR_TOKEN
```

## 💻 Usage Examples

### YouTube Video
```powershell
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --hf-token YOUR_TOKEN
```

### Local Video File
```powershell
python main.py "meeting.mp4" --hf-token YOUR_TOKEN
```

### Fast Mode (Skip Speaker Detection)
```powershell
python main.py "video.mp4" --skip-diarization
```

### With Translation
```powershell
python main.py "video.mp4" --source-lang hindi --target-lang english --hf-token YOUR_TOKEN
```

### Multiple Output Formats
```powershell
python main.py "video.mp4" --output-formats txt json srt --hf-token YOUR_TOKEN
```

## 📁 Output

Files are saved in `outputs/` directory, named after the video:

**Example**: `Rick Astley - Never Gonna Give You Up Official Video 4K Remaster.txt`

### Output Contains:
- **Content Summary**: AI-generated overview of the entire video
- **Key Points**: Important moments with timestamps
- **Speaker Summaries**: Summary for each individual speaker
- **Sentiment Analysis**: Emotion breakdown per speaker
- **Full Transcription**: Complete transcript with timestamps and sentiment labels

## 🛠️ Command Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `input_file` | Video file or YouTube URL | `"video.mp4"` |
| `--hf-token` | HuggingFace authentication token | `--hf-token hf_xxx` |
| `--source-lang` | Source language (hi/en/ja) | `--source-lang english` |
| `--target-lang` | Target language for translation | `--target-lang japanese` |
| `--skip-diarization` | Skip speaker identification (faster) | `--skip-diarization` |
| `--merge-gap` | Gap threshold for merging segments (seconds) | `--merge-gap 2.0` |
| `--output-formats` | Output formats (txt, json, srt) | `--output-formats txt json` |

## 📊 Supported Languages

- **English**: `english` or `en`
- **Hindi**: `hindi` or `hi`
- **Japanese**: `japanese` or `ja`

## 🎨 Project Structure

```
video-summary/
├── main.py                    # Application entry point
├── config.py                  # Configuration
├── audio_extractor.py         # Audio extraction
├── speaker_diarization.py     # Speaker identification
├── transcriber.py             # Speech-to-text
├── sentiment_analyzer.py      # Sentiment analysis
├── summarizer.py              # Content summarization
├── translator.py              # Language translation
├── output_formatter.py        # Output generation
├── requirements.txt           # Dependencies
├── outputs/                   # Generated summaries
└── temp/                      # Temp files (auto-cleaned)
```

## 🔧 Configuration

Edit `config.py` to customize:
- Whisper model size
- Audio format
- Output directory
- GPU/CPU settings

## ⚡ Performance

- **GPU Processing**: ~1-2 minutes for a 5-minute video
- **CPU Processing**: ~10-15 minutes for a 5-minute video
- **Memory**: ~4-6GB GPU VRAM, 8GB+ system RAM

## 🐛 Troubleshooting

### YouTube Download Fails
- Update yt-dlp: `pip install --upgrade yt-dlp`
- Check internet connection
- Some videos may be restricted

### Out of Memory
- Use smaller Whisper model in `config.py`
- Close other GPU applications
- Use `--skip-diarization` flag

### Speaker Diarization Fails
- Verify HuggingFace token
- Ensure model terms are accepted
- Use `--skip-diarization` as fallback

## 📦 Models Used

- **Transcription**: OpenAI Whisper
- **Speaker Diarization**: PyAnnote 3.1
- **Sentiment Analysis**: Cardiff NLP XLM-RoBERTa
- **Summarization**: Facebook BART Large CNN
- **Translation**: Google Translate API

## 🎓 Academic Project

Created for NLP Course - 7th Semester Project
