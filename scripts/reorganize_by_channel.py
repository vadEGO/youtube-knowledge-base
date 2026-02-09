"""Script to reorganize knowledge base files by channel name after metadata update."""
import json
import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))


def reorganize_video(video_id: str, old_metadata_path: Path):
    """Reorganize a video's files based on updated channel name."""
    # Load metadata
    with open(old_metadata_path, 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    
    channel_name = metadata.get("channel_name")
    if not channel_name or channel_name == "unknown":
        print(f"⚠️  Skipping {video_id}: no valid channel name")
        return False
    
    # Sanitize channel name
    import re
    safe_channel_name = re.sub(r'[^\w\s-]', '', channel_name).strip()
    safe_channel_name = re.sub(r'[-\s]+', '-', safe_channel_name)
    
    # Get date from metadata or use folder date
    date_str = old_metadata_path.parent.name
    
    # New paths
    kb_root = old_metadata_path.parent.parent.parent
    new_channel_folder = kb_root / safe_channel_name
    new_date_folder = new_channel_folder / date_str
    
    # Old paths
    old_date_folder = old_metadata_path.parent
    
    # If already in correct location, skip
    if old_date_folder == new_date_folder:
        print(f"✅ {video_id} already in correct location")
        return True
    
    # Create new directory structure
    new_date_folder.mkdir(parents=True, exist_ok=True)
    
    # Move files
    transcript_file = old_date_folder / f"{video_id}_transcript.txt"
    metadata_file = old_date_folder / f"{video_id}_metadata.json"
    
    if transcript_file.exists():
        shutil.move(str(transcript_file), str(new_date_folder / transcript_file.name))
        print(f"  Moved transcript: {transcript_file.name}")
    
    if metadata_file.exists():
        shutil.move(str(metadata_file), str(new_date_folder / metadata_file.name))
        print(f"  Moved metadata: {metadata_file.name}")
    
    # Remove old date folder if empty
    try:
        if old_date_folder.exists() and not any(old_date_folder.iterdir()):
            old_date_folder.rmdir()
            print(f"  Removed empty folder: {old_date_folder}")
    except:
        pass
    
    # Remove old channel folder if empty
    try:
        old_channel_folder = old_date_folder.parent
        if old_channel_folder.exists() and old_channel_folder.name != safe_channel_name:
            if not any(old_channel_folder.iterdir()):
                old_channel_folder.rmdir()
                print(f"  Removed empty channel folder: {old_channel_folder}")
    except:
        pass
    
    print(f"✅ Reorganized {video_id} → {safe_channel_name}/{date_str}/")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/reorganize_by_channel.py <path_to_metadata.json>")
        sys.exit(1)
    
    metadata_path = Path(sys.argv[1])
    video_id = metadata_path.stem.replace("_metadata", "")
    reorganize_video(video_id, metadata_path)
