import streamlit as st
import uuid
from database import SessionLocal, init_db
from models import Video, ChatSession, ChatMessage, User
from video_service import extract_video_info, extract_batch_video_info
from ai_service import generate_summary, chat_with_context
from export_service import export_to_markdown, export_summary_only, export_chat_only
from sqlalchemy import or_

st.set_page_config(
    page_title="Video Content Analyzer",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background-color: #F9FAFB;
    }
    
    .stApp {
        background-color: #F9FAFB;
    }
    
    .video-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    .video-title {
        color: #111827;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    
    .video-meta {
        color: #6B7280;
        font-size: 0.875rem;
        margin-bottom: 5px;
    }
    
    .topic-tag {
        display: inline-block;
        background-color: #EEF2FF;
        color: #4F46E5;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 500;
        margin: 2px;
    }
    
    .summary-section {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 20px;
        margin-top: 15px;
    }
    
    .section-title {
        color: #2563EB;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    
    .chat-container {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 20px;
        height: 100%;
    }
    
    .user-message {
        background-color: #2563EB;
        color: white;
        padding: 12px 16px;
        border-radius: 12px 12px 0 12px;
        margin: 10px 0;
        max-width: 80%;
        margin-left: auto;
    }
    
    .assistant-message {
        background-color: #F3F4F6;
        color: #111827;
        padding: 12px 16px;
        border-radius: 12px 12px 12px 0;
        margin: 10px 0;
        max-width: 80%;
    }
    
    .stButton > button {
        background-color: #2563EB;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
    }
    
    .stButton > button:hover {
        background-color: #1D4ED8;
    }
    
    .success-badge {
        background-color: #10B981;
        color: white;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #E5E7EB;
    }
    
    div[data-testid="stSidebarContent"] {
        background-color: #FFFFFF;
    }
    
    .history-item {
        padding: 10px;
        border-radius: 8px;
        margin-bottom: 8px;
        background-color: #F9FAFB;
        border: 1px solid #E5E7EB;
        cursor: pointer;
    }
    
    .history-item:hover {
        background-color: #EEF2FF;
        border-color: #C7D2FE;
    }
    
    .platform-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .platform-youtube { background-color: #FF0000; color: white; }
    .platform-tiktok { background-color: #000000; color: white; }
    .platform-twitter { background-color: #1DA1F2; color: white; }
    .platform-instagram { background-color: #E4405F; color: white; }
</style>
""", unsafe_allow_html=True)

init_db()

if "current_video" not in st.session_state:
    st.session_state.current_video = None
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "session_key" not in st.session_state:
    st.session_state.session_key = str(uuid.uuid4())
if "processing" not in st.session_state:
    st.session_state.processing = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "view_mode" not in st.session_state:
    st.session_state.view_mode = "single"


def get_or_create_user(user_id: str, username: str = None, profile_image: str = None):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            user = User(user_id=user_id, username=username or "User", profile_image=profile_image)
            db.add(user)
            db.commit()
            db.refresh(user)
        return {"id": user.id, "user_id": user.user_id, "username": user.username}
    finally:
        db.close()


def get_cached_video(url: str, user_id: int = None):
    db = SessionLocal()
    try:
        query = db.query(Video).filter(Video.url == url)
        if user_id:
            query = query.filter(Video.user_id == user_id)
        video = query.first()
        if video:
            return {
                "id": video.id,
                "url": video.url,
                "platform": video.platform,
                "video_id": video.video_id,
                "title": video.title,
                "description": video.description,
                "thumbnail_url": video.thumbnail_url,
                "duration": video.duration,
                "channel_name": video.channel_name,
                "transcript": video.transcript,
                "transcript_with_timestamps": video.transcript_with_timestamps or [],
                "summary": video.summary,
                "topics": video.topics or [],
            }
        return None
    finally:
        db.close()


def get_video_history(user_id: int = None, search_query: str = None, platform_filter: str = None, limit: int = 20):
    db = SessionLocal()
    try:
        query = db.query(Video)
        
        if user_id:
            query = query.filter(Video.user_id == user_id)
        
        if search_query:
            search_term = f"%{search_query}%"
            query = query.filter(
                or_(
                    Video.title.ilike(search_term),
                    Video.channel_name.ilike(search_term),
                    Video.summary.ilike(search_term)
                )
            )
        
        if platform_filter and platform_filter != "All":
            query = query.filter(Video.platform == platform_filter.lower())
        
        videos = query.order_by(Video.created_at.desc()).limit(limit).all()
        
        return [
            {
                "id": v.id,
                "url": v.url,
                "platform": v.platform,
                "title": v.title,
                "thumbnail_url": v.thumbnail_url,
                "channel_name": v.channel_name,
                "duration": v.duration,
                "created_at": v.created_at,
                "summary": v.summary,
                "topics": v.topics or [],
                "transcript": v.transcript,
                "transcript_with_timestamps": v.transcript_with_timestamps or [],
            }
            for v in videos
        ]
    finally:
        db.close()


def save_video(video_info: dict, summary: str, topics: list, user_id: int = None):
    db = SessionLocal()
    try:
        video = Video(
            url=video_info["url"],
            platform=video_info["platform"],
            video_id=video_info["video_id"],
            title=video_info["title"],
            description=video_info.get("description", ""),
            thumbnail_url=video_info.get("thumbnail_url", ""),
            duration=video_info.get("duration", ""),
            channel_name=video_info.get("channel_name", ""),
            transcript=video_info.get("transcript", ""),
            transcript_with_timestamps=video_info.get("transcript_with_timestamps", []),
            summary=summary,
            topics=topics,
            user_id=user_id,
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        return video.id
    finally:
        db.close()


def save_chat_message(video_id: int, session_key: str, role: str, content: str):
    db = SessionLocal()
    try:
        session = db.query(ChatSession).filter(ChatSession.session_key == session_key).first()
        if not session:
            session = ChatSession(video_id=video_id, session_key=session_key)
            db.add(session)
            db.commit()
            db.refresh(session)
        
        message = ChatMessage(session_id=session.id, role=role, content=content)
        db.add(message)
        db.commit()
    finally:
        db.close()


def load_chat_history(session_key: str):
    db = SessionLocal()
    try:
        session = db.query(ChatSession).filter(ChatSession.session_key == session_key).first()
        if session:
            messages = db.query(ChatMessage).filter(ChatMessage.session_id == session.id).order_by(ChatMessage.created_at).all()
            return [{"role": msg.role, "content": msg.content} for msg in messages]
        return []
    finally:
        db.close()


def delete_video(video_id: int):
    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            db.delete(video)
            db.commit()
            return True
        return False
    finally:
        db.close()


with st.sidebar:
    st.markdown("### 📚 Video History")
    
    search_query = st.text_input("🔍 Search videos", placeholder="Search by title, channel...")
    
    platform_options = ["All", "YouTube", "TikTok", "Twitter", "Instagram"]
    platform_filter = st.selectbox("Filter by platform", platform_options)
    
    st.markdown("---")
    
    user_id = st.session_state.current_user.get("id") if st.session_state.current_user else None
    history = get_video_history(user_id=user_id, search_query=search_query, platform_filter=platform_filter)
    
    if history:
        for video in history:
            platform_class = f"platform-{video['platform']}"
            with st.container():
                col_thumb, col_info = st.columns([1, 2])
                with col_thumb:
                    if video.get("thumbnail_url"):
                        st.image(video["thumbnail_url"], width=80)
                with col_info:
                    st.markdown(f"**{video['title'][:40]}...**" if len(video.get('title', '')) > 40 else f"**{video.get('title', 'Untitled')}**")
                    st.caption(f"{video.get('platform', '').title()} • {video.get('duration', 'N/A')}")
                
                if st.button("Load", key=f"load_{video['id']}", use_container_width=True):
                    st.session_state.current_video = video
                    st.session_state.chat_messages = []
                    st.session_state.session_key = str(uuid.uuid4())
                    st.rerun()
                
                st.markdown("---")
    else:
        st.info("No videos analyzed yet. Enter a URL to get started!")


st.title("🎬 Video Content Analyzer")
st.markdown("*Analyze videos with AI-powered summaries and interactive chat*")

tab1, tab2 = st.tabs(["📹 Single Video", "📦 Batch Processing"])

with tab1:
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown("### 📹 Video Input")
        
        video_url = st.text_input(
            "Enter video URL",
            placeholder="https://www.youtube.com/watch?v=...",
            help="Supports YouTube, TikTok, Twitter/X, and Instagram"
        )
        
        if st.button("🔍 Analyze Video", use_container_width=True, disabled=st.session_state.processing, key="analyze_single"):
            if video_url:
                user_id = st.session_state.current_user.get("id") if st.session_state.current_user else None
                cached = get_cached_video(video_url, user_id)
                
                if cached:
                    st.session_state.current_video = cached
                    st.session_state.chat_messages = []
                    st.session_state.session_key = str(uuid.uuid4())
                    st.success("✅ Loaded from cache!")
                    st.rerun()
                else:
                    st.session_state.processing = True
                    
                    with st.spinner("Extracting video information..."):
                        video_info = extract_video_info(video_url)
                    
                    if "error" in video_info:
                        st.error(f"❌ {video_info['error']}")
                        st.session_state.processing = False
                    else:
                        with st.spinner("Generating AI summary and topics..."):
                            ai_result = generate_summary(
                                video_info.get("title", ""),
                                video_info.get("description", ""),
                                video_info.get("transcript", "")
                            )
                        
                        summary = ai_result.get("summary", "Summary not available")
                        topics = ai_result.get("topics", [])
                        
                        video_id = save_video(video_info, summary, topics, user_id)
                        
                        video_info["id"] = video_id
                        video_info["summary"] = summary
                        video_info["topics"] = topics
                        
                        st.session_state.current_video = video_info
                        st.session_state.chat_messages = []
                        st.session_state.session_key = str(uuid.uuid4())
                        st.session_state.processing = False
                        
                        st.success("✅ Video analyzed successfully!")
                        st.rerun()
            else:
                st.warning("Please enter a video URL")
        
        if st.session_state.current_video:
            video = st.session_state.current_video
            
            st.markdown("---")
            st.markdown("### 📋 Video Information")
            
            if video.get("thumbnail_url"):
                st.image(video["thumbnail_url"], use_container_width=True)
            
            st.markdown(f"**{video.get('title', 'Unknown Title')}**")
            st.markdown(f"👤 {video.get('channel_name', 'Unknown')} • ⏱️ {video.get('duration', 'N/A')}")
            
            platform = video.get('platform', 'Unknown')
            platform_colors = {
                "youtube": "#FF0000",
                "tiktok": "#000000", 
                "twitter": "#1DA1F2",
                "instagram": "#E4405F"
            }
            platform_color = platform_colors.get(platform.lower(), "#6B7280")
            st.markdown(f'<span style="background-color: {platform_color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.75rem;">{platform.upper()}</span>', unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown("### 🏷️ Topics")
            
            topics = video.get("topics", [])
            if topics:
                topic_html = " ".join([f'<span class="topic-tag">{topic}</span>' for topic in topics])
                st.markdown(f'<div>{topic_html}</div>', unsafe_allow_html=True)
            else:
                st.markdown("*No topics identified*")
            
            st.markdown("---")
            st.markdown("### 📝 Summary")
            st.markdown(video.get("summary", "No summary available"))
            
            with st.expander("📜 View Transcript"):
                transcript = video.get("transcript", "")
                if transcript and not transcript.startswith("Transcript not available"):
                    st.text_area("Full Transcript", transcript, height=300, disabled=True)
                else:
                    st.info("Transcript not available for this video")
            
            st.markdown("---")
            st.markdown("### 📥 Export")
            
            export_col1, export_col2 = st.columns(2)
            
            with export_col1:
                summary_md = export_summary_only(video)
                st.download_button(
                    "📄 Export Summary",
                    summary_md,
                    file_name=f"{video.get('title', 'video')[:30]}_summary.md",
                    mime="text/markdown",
                    use_container_width=True
                )
            
            with export_col2:
                if st.session_state.chat_messages:
                    full_md = export_to_markdown(video, st.session_state.chat_messages)
                    st.download_button(
                        "💬 Export All + Chat",
                        full_md,
                        file_name=f"{video.get('title', 'video')[:30]}_full.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
    
    with col2:
        st.markdown("### 💬 Chat about this Video")
        
        if st.session_state.current_video:
            chat_container = st.container()
            
            with chat_container:
                for msg in st.session_state.chat_messages:
                    if msg["role"] == "user":
                        with st.chat_message("user"):
                            st.markdown(msg["content"])
                    else:
                        with st.chat_message("assistant"):
                            st.markdown(msg["content"])
            
            user_input = st.chat_input("Ask anything about this video...")
            
            if user_input:
                st.session_state.chat_messages.append({"role": "user", "content": user_input})
                
                video_id = st.session_state.current_video.get("id")
                if video_id:
                    save_chat_message(video_id, st.session_state.session_key, "user", user_input)
                
                with st.spinner("Thinking..."):
                    response = chat_with_context(
                        st.session_state.current_video,
                        st.session_state.chat_messages[:-1],
                        user_input,
                        include_timestamps=True
                    )
                
                st.session_state.chat_messages.append({"role": "assistant", "content": response})
                
                if video_id:
                    save_chat_message(video_id, st.session_state.session_key, "assistant", response)
                
                st.rerun()
            
            if st.session_state.chat_messages:
                col_clear, col_export = st.columns(2)
                with col_clear:
                    if st.button("🗑️ Clear Chat", key="clear_chat", use_container_width=True):
                        st.session_state.chat_messages = []
                        st.session_state.session_key = str(uuid.uuid4())
                        st.rerun()
                with col_export:
                    chat_md = export_chat_only(
                        st.session_state.current_video.get("title", "Video"),
                        st.session_state.chat_messages
                    )
                    st.download_button(
                        "💾 Export Chat",
                        chat_md,
                        file_name="chat_export.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
        else:
            st.markdown("""
            <div style="
                background-color: #EEF2FF;
                border: 1px dashed #C7D2FE;
                border-radius: 12px;
                padding: 40px;
                text-align: center;
                color: #4F46E5;
            ">
                <h3>👈 Enter a video URL to start</h3>
                <p>Once you analyze a video, you can chat about its content here.</p>
                <p style="font-size: 0.875rem; color: #6B7280;">
                    Supports YouTube, TikTok, Twitter/X, and Instagram videos
                </p>
            </div>
            """, unsafe_allow_html=True)

with tab2:
    st.markdown("### 📦 Batch Video Processing")
    st.markdown("Analyze multiple videos at once. Enter one URL per line.")
    
    batch_urls = st.text_area(
        "Video URLs (one per line)",
        placeholder="https://www.youtube.com/watch?v=...\nhttps://www.youtube.com/watch?v=...",
        height=150
    )
    
    if st.button("🚀 Process All Videos", use_container_width=True, key="batch_process"):
        if batch_urls:
            urls = [url.strip() for url in batch_urls.strip().split("\n") if url.strip()]
            
            if len(urls) > 10:
                st.warning("Maximum 10 videos per batch. Processing first 10.")
                urls = urls[:10]
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            results_container = st.container()
            
            user_id = st.session_state.current_user.get("id") if st.session_state.current_user else None
            
            for i, url in enumerate(urls):
                status_text.text(f"Processing video {i+1}/{len(urls)}...")
                progress_bar.progress((i) / len(urls))
                
                cached = get_cached_video(url, user_id)
                
                if cached:
                    with results_container:
                        st.success(f"✅ **{cached['title'][:50]}** (cached)")
                else:
                    video_info = extract_video_info(url)
                    
                    if "error" in video_info:
                        with results_container:
                            st.error(f"❌ Failed: {url[:50]}... - {video_info['error']}")
                    else:
                        ai_result = generate_summary(
                            video_info.get("title", ""),
                            video_info.get("description", ""),
                            video_info.get("transcript", "")
                        )
                        
                        summary = ai_result.get("summary", "Summary not available")
                        topics = ai_result.get("topics", [])
                        
                        save_video(video_info, summary, topics, user_id)
                        
                        with results_container:
                            st.success(f"✅ **{video_info['title'][:50]}** - Analyzed!")
            
            progress_bar.progress(1.0)
            status_text.text("✅ Batch processing complete!")
            st.balloons()
        else:
            st.warning("Please enter at least one video URL")
    
    st.markdown("---")
    st.markdown("### 📊 Batch Results")
    
    user_id = st.session_state.current_user.get("id") if st.session_state.current_user else None
    recent_videos = get_video_history(user_id=user_id, limit=5)
    
    if recent_videos:
        for video in recent_videos:
            with st.expander(f"📹 {video['title'][:60]}..."):
                st.markdown(f"**Platform:** {video['platform'].title()}")
                st.markdown(f"**Channel:** {video['channel_name']}")
                st.markdown(f"**Duration:** {video['duration']}")
                st.markdown("**Topics:** " + ", ".join(video.get("topics", [])))
                st.markdown("---")
                st.markdown(video.get("summary", "No summary"))

st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #6B7280; font-size: 0.75rem;">
        Video Content Analyzer • Powered by AI
    </div>
    """,
    unsafe_allow_html=True
)
