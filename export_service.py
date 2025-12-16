from datetime import datetime


def export_to_markdown(video_info: dict, chat_messages: list = None) -> str:
    md_lines = []
    
    md_lines.append(f"# {video_info.get('title', 'Video Analysis')}")
    md_lines.append("")
    md_lines.append(f"**Platform:** {video_info.get('platform', 'Unknown').title()}")
    md_lines.append(f"**Channel:** {video_info.get('channel_name', 'Unknown')}")
    md_lines.append(f"**Duration:** {video_info.get('duration', 'N/A')}")
    md_lines.append(f"**URL:** {video_info.get('url', '')}")
    md_lines.append(f"**Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    md_lines.append("")
    
    md_lines.append("---")
    md_lines.append("")
    
    topics = video_info.get("topics", [])
    if topics:
        md_lines.append("## Topics")
        md_lines.append("")
        for topic in topics:
            md_lines.append(f"- {topic}")
        md_lines.append("")
    
    md_lines.append("## Summary")
    md_lines.append("")
    md_lines.append(video_info.get("summary", "No summary available"))
    md_lines.append("")
    
    transcript = video_info.get("transcript", "")
    if transcript and not transcript.startswith("Transcript not available"):
        md_lines.append("## Transcript")
        md_lines.append("")
        md_lines.append(transcript)
        md_lines.append("")
    
    if chat_messages:
        md_lines.append("---")
        md_lines.append("")
        md_lines.append("## Chat History")
        md_lines.append("")
        for msg in chat_messages:
            role = "**You:**" if msg["role"] == "user" else "**AI:**"
            md_lines.append(f"{role} {msg['content']}")
            md_lines.append("")
    
    return "\n".join(md_lines)


def export_summary_only(video_info: dict) -> str:
    md_lines = []
    
    md_lines.append(f"# {video_info.get('title', 'Video Summary')}")
    md_lines.append("")
    md_lines.append(f"**Channel:** {video_info.get('channel_name', 'Unknown')}")
    md_lines.append(f"**Duration:** {video_info.get('duration', 'N/A')}")
    md_lines.append("")
    
    topics = video_info.get("topics", [])
    if topics:
        md_lines.append("## Key Topics")
        md_lines.append("")
        for topic in topics:
            md_lines.append(f"- {topic}")
        md_lines.append("")
    
    md_lines.append("## Summary")
    md_lines.append("")
    md_lines.append(video_info.get("summary", "No summary available"))
    
    return "\n".join(md_lines)


def export_chat_only(video_title: str, chat_messages: list) -> str:
    md_lines = []
    
    md_lines.append(f"# Chat: {video_title}")
    md_lines.append("")
    md_lines.append(f"**Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    
    for msg in chat_messages:
        role = "**You:**" if msg["role"] == "user" else "**AI:**"
        md_lines.append(f"{role} {msg['content']}")
        md_lines.append("")
    
    return "\n".join(md_lines)
