import os
import requests
import json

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
    except Exception as e:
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
    except Exception as e:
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


def chat_with_context(video_info: dict, chat_history: list, user_message: str) -> str:
    context = f"""You are a helpful assistant discussing a video. Here's the video information:

Title: {video_info.get('title', 'Unknown')}
Channel: {video_info.get('channel_name', 'Unknown')}
Duration: {video_info.get('duration', 'Unknown')}

Summary: {video_info.get('summary', 'No summary available')[:2000]}

Topics: {', '.join(video_info.get('topics', []))}

Transcript excerpt: {video_info.get('transcript', '')[:4000]}

Answer questions about this video content helpfully and accurately. If the user asks about something not covered in the video, let them know."""

    messages = [{"role": "system", "content": context}]
    
    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    
    messages.append({"role": "user", "content": user_message})

    response = call_ai(messages, max_tokens=1000)
    return response
