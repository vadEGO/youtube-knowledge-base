"""Enhanced metadata fetcher for YouTube videos using multiple methods."""
import re
import json
import requests
from datetime import datetime
from typing import Dict, Optional
from urllib.parse import urlparse, parse_qs


def fetch_metadata_via_oembed(video_id: str) -> Optional[Dict]:
    """Fetch metadata using YouTube oEmbed API."""
    try:
        url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                "video_title": data.get("title"),
                "channel_name": data.get("author_name"),
                "channel_url": data.get("author_url"),
            }
    except Exception as e:
        print(f"oEmbed fetch failed: {e}")
    return None


def fetch_metadata_via_scraping(video_id: str) -> Optional[Dict]:
    """Fetch metadata by scraping YouTube page."""
    try:
        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            html = response.text
            
            # Extract title from meta tag
            title_match = re.search(r'<meta property="og:title" content="([^"]+)"', html)
            title = title_match.group(1) if title_match else None
            
            # Extract channel name
            channel_match = re.search(r'<link itemprop="name" content="([^"]+)"', html)
            channel_name = channel_match.group(1) if channel_match else None
            
            # Extract channel ID
            channel_id_match = re.search(r'"channelId":"([^"]+)"', html)
            channel_id = channel_id_match.group(1) if channel_id_match else None
            
            # Extract description
            desc_match = re.search(r'<meta name="description" content="([^"]+)"', html)
            description = desc_match.group(1) if desc_match else None
            
            # Try to extract from JSON-LD structured data
            json_ld_match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
            if json_ld_match:
                try:
                    json_data = json.loads(json_ld_match.group(1))
                    if isinstance(json_data, dict):
                        if not title and json_data.get("name"):
                            title = json_data.get("name")
                        if not description and json_data.get("description"):
                            description = json_data.get("description")
                        if json_data.get("author"):
                            author_data = json_data.get("author", {})
                            if isinstance(author_data, dict):
                                if not channel_name and author_data.get("name"):
                                    channel_name = author_data.get("name")
                        if json_data.get("uploadDate"):
                            try:
                                published_at = datetime.fromisoformat(json_data["uploadDate"].replace("Z", "+00:00"))
                            except:
                                published_at = None
                        else:
                            published_at = None
                        
                        # Try to get duration
                        duration_str = json_data.get("duration")
                        duration_seconds = None
                        if duration_str:
                            # Parse ISO 8601 duration (PT15M33S format)
                            duration_match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
                            if duration_match:
                                hours = int(duration_match.group(1) or 0)
                                minutes = int(duration_match.group(2) or 0)
                                seconds = int(duration_match.group(3) or 0)
                                duration_seconds = hours * 3600 + minutes * 60 + seconds
                        
                        return {
                            "video_title": title,
                            "video_description": description,
                            "channel_name": channel_name,
                            "channel_id": channel_id,
                            "duration_seconds": duration_seconds,
                            "published_at": published_at,
                        }
                except json.JSONDecodeError:
                    pass
            
            # Fallback: return what we found
            if title or channel_name or description:
                return {
                    "video_title": title,
                    "video_description": description,
                    "channel_name": channel_name,
                    "channel_id": channel_id,
                }
    except Exception as e:
        print(f"Scraping fetch failed: {e}")
    return None


def fetch_metadata_enhanced(video_id: str) -> Dict:
    """Fetch video metadata using multiple methods as fallback."""
    result = {
        "video_id": video_id,
        "video_url": f"https://www.youtube.com/watch?v={video_id}",
    }
    
    # Try oEmbed first (simplest, most reliable)
    oembed_data = fetch_metadata_via_oembed(video_id)
    if oembed_data:
        result.update(oembed_data)
    
    # Try scraping if we're missing data
    if not result.get("video_title") or not result.get("channel_name"):
        scraping_data = fetch_metadata_via_scraping(video_id)
        if scraping_data:
            # Merge, preferring scraping data for missing fields
            for key, value in scraping_data.items():
                if value and not result.get(key):
                    result[key] = value
    
    return result
