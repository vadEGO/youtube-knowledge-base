"""Script to update metadata for existing videos in the knowledge base."""
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.youtube_handler import get_video_metadata
from utils.metadata_fetcher import fetch_metadata_enhanced


def update_metadata_file(metadata_file_path: str):
    """Update metadata file with fresh data from YouTube."""
    metadata_path = Path(metadata_file_path)
    
    if not metadata_path.exists():
        print(f"❌ Metadata file not found: {metadata_file_path}")
        return False
    
    # Load existing metadata
    with open(metadata_path, 'r', encoding='utf-8') as f:
        existing_metadata = json.load(f)
    
    video_id = existing_metadata.get("video_id")
    if not video_id:
        print(f"❌ No video_id found in metadata file")
        return False
    
    print(f"🔄 Fetching fresh metadata for video: {video_id}")
    
    # Fetch new metadata
    new_metadata = get_video_metadata(video_id)
    
    # Merge with existing metadata (preserve transcript data and saved_at)
    updated_metadata = {
        **existing_metadata,  # Keep existing fields
        **new_metadata,  # Update with new metadata
        # Preserve transcript-related fields
        "transcript_length": existing_metadata.get("transcript_length"),
        "transcript_segments": existing_metadata.get("transcript_segments"),
        "saved_at": existing_metadata.get("saved_at"),
    }
    
    # Convert datetime objects to strings
    if updated_metadata.get("published_at") and isinstance(updated_metadata["published_at"], datetime):
        updated_metadata["published_at"] = updated_metadata["published_at"].isoformat()
    
    # Save updated metadata
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(updated_metadata, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Metadata updated successfully!")
    print(f"\nUpdated fields:")
    for key, value in new_metadata.items():
        if key not in ["video_id", "video_url"] and value:
            print(f"  - {key}: {value}")
    
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/update_metadata.py <path_to_metadata.json>")
        print("\nExample:")
        print("  python3 scripts/update_metadata.py knowledge_base/unknown/2026-02-06/VXgrHPbQ9zA_metadata.json")
        sys.exit(1)
    
    metadata_file = sys.argv[1]
    update_metadata_file(metadata_file)
