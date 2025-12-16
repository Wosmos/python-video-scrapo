# Video Content Analyzer

## Overview
A Streamlit web application that analyzes videos from YouTube and other social media platforms. It extracts metadata and transcripts, generates AI-powered summaries, and provides an interactive chat interface for exploring video content.

## Architecture

### Files
- `app.py` - Main Streamlit application with UI components, tabs, sidebar
- `database.py` - SQLAlchemy database configuration and session management
- `models.py` - Database models (User, Video, ChatSession, ChatMessage)
- `video_service.py` - Video metadata and transcript extraction using yt-dlp and youtube-transcript-api
- `ai_service.py` - AI integration for summaries and chat (DeepSeek/Qwen APIs) with timestamp support
- `export_service.py` - Markdown export functionality for summaries and chat transcripts

### Database Schema
- **users** - User accounts for multi-user support
- **videos** - Stores video metadata, transcripts, summaries, topics, and timestamp data
- **chat_sessions** - Tracks chat sessions per video
- **chat_messages** - Individual chat messages with role and content

### Supported Platforms
- YouTube (full support with transcript extraction and timestamps)
- TikTok (metadata only - no transcript)
- Twitter/X (metadata only - no transcript)
- Instagram (metadata only - no transcript)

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

### Core Features
- Video URL input with automatic platform detection
- Metadata extraction (title, description, thumbnail, duration, channel)
- YouTube transcript extraction with timestamps
- AI-generated summaries and topic analysis
- Interactive chat about video content with timestamp references
- Database caching to avoid redundant API calls

### Advanced Features
- Video history sidebar with search and filtering by platform
- Batch video processing (up to 10 videos at once)
- Export to Markdown (summary only, chat only, or full export)
- Timestamp-aware AI responses
- User model for future multi-user support

### UI/UX
- Two-column layout with video info sidebar and chat interface
- Custom blue/purple theme with clean design
- Platform-specific color badges
- Loading indicators and status feedback
- Tabbed interface for single/batch processing

## Recent Changes
- December 16, 2025: Added batch video processing, export functionality, video history with search/filter, timestamp support in transcripts and AI responses, enhanced platform support
- December 16, 2025: Initial implementation with core features
