"""Utilities for handling YouTube video transcription and metadata extraction."""
import re
import json
from datetime import datetime
from typing import Dict, Optional, List
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from pytube import YouTube
from pathlib import Path
from config.config import settings
from utils.metadata_fetcher import fetch_metadata_enhanced


def extract_video_id(url: str) -> Optional[str]:
    """Extract YouTube video ID from various URL formats."""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_video_metadata(video_id: str) -> Dict:
    """Fetch video metadata using multiple methods (enhanced fetcher + pytube fallback)."""
    # First try enhanced fetcher (oEmbed + scraping)
    result = fetch_metadata_enhanced(video_id)
    
    # Try pytube as additional fallback for missing fields
    try:
        import ssl
        import certifi
        
        url = f"https://www.youtube.com/watch?v={video_id}"
        yt = YouTube(url)
        
        # Fill in missing fields from pytube
        if not result.get("video_title"):
            try:
                result["video_title"] = yt.title
            except:
                pass
                
        if not result.get("video_description"):
            try:
                result["video_description"] = yt.description
            except:
                pass
                
        if not result.get("channel_name"):
            try:
                result["channel_name"] = yt.author
            except:
                pass
                
        if not result.get("channel_id"):
            try:
                result["channel_id"] = yt.channel_id
            except:
                pass
                
        if not result.get("duration_seconds"):
            try:
                result["duration_seconds"] = yt.length
            except:
                pass
                
        if not result.get("view_count"):
            try:
                result["view_count"] = yt.views
            except:
                pass
                
        if not result.get("published_at"):
            try:
                result["published_at"] = yt.publish_date
            except:
                pass
    except Exception as e:
        # pytube failed, but we already have data from enhanced fetcher
        pass
    
    return result


def get_transcript(video_id: str, languages: List[str] = ['en']) -> Dict:
    """
    Fetch transcript for a YouTube video.
    
    Args:
        video_id: YouTube video ID
        languages: List of language codes to try (default: ['en'])
    
    Returns:
        Dict with 'transcript' (list of dicts) and 'text' (concatenated string)
    """
    transcript_data = None
    transcript_text = ""
    
    try:
        # Create API instance
        ytt_api = YouTubeTranscriptApi()
        
        # Try to fetch transcript with preferred languages
        try:
            fetched_transcript = ytt_api.fetch(video_id, languages=languages)
            # Convert to raw data (list of dicts)
            transcript_data = fetched_transcript.to_raw_data()
        except:
            # If preferred languages didn't work, try to get any available transcript
            try:
                # Try English as fallback
                fetched_transcript = ytt_api.fetch(video_id, languages=['en'])
                transcript_data = fetched_transcript.to_raw_data()
            except:
                # Try to get any available language
                try:
                    fetched_transcript = ytt_api.fetch(video_id)
                    transcript_data = fetched_transcript.to_raw_data()
                except Exception as e:
                    raise Exception(f"Could not fetch transcript: {str(e)}")
        
        # Convert to text
        if transcript_data:
            transcript_text = " ".join([item['text'] for item in transcript_data])
        else:
            raise Exception("No transcript data retrieved")
            
    except TranscriptsDisabled:
        raise Exception(f"Transcripts are disabled for video {video_id}")
    except NoTranscriptFound:
        raise Exception(f"No transcript found for video {video_id}")
    except Exception as e:
        raise Exception(f"Error fetching transcript: {str(e)}")
    
    return {
        "transcript": transcript_data,
        "text": transcript_text,
        "json": json.dumps(transcript_data) if transcript_data else None
    }


def save_transcript_to_file(video_id: str, channel_name: str, transcript_data: Dict, metadata: Dict) -> str:
    """
    Save transcript to knowledge base folder structure.
    
    Folder structure:
    knowledge_base/
    ├── {channel_name}/
    │   ├── {YYYY-MM-DD}/
    │   │   ├── {video_id}_transcript.txt
    │   │   └── {video_id}_metadata.json
    
    Returns:
        Path to the saved transcript file
    """
    kb_root = Path(settings.knowledge_base_root)
    
    # Sanitize channel name for folder name
    safe_channel_name = re.sub(r'[^\w\s-]', '', channel_name or "unknown").strip()
    safe_channel_name = re.sub(r'[-\s]+', '-', safe_channel_name)
    
    # Get date from metadata or use current date
    if metadata.get("published_at"):
        date_str = metadata["published_at"].strftime("%Y-%m-%d")
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Create folder structure
    channel_folder = kb_root / safe_channel_name
    date_folder = channel_folder / date_str
    date_folder.mkdir(parents=True, exist_ok=True)
    
    # Save transcript text
    transcript_file = date_folder / f"{video_id}_transcript.txt"
    with open(transcript_file, 'w', encoding='utf-8') as f:
        f.write(transcript_data["text"])
    
    # Save metadata JSON
    metadata_file = date_folder / f"{video_id}_metadata.json"
    metadata_to_save = {
        **metadata,
        "transcript_length": len(transcript_data["text"]),
        "transcript_segments": len(transcript_data.get("transcript", [])),
        "saved_at": datetime.now().isoformat(),
    }
    # Convert datetime objects to strings for JSON serialization
    if metadata_to_save.get("published_at"):
        metadata_to_save["published_at"] = metadata_to_save["published_at"].isoformat()
    
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata_to_save, f, indent=2, ensure_ascii=False)
    
    return str(transcript_file)
