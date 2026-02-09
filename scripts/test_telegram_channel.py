"""Test script for Telegram channel integration."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.telegram_channel import TelegramChannel
from config.config import settings


async def test_channel():
    """Test Telegram channel connection."""
    print("🧪 Testing Telegram Channel Integration\n")
    
    if not settings.telegram_bot_token:
        print("❌ TELEGRAM_BOT_TOKEN not set in .env file")
        return
    
    if not settings.telegram_channel_id:
        print("❌ TELEGRAM_CHANNEL_ID not set in .env file")
        print("\nTo set it up:")
        print("1. Create a Telegram channel")
        print("2. Add your bot as an administrator")
        print("3. Get the channel ID:")
        print("   - For public channels: use @channelname")
        print("   - For private channels: use the numeric ID (e.g., -1001234567890)")
        print("4. Add to .env: TELEGRAM_CHANNEL_ID=@yourchannel or TELEGRAM_CHANNEL_ID=-1001234567890")
        return
    
    print(f"Bot Token: {settings.telegram_bot_token[:10]}...")
    print(f"Channel ID: {settings.telegram_channel_id}\n")
    
    channel = TelegramChannel()
    
    # Test connection
    print("Testing connection...")
    success = await channel.test_connection()
    
    if success:
        print("✅ Successfully posted test message to channel!")
        
        # Test video notification
        print("\nTesting video notification format...")
        test_video = {
            "video_title": "Test Video Title",
            "channel_name": "Test Channel",
            "video_url": "https://www.youtube.com/watch?v=test123",
            "duration_seconds": 600,
            "transcript_length": 5000,
            "summary": "This is a test summary of the video content."
        }
        
        await channel.post_video_added(test_video)
        print("✅ Test video notification posted!")
    else:
        print("❌ Failed to post to channel")
        print("\nCommon issues:")
        print("- Bot is not an administrator of the channel")
        print("- Channel ID is incorrect")
        print("- Bot token is invalid")


if __name__ == "__main__":
    asyncio.run(test_channel())
