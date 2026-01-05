import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
QWEN_API_KEY = os.environ.get("QWEN_API_KEY", "")

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"


def call_deepseek(messages: list, max_tokens: int = 2000) -> str:
    if not DEEPSEEK_API_KEY:
        return None
    
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception:
        return None


def call_qwen(messages: list, max_tokens: int = 2000) -> str:
    if not QWEN_API_KEY:
        return None
    
    headers = {
        "Authorization": f"Bearer {QWEN_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "qwen-turbo",
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(QWEN_API_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception:
        return None


def call_ai(messages: list, max_tokens: int = 2000) -> str:
    result = call_deepseek(messages, max_tokens)
    if result:
        return result
    
    result = call_qwen(messages, max_tokens)
    if result:
        return result
    
    return "AI service is not available. Please configure DEEPSEEK_API_KEY or QWEN_API_KEY."


def generate_summary(title: str, description: str, transcript: str) -> dict:
    content_for_analysis = f"""
Title: {title}

Description: {description[:1000] if description else 'No description available'}

Transcript (first 8000 chars): {transcript[:8000] if transcript else 'No transcript available'}
"""

    summary_prompt = f"""Analyze the following video content and provide:
1. A concise summary (2-3 paragraphs)
2. 5-7 main topics/themes discussed in the video

Format your response as JSON with the following structure:
{{
    "summary": "Your summary here...",
    "topics": ["Topic 1", "Topic 2", "Topic 3", ...]
}}

Video Content:
{content_for_analysis}
"""

    messages = [
        {"role": "system", "content": "You are an expert content analyst. Analyze video content and provide clear, informative summaries. Always respond with valid JSON."},
        {"role": "user", "content": summary_prompt}
    ]

    response = call_ai(messages, max_tokens=1500)
    
    try:
        clean_response = response.strip()
        if clean_response.startswith("```json"):
            clean_response = clean_response[7:]
        if clean_response.startswith("```"):
            clean_response = clean_response[3:]
        if clean_response.endswith("```"):
            clean_response = clean_response[:-3]
        
        result = json.loads(clean_response.strip())
        return result
    except json.JSONDecodeError:
        return {
            "summary": response,
            "topics": ["Content analysis", "Video summary"]
        }


def format_timestamp_for_youtube(seconds: float) -> str:
    hours, remainder = divmod(int(seconds), 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def find_timestamp_for_topic(topic: str, transcript_with_timestamps: list) -> dict:
    if not transcript_with_timestamps:
        return None
    
    topic_lower = topic.lower()
    topic_words = topic_lower.split()
    
    for entry in transcript_with_timestamps:
        text_lower = entry["text"].lower()
        if any(word in text_lower for word in topic_words if len(word) > 3):
            return {
                "timestamp": format_timestamp_for_youtube(entry["start"]),
                "seconds": entry["start"],
                "text": entry["text"]
            }
    return None


def chat_with_context(video_info: dict, chat_history: list, user_message: str, include_timestamps: bool = True) -> str:
    transcript_with_ts = video_info.get("transcript_with_timestamps", [])
    
    timestamp_context = ""
    if include_timestamps and transcript_with_ts:
        sample_timestamps = []
        step = max(1, len(transcript_with_ts) // 10)
        for i in range(0, min(len(transcript_with_ts), 10), 1):
            idx = i * step
            if idx < len(transcript_with_ts):
                entry = transcript_with_ts[idx]
                ts = format_timestamp_for_youtube(entry["start"])
                sample_timestamps.append(f"[{ts}] {entry['text'][:100]}")
        timestamp_context = "\n\nTimestamped excerpts:\n" + "\n".join(sample_timestamps[:10])
    
    context = f"""You are a helpful assistant discussing a video. Here's the video information:

Title: {video_info.get('title', 'Unknown')}
Channel: {video_info.get('channel_name', 'Unknown')}
Duration: {video_info.get('duration', 'Unknown')}
Platform: {video_info.get('platform', 'Unknown')}

Summary: {video_info.get('summary', 'No summary available')[:2000]}

Topics: {', '.join(video_info.get('topics', []))}

Transcript excerpt: {video_info.get('transcript', '')[:4000]}{timestamp_context}

Answer questions about this video content helpfully and accurately. When relevant, reference specific timestamps using the format [MM:SS] or [HH:MM:SS]. If the user asks about something not covered in the video, let them know."""

    messages = [{"role": "system", "content": context}]
    
    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    
    messages.append({"role": "user", "content": user_message})

    response = call_ai(messages, max_tokens=1000)
    return response
