# Video Content Analyzer

## Overview
A Streamlit web application that analyzes videos from YouTube and other social media platforms. It extracts metadata and transcripts, generates AI-powered summaries, and provides an interactive chat interface for exploring video content.

## Architecture

### Files
- `app.py` - Main Streamlit application with UI components
- `database.py` - SQLAlchemy database configuration and session management
- `models.py` - Database models (Video, ChatSession, ChatMessage)
- `video_service.py` - Video metadata and transcript extraction using yt-dlp and youtube-transcript-api
- `ai_service.py` - AI integration for summaries and chat (DeepSeek/Qwen APIs)

### Database Schema
- **videos** - Stores video metadata, transcripts, summaries, and topics
- **chat_sessions** - Tracks chat sessions per video
- **chat_messages** - Individual chat messages with role and content

### Supported Platforms
- YouTube (full support with transcript extraction)
- TikTok, Twitter/X, Instagram (metadata only - no transcript)

## Configuration

### Required Environment Variables
- `DATABASE_URL` - PostgreSQL connection string (auto-configured by Replit)
- `DEEPSEEK_API_KEY` - DeepSeek API key for AI features (optional)
- `QWEN_API_KEY` - Qwen/DashScope API key for AI features (optional)

At least one AI API key is required for summaries and chat functionality.

## Running the App
```bash
streamlit run app.py --server.port 5000
```

## Features
- Video URL input with automatic platform detection
- Metadata extraction (title, description, thumbnail, duration, channel)
- YouTube transcript extraction
- AI-generated summaries and topic analysis
- Interactive chat about video content
- Database caching to avoid redundant API calls
- Custom blue/purple theme with clean UI

## Recent Changes
- December 16, 2025: Initial implementation with all core features
