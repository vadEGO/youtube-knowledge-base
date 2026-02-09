"""Telegram channel integration for posting notifications."""
import logging
from typing import Optional
from telegram import Bot
from config.config import settings

logger = logging.getLogger(__name__)


class TelegramChannel:
    """Handler for posting to Telegram channels."""
    
    def __init__(self, bot_token: Optional[str] = None, channel_id: Optional[str] = None):
        self.bot_token = bot_token or settings.telegram_bot_token
        self.channel_id = channel_id or settings.telegram_channel_id
        self.bot = None
        
        if self.bot_token:
            self.bot = Bot(token=self.bot_token)
    
    async def post_video_added(self, video_data: dict) -> bool:
        """
        Post a notification when a video is added to the knowledge base.
        
        Args:
            video_data: Dictionary with video information (title, channel, url, etc.)
        
        Returns:
            True if posted successfully, False otherwise
        """
        if not self.bot or not self.channel_id:
            logger.debug("Telegram channel not configured - skipping notification")
            return False
        
        try:
            # Format the message
            message = self._format_video_message(video_data)
            
            # Post to channel
            await self.bot.send_message(
                chat_id=self.channel_id,
                text=message,
                parse_mode='HTML',
                disable_web_page_preview=False
            )
            
            logger.info(f"Posted video notification to channel: {self.channel_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error posting to Telegram channel: {e}")
            return False
    
    def _format_video_message(self, video_data: dict) -> str:
        """Format video data into a Telegram message."""
        title = video_data.get('video_title', 'Unknown Video')
        channel = video_data.get('channel_name', 'Unknown Channel')
        url = video_data.get('video_url', '')
        duration = video_data.get('duration_seconds', 0)
        transcript_length = video_data.get('transcript_length', 0)
        summary = video_data.get('summary')
        
        # Format duration
        if duration:
            minutes = duration // 60
            seconds = duration % 60
            duration_str = f"{minutes}:{seconds:02d}" if seconds else f"{minutes} min"
        else:
            duration_str = "N/A"
        
        # Build message
        message_parts = [
            "🎥 <b>New Video Added to Knowledge Base</b>\n",
            f"📹 <b>{title}</b>",
            f"👤 Channel: {channel}",
            f"⏱️ Duration: {duration_str}",
            f"📝 Transcript: {transcript_length:,} characters",
        ]
        
        if summary:
            # Truncate summary if too long
            summary_text = summary[:500] + "..." if len(summary) > 500 else summary
            message_parts.append(f"\n📊 <b>Summary:</b>\n{summary_text}")
        
        if url:
            message_parts.append(f"\n🔗 {url}")
        
        return "\n".join(message_parts)
    
    async def post_summary(self, summary_text: str, video_title: Optional[str] = None) -> bool:
        """
        Post a summary to the channel.
        
        Args:
            summary_text: The summary text to post
            video_title: Optional video title for context
        
        Returns:
            True if posted successfully, False otherwise
        """
        if not self.bot or not self.channel_id:
            return False
        
        try:
            message = f"📊 <b>Summary</b>"
            if video_title:
                message += f": {video_title}"
            message += f"\n\n{summary_text}"
            
            await self.bot.send_message(
                chat_id=self.channel_id,
                text=message,
                parse_mode='HTML'
            )
            
            return True
        except Exception as e:
            logger.error(f"Error posting summary to channel: {e}")
            return False
    
    async def test_connection(self) -> bool:
        """Test if the bot can post to the channel."""
        if not self.bot or not self.channel_id:
            return False
        
        try:
            await self.bot.send_message(
                chat_id=self.channel_id,
                text="✅ Telegram channel integration is working!"
            )
            return True
        except Exception as e:
            logger.error(f"Channel test failed: {e}")
            return False


def get_channel() -> Optional[TelegramChannel]:
    """Get a TelegramChannel instance if configured."""
    if settings.telegram_bot_token and settings.telegram_channel_id:
        return TelegramChannel()
    return None
