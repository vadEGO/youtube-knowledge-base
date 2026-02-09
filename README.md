# YouTube Knowledge Base Bot

A Telegram bot that processes YouTube videos, extracts transcripts, and builds a searchable knowledge base for LLM applications.

## Features

- 🤖 Telegram bot interface for easy video submission
- 📝 Automatic transcript extraction using YouTube Transcript API
- 💾 Metadata storage (date/time, channel, video ID, title, description, etc.)
- 📁 Organized folder structure for knowledge base
- 🗄️ SQLite database for quick queries and metadata management
- 🤖 **LLM Integration** with multiple provider support (OpenRouter, Kimi, OpenAI, Anthropic)
- 📊 **AI-powered summarization** and topic extraction

## Phase 1 (Current)

- Telegram bot for submitting YouTube URLs
- Automatic transcript extraction and storage
- Metadata collection and storage
- Organized knowledge base folder structure
- **LLM provider selector** for AI features
- **Automatic summarization** (when LLM configured)

## Phase 2 (Planned)

- Visualization dashboard (mindmap view)
- Drill-down to specific comments/segments
- Time-based, speaker-based, and topic-based views
- Integration with Kalshi/Polymarket markets
- Vector search using LanceDB
- LLM-powered analysis and opportunity detection

## Prerequisites

- Docker and Docker Compose installed (optional)
- Telegram Bot Token (get one from [@BotFather](https://t.me/botfather))
- LLM API Key (optional, for summarization features)

## Setup

1. **Clone or navigate to the project directory**

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env` file** and add your Telegram bot token:
   ```
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   
   # Optional: Telegram channel for notifications
   TELEGRAM_CHANNEL_ID=@yourchannel
   ```
   
   **Setting up Telegram Channel (Optional):**
   - Create a Telegram channel
   - Add your bot as an administrator
   - For public channels: use `@channelname`
   - For private channels: use numeric ID (e.g., `-1001234567890`)
   - Test with: `python3 scripts/test_telegram_channel.py`

4. **Configure LLM Provider (Optional)**
   ```bash
   python3 scripts/configure_llm.py
   ```
   
   This will guide you through:
   - Selecting a provider (OpenRouter, Kimi, OpenAI, Anthropic)
   - Entering your API key
   - Choosing a model
   
   Or use command-line:
   ```bash
   # Test connection
   python3 scripts/configure_llm.py test
   
   # List providers
   python3 scripts/configure_llm.py list
   
   # Show current config
   python3 scripts/configure_llm.py show
   ```

5. **Build and start the Docker container**
   ```bash
   docker-compose up --build
   ```

6. **Start chatting with your bot on Telegram!**

## Usage

### Telegram Bot

1. Start a conversation with your bot on Telegram
2. Send a YouTube URL (e.g., `https://www.youtube.com/watch?v=VIDEO_ID`)
3. The bot will:
   - Extract the video ID
   - Fetch video metadata (title, channel, description, etc.)
   - Download the transcript
   - Generate AI summary (if LLM configured)
   - Save everything to the knowledge base
   - Store metadata in the database

### Testing Without Telegram

```bash
# Process a video
python3 test_youtube.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Update metadata for existing video
python3 scripts/update_metadata.py knowledge_base/Channel/Date/VIDEO_ID_metadata.json

# Reorganize files by channel
python3 scripts/reorganize_by_channel.py knowledge_base/Channel/Date/VIDEO_ID_metadata.json
```

## LLM Integration

The system supports multiple LLM providers:

### Supported Providers

1. **OpenRouter** - Access to 100+ models (GPT-4, Claude, Llama, etc.)
   - Get API key: https://openrouter.ai/
   - Popular models: `openai/gpt-4o`, `anthropic/claude-3.5-sonnet`

2. **Kimi (Moonshot AI)** - Long context models
   - Get API key: https://platform.moonshot.cn/
   - Models: `moonshot-v1-8k`, `moonshot-v1-32k`, `moonshot-v1-128k`

3. **OpenAI** - Direct OpenAI API
   - Get API key: https://platform.openai.com/
   - Models: `gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo`

4. **Anthropic** - Claude models
   - Get API key: https://console.anthropic.com/
   - Models: `claude-3-5-sonnet-20241022`, `claude-3-opus-20240229`

### Configuration

```python
from llm.selector import LLMSelector

# Interactive configuration
selector = LLMSelector()
selector.configure(interactive=True)

# Or programmatically
selector.configure(
    provider_name="openrouter",
    api_key="your-api-key",
    model="openai/gpt-4o-mini"
)

# Use the LLM
from llm.selector import get_llm
llm = get_llm()
if llm:
    response = llm.generate("Your prompt here")
```

## Knowledge Base Structure

The knowledge base is organized as follows:

```
knowledge_base/
├── {channel_name}/
│   ├── {YYYY-MM-DD}/
│   │   ├── {video_id}_transcript.txt
│   │   └── {video_id}_metadata.json
```

## Database Schema

The SQLite database stores:
- Video ID (unique)
- Video URL
- Channel name and ID
- Video title and description
- Duration, views, likes
- Published date
- Full transcript text
- Transcript JSON (with timestamps)
- Summary (if LLM configured)
- File paths
- Created/updated timestamps

## Commands

- `/start` - Start the bot
- `/help` - Show help message
- `/stats` - Show knowledge base statistics

## Development

### Running without Docker

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables (create `.env` file)

3. Configure LLM (optional):
   ```bash
   python3 scripts/configure_llm.py
   ```

4. Run the bot:
   ```bash
   python bot.py
   ```

### Project Structure

```
.
├── bot.py                 # Main bot application
├── docker-compose.yml     # Docker Compose configuration
├── Dockerfile             # Docker image definition
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── config/
│   ├── config.py         # Configuration settings
│   └── llm_config.json   # LLM provider config (auto-generated)
├── database/
│   └── models.py         # Database models
├── llm/
│   ├── providers.py      # LLM provider implementations
│   └── selector.py       # Provider selector and config
├── utils/
│   ├── youtube_handler.py # YouTube API utilities
│   ├── metadata_fetcher.py # Enhanced metadata fetching
│   └── summarizer.py     # LLM-powered summarization
├── scripts/
│   ├── configure_llm.py   # LLM configuration script
│   ├── update_metadata.py # Update video metadata
│   └── reorganize_by_channel.py # Reorganize files
├── data/                 # Database files (created automatically)
└── knowledge_base/       # Transcript files (created automatically)
```

## Notes

- The bot requires videos to have captions/transcripts enabled
- Transcripts are saved in both database and file system
- The system automatically handles different YouTube URL formats
- Channel names are sanitized for folder names
- LLM features require API key configuration
- LLM config is stored in `config/llm_config.json` (gitignored for security)

## Future Enhancements

- LLM-powered summarization (✅ implemented)
- Topic extraction and tagging
- Speaker identification
- Sentiment analysis
- Vector embeddings for semantic search
- Integration with prediction markets
- Web dashboard for visualization

## License

MIT License
