"""Telegram bot for YouTube Knowledge Base."""
import logging
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from database.models import init_db, SessionLocal, VideoTranscript
from utils.youtube_handler import (
    extract_video_id,
    get_video_metadata,
    get_transcript,
    save_transcript_to_file
)
from utils.telegram_channel import TelegramChannel
from utils.summarizer import summarize_transcript
from config.config import settings
from datetime import datetime

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    welcome_message = """
🎥 Welcome to YouTube Knowledge Base Bot!

Send me a YouTube URL and I'll:
1. Extract the video transcript
2. Save it with metadata (date, channel, video ID, etc.)
3. Store it in the knowledge base

Just paste a YouTube URL to get started!
    """
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    help_text = """
📚 Available Commands:

/start - Start the bot
/help - Show this help message
/stats - Show knowledge base statistics

To add a video to the knowledge base, just send me a YouTube URL!
    """
    await update.message.reply_text(help_text)


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command - show knowledge base statistics."""
    db = SessionLocal()
    try:
        total_videos = db.query(VideoTranscript).count()
        channels = db.query(VideoTranscript.channel_name).distinct().count()
        
        stats_message = f"""
📊 Knowledge Base Statistics:

Total Videos: {total_videos}
Unique Channels: {channels}
        """
        await update.message.reply_text(stats_message)
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        await update.message.reply_text("Error retrieving statistics.")
    finally:
        db.close()


async def handle_youtube_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle YouTube URL messages."""
    message = update.message
    url = message.text.strip()
    
    # Send processing message
    processing_msg = await message.reply_text("🔄 Processing video... Please wait.")
    
    try:
        # Extract video ID
        video_id = extract_video_id(url)
        if not video_id:
            await processing_msg.edit_text("❌ Invalid YouTube URL. Please send a valid YouTube link.")
            return
        
        # Check if video already exists
        db = SessionLocal()
        existing = db.query(VideoTranscript).filter_by(video_id=video_id).first()
        if existing:
            await processing_msg.edit_text(
                f"✅ Video already in knowledge base!\n"
                f"Title: {existing.video_title or 'N/A'}\n"
                f"Channel: {existing.channel_name or 'N/A'}\n"
                f"Added: {existing.created_at.strftime('%Y-%m-%d %H:%M')}"
            )
            db.close()
            return
        
        # Fetch metadata
        await processing_msg.edit_text("📥 Fetching video metadata...")
        metadata = get_video_metadata(video_id)
        
        # Fetch transcript
        await processing_msg.edit_text("📝 Fetching transcript...")
        transcript_data = get_transcript(video_id)
        
        # Save to file system
        await processing_msg.edit_text("💾 Saving to knowledge base...")
        file_path = save_transcript_to_file(
            video_id,
            metadata.get("channel_name", "unknown"),
            transcript_data,
            metadata
        )
        
        # Save to database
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
        
        # Generate summary if LLM is configured
        summary = None
        try:
            summary = summarize_transcript(
                transcript_data["text"],
                metadata.get("video_title"),
                metadata.get("channel_name")
            )
            if summary:
                video_record.summary = summary
                db.commit()
        except Exception as e:
            logger.warning(f"Could not generate summary: {e}")
        
        db.close()
        
        # Post to Telegram channel if configured
        channel = TelegramChannel()
        if channel:
            video_data = {
                **metadata,
                "transcript_length": len(transcript_data["text"]),
                "summary": summary
            }
            try:
                await channel.post_video_added(video_data)
            except Exception as e:
                logger.warning(f"Could not post to channel: {e}")
        
        # Success message
        success_message = f"""
✅ Video added to knowledge base!

📹 Title: {metadata.get('video_title', 'N/A')}
👤 Channel: {metadata.get('channel_name', 'N/A')}
📅 Published: {metadata.get('published_at', 'N/A')}
⏱️ Duration: {metadata.get('duration_seconds', 0) // 60} min
📝 Transcript length: {len(transcript_data['text'])} characters
💾 Saved to: {file_path}
        """
        if summary:
            summary_preview = summary[:200] + "..." if len(summary) > 200 else summary
            success_message += f"\n\n📊 Summary:\n{summary_preview}"
        
        await processing_msg.edit_text(success_message)
        
    except Exception as e:
        logger.error(f"Error processing video: {e}", exc_info=True)
        error_message = f"❌ Error processing video: {str(e)}\n\nPlease make sure:\n- The video has captions/transcripts enabled\n- The URL is valid"
        await processing_msg.edit_text(error_message)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages - check if it's a YouTube URL."""
    text = update.message.text.strip()
    
    # Check if message contains YouTube URL
    if 'youtube.com' in text or 'youtu.be' in text:
        await handle_youtube_url(update, context)
    else:
        await update.message.reply_text(
            "Please send me a YouTube URL to add to the knowledge base.\n"
            "Use /help for more information."
        )


def main():
    """Start the bot."""
    # Check for bot token
    if not settings.telegram_bot_token:
        logger.error("TELEGRAM_BOT_TOKEN is required. Please set it in your .env file.")
        return
    
    # Initialize database
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized.")
    
    # Create application
    application = Application.builder().token(settings.telegram_bot_token).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Start bot
    logger.info("Starting bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
