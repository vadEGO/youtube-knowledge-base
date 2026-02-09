"""Test script to process YouTube videos without Telegram bot."""
import sys
from database.models import init_db, SessionLocal, VideoTranscript
from utils.youtube_handler import (
    extract_video_id,
    get_video_metadata,
    get_transcript,
    save_transcript_to_file
)
from config.config import settings


def process_youtube_video(url: str):
    """Process a YouTube video URL and add it to the knowledge base."""
    print(f"\n{'='*60}")
    print(f"Processing YouTube URL: {url}")
    print(f"{'='*60}\n")
    
    try:
        # Extract video ID
        print("1. Extracting video ID...")
        video_id = extract_video_id(url)
        if not video_id:
            print("❌ Error: Invalid YouTube URL")
            return False
        print(f"   ✅ Video ID: {video_id}")
        
        # Check if video already exists
        db = SessionLocal()
        existing = db.query(VideoTranscript).filter_by(video_id=video_id).first()
        if existing:
            print(f"\n⚠️  Video already in knowledge base!")
            print(f"   Title: {existing.video_title or 'N/A'}")
            print(f"   Channel: {existing.channel_name or 'N/A'}")
            print(f"   Added: {existing.created_at.strftime('%Y-%m-%d %H:%M')}")
            db.close()
            return True
        
        # Fetch metadata
        print("\n2. Fetching video metadata...")
        metadata = get_video_metadata(video_id)
        print(f"   ✅ Title: {metadata.get('video_title', 'N/A')}")
        print(f"   ✅ Channel: {metadata.get('channel_name', 'N/A')}")
        duration = metadata.get('duration_seconds') or 0
        print(f"   ✅ Duration: {duration // 60} minutes")
        views = metadata.get('view_count') or 0
        print(f"   ✅ Views: {views:,}")
        
        # Fetch transcript
        print("\n3. Fetching transcript...")
        transcript_data = get_transcript(video_id)
        transcript_length = len(transcript_data["text"])
        print(f"   ✅ Transcript length: {transcript_length:,} characters")
        print(f"   ✅ Transcript segments: {len(transcript_data.get('transcript', []))}")
        
        # Show preview of transcript
        preview = transcript_data["text"][:200] + "..." if transcript_length > 200 else transcript_data["text"]
        print(f"\n   Preview: {preview}")
        
        # Save to file system
        print("\n4. Saving to knowledge base...")
        file_path = save_transcript_to_file(
            video_id,
            metadata.get("channel_name", "unknown"),
            transcript_data,
            metadata
        )
        print(f"   ✅ Saved to: {file_path}")
        
        # Save to database
        print("\n5. Saving to database...")
        video_record = VideoTranscript(
            video_id=video_id,
            video_url=metadata.get("video_url", url),
            channel_name=metadata.get("channel_name"),
            channel_id=metadata.get("channel_id"),
            video_title=metadata.get("video_title"),
            video_description=metadata.get("video_description"),
            duration_seconds=metadata.get("duration_seconds"),
            view_count=metadata.get("view_count"),
            like_count=metadata.get("like_count"),
            published_at=metadata.get("published_at"),
            transcript_text=transcript_data["text"],
            transcript_json=transcript_data.get("json"),
            file_path=file_path
        )
        
        db.add(video_record)
        db.commit()
        db.close()
        
        print("\n✅ Success! Video added to knowledge base.")
        print(f"\n{'='*60}")
        print("Summary:")
        print(f"{'='*60}")
        print(f"Video ID: {video_id}")
        print(f"Title: {metadata.get('video_title', 'N/A')}")
        print(f"Channel: {metadata.get('channel_name', 'N/A')}")
        print(f"Published: {metadata.get('published_at', 'N/A')}")
        duration = metadata.get('duration_seconds') or 0
        print(f"Duration: {duration // 60} minutes")
        print(f"Transcript: {transcript_length:,} characters")
        print(f"File: {file_path}")
        print(f"{'='*60}\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error processing video: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_stats():
    """Show knowledge base statistics."""
    db = SessionLocal()
    try:
        total_videos = db.query(VideoTranscript).count()
        channels = db.query(VideoTranscript.channel_name).distinct().count()
        
        print(f"\n{'='*60}")
        print("Knowledge Base Statistics")
        print(f"{'='*60}")
        print(f"Total Videos: {total_videos}")
        print(f"Unique Channels: {channels}")
        
        if total_videos > 0:
            print(f"\nRecent Videos:")
            recent = db.query(VideoTranscript).order_by(VideoTranscript.created_at.desc()).limit(5).all()
            for video in recent:
                print(f"  - {video.video_title or video.video_id} ({video.channel_name or 'Unknown'})")
        print(f"{'='*60}\n")
    finally:
        db.close()


def main():
    """Main function."""
    # Initialize database
    print("Initializing database...")
    init_db()
    print("✅ Database ready\n")
    
    # Check command line arguments
    if len(sys.argv) > 1:
        url = sys.argv[1]
        process_youtube_video(url)
    else:
        # Interactive mode
        print("YouTube Knowledge Base - Test Script")
        print("=" * 60)
        print("\nOptions:")
        print("1. Process a YouTube URL")
        print("2. Show statistics")
        print("3. Exit")
        
        while True:
            choice = input("\nEnter choice (1-3): ").strip()
            
            if choice == "1":
                url = input("\nEnter YouTube URL: ").strip()
                if url:
                    process_youtube_video(url)
                else:
                    print("❌ Please enter a valid URL")
            
            elif choice == "2":
                show_stats()
            
            elif choice == "3":
                print("\nGoodbye!")
                break
            
            else:
                print("❌ Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
