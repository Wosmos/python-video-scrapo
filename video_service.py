import re
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi
import yt_dlp


def extract_video_id(url: str) -> tuple:
    parsed = urlparse(url)
    
    if "youtube.com" in parsed.netloc or "youtu.be" in parsed.netloc:
        if "youtu.be" in parsed.netloc:
            video_id = parsed.path.strip("/")
        else:
            query_params = parse_qs(parsed.query)
            video_id = query_params.get("v", [None])[0]
        return "youtube", video_id
    
    if "tiktok.com" in parsed.netloc:
        match = re.search(r'/video/(\d+)', url)
        if match:
            return "tiktok", match.group(1)
    
    if "twitter.com" in parsed.netloc or "x.com" in parsed.netloc:
        match = re.search(r'/status/(\d+)', url)
        if match:
            return "twitter", match.group(1)
    
    if "instagram.com" in parsed.netloc:
        match = re.search(r'/(reel|p)/([^/]+)', url)
        if match:
            return "instagram", match.group(2)
    
    return None, None


def get_video_metadata(url: str) -> dict:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "skip_download": True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            duration_seconds = info.get("duration", 0) or 0
            if duration_seconds:
                hours, remainder = divmod(int(duration_seconds), 3600)
                minutes, seconds = divmod(remainder, 60)
                if hours:
                    duration = f"{hours}:{minutes:02d}:{seconds:02d}"
                else:
                    duration = f"{minutes}:{seconds:02d}"
            else:
                duration = "N/A"
            
            return {
                "title": info.get("title", "Unknown Title"),
                "description": info.get("description", ""),
                "thumbnail_url": info.get("thumbnail", ""),
                "duration": duration,
                "channel_name": info.get("uploader", info.get("channel", "Unknown")),
            }
    except Exception as e:
        return {"error": str(e)}


def get_youtube_transcript(video_id: str) -> str:
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        
        try:
            transcript = transcript_list.find_transcript(['en'])
        except:
            transcript = transcript_list.find_generated_transcript(['en'])
        
        transcript_data = transcript.fetch()
        
        full_transcript = " ".join([entry["text"] for entry in transcript_data])
        return full_transcript
    
    except Exception as e:
        return f"Transcript not available: {str(e)}"


def extract_video_info(url: str) -> dict:
    platform, video_id = extract_video_id(url)
    
    if not platform or not video_id:
        return {"error": "Unsupported URL or could not extract video ID"}
    
    metadata = get_video_metadata(url)
    
    if "error" in metadata:
        return metadata
    
    transcript = ""
    if platform == "youtube":
        transcript = get_youtube_transcript(video_id)
    
    return {
        "platform": platform,
        "video_id": video_id,
        "url": url,
        "title": metadata.get("title", ""),
        "description": metadata.get("description", ""),
        "thumbnail_url": metadata.get("thumbnail_url", ""),
        "duration": metadata.get("duration", ""),
        "channel_name": metadata.get("channel_name", ""),
        "transcript": transcript,
    }
