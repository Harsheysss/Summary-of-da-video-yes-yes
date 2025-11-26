import yt_dlp
import os
import sys
import subprocess

def open_folder(path):
    """
    Opens the specified folder in the default file explorer.
    """
    print(f"Opening download folder: {path}")
    if sys.platform == 'win32':
        os.startfile(path)
    elif sys.platform == 'darwin': # macOS
        subprocess.run(['open', path])
    else: # Linux
        subprocess.run(['xdg-open', path])

def download_media(url, choice):
    """
    Downloads media from a URL based on the user's choice.
    """
    download_folder = "YT_Downloads"
    if not os.path.exists(download_folder):
        os.makedirs(download_folder)

    ydl_opts = {}

    # --- Configure options based on user choice ---
    if choice == '1': # Complete Video
        print("\nConfiguring for: Complete Video (Video + Audio)...")
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'outtmpl': os.path.join(download_folder, '%(title)s.%(ext)s'),
            'noplaylist': True,
        }
    elif choice == '2': # Video-Only
        print("\nConfiguring for: Video-Only (No Audio)...")
        ydl_opts = {
            'format': 'bestvideo',
            'outtmpl': os.path.join(download_folder, '%(title)s (Video-Only).%(ext)s'),
            'noplaylist': True,
        }
    elif choice == '3': # Audio-Only
        print("\nConfiguring for: Audio-Only (MP3)...")
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(download_folder, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'noplaylist': True,
        }
    elif choice == '4': # Separate Files
        print("\nConfiguring for: Separate Video and Audio files...")
        download_separate_files(url, download_folder)
        return

    # --- Execute the download for choices 1, 2, 3 ---
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("\n✅ Download finished!")
        open_folder(download_folder) # <-- Open folder on success
    except Exception as e:
        print(f"\nAn error occurred: {e}")

def download_separate_files(url, download_folder):
    """Handles the special case of downloading two separate files."""
    # 1. Download Video-Only
    print("\n[1/2] Downloading video-only file...")
    video_opts = {
        'format': 'bestvideo',
        'outtmpl': os.path.join(download_folder, '%(title)s (Video).%(ext)s'),
        'noplaylist': True,
    }
    try:
        with yt_dlp.YoutubeDL(video_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        print(f"An error occurred during video download: {e}")
        return

    # 2. Download Audio-Only (MP3)
    print("\n[2/2] Downloading and converting audio to MP3...")
    audio_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(download_folder, '%(title)s (Audio).%(ext)s'),
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
        'noplaylist': True,
    }
    try:
        with yt_dlp.YoutubeDL(audio_opts) as ydl:
            ydl.download([url])
        print("\n✅ Download finished!")
        open_folder(download_folder) # <-- Open folder on success
    except Exception as e:
        print(f"An error occurred during audio download: {e}")

if __name__ == "__main__":
    video_url = input("Enter the YouTube video link: ")
    
    while True:
        print("\n" + "="*30)
        print("  What would you like to download?")
        print("="*30)
        print("  1. Complete Video (Video + Audio)")
        print("  2. Video-Only (No Audio)")
        print("  3. Audio-Only (MP3)")
        print("  4. Separate Video and Audio files")
        print("="*30)
        
        user_choice = input("Enter your choice (1-4): ")
        
        if user_choice in ['1', '2', '3', '4']:
            break
        else:
            print("\nInvalid choice. Please enter a number between 1 and 4.")
            
    download_media(video_url, user_choice)
    input("\nPress Enter to exit...")
