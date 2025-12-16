import streamlit as st
import uuid
from database import SessionLocal, init_db
from models import Video, ChatSession, ChatMessage
from video_service import extract_video_info
from ai_service import generate_summary, chat_with_context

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

def get_cached_video(url: str):
    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.url == url).first()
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
                "summary": video.summary,
                "topics": video.topics or [],
            }
        return None
    finally:
        db.close()

def save_video(video_info: dict, summary: str, topics: list):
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
            summary=summary,
            topics=topics,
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

st.title("🎬 Video Content Analyzer")
st.markdown("*Analyze videos with AI-powered summaries and interactive chat*")

col1, col2 = st.columns([1, 1.5])

with col1:
    st.markdown("### 📹 Video Input")
    
    video_url = st.text_input(
        "Enter video URL",
        placeholder="https://www.youtube.com/watch?v=...",
        help="Supports YouTube, TikTok, Twitter/X, and Instagram"
    )
    
    if st.button("🔍 Analyze Video", use_container_width=True, disabled=st.session_state.processing):
        if video_url:
            cached = get_cached_video(video_url)
            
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
                    
                    video_id = save_video(video_info, summary, topics)
                    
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
        st.markdown(f"🎥 Platform: {video.get('platform', 'Unknown').title()}")
        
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
                    user_input
                )
            
            st.session_state.chat_messages.append({"role": "assistant", "content": response})
            
            if video_id:
                save_chat_message(video_id, st.session_state.session_key, "assistant", response)
            
            st.rerun()
        
        if st.session_state.chat_messages:
            if st.button("🗑️ Clear Chat", key="clear_chat"):
                st.session_state.chat_messages = []
                st.session_state.session_key = str(uuid.uuid4())
                st.rerun()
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

st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #6B7280; font-size: 0.75rem;">
        Video Content Analyzer • Powered by AI
    </div>
    """,
    unsafe_allow_html=True
)
