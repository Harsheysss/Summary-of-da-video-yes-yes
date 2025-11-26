import yt_dlp
import browser_cookie3

# Try to load cookies
cookie_jar = None
try:
    print("Loading Chrome cookies...")
    cookie_jar = browser_cookie3.chrome(domain_name='.youtube.com')
    print("✓ Successfully loaded cookies from Chrome")
except Exception as e:
    print(f"✗ Could not load browser cookies: {e}")
    print("Attempting download without authentication...")

# Download options
ydl_opts = {
    'format': 'bestaudio/best',
    'outtmpl': 'test_download',
    'quiet': False,
}

if cookie_jar is None:
    # Add fallback options
    ydl_opts['nocheckcertificate'] = True
    ydl_opts['user_agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    ydl_opts['extractor_args'] = {
        'youtube': {
            'player_client': ['ios', 'web'],
            'player_skip': ['configs'],
        }
    }

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        if cookie_jar:
            ydl.cookiejar = cookie_jar
        print("\nAttempting to download...")
        info = ydl.extract_info("https://www.youtube.com/watch?v=Hjq_h6JfDWI", download=False)
        print(f"\n✓ SUCCESS! Video: {info.get('title', 'unknown')}")
        print(f"Duration: {info.get('duration', 0)} seconds")
except Exception as e:
    print(f"\n✗ FAILED: {e}")
