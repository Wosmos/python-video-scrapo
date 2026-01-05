// State
let currentVideo = null;
let chatMessages = [];
let videoHistory = [];

// DOM Elements
const videoUrlInput = document.getElementById('videoUrl');
const analyzeBtn = document.getElementById('analyzeBtn');
const videoInfoCard = document.getElementById('videoInfoCard');
const chatContainer = document.getElementById('chatContainer');
const chatPlaceholder = document.getElementById('chatPlaceholder');
const chatMessagesEl = document.getElementById('chatMessages');
const chatInputContainer = document.getElementById('chatInputContainer');
const chatInput = document.getElementById('chatInput');
const sendBtn = document.getElementById('sendBtn');
const chatActions = document.getElementById('chatActions');
const loadingOverlay = document.getElementById('loadingOverlay');
const loadingText = document.getElementById('loadingText');
const historyList = document.getElementById('historyList');

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById(`${btn.dataset.tab}-tab`).classList.add('active');
    });
});

// Mock data for demo
const mockVideos = {
    youtube: {
        platform: 'youtube',
        video_id: 'dQw4w9WgXcQ',
        title: 'Sample YouTube Video - Understanding AI and Machine Learning',
        description: 'A comprehensive guide to understanding artificial intelligence and machine learning concepts.',
        thumbnail_url: 'https://picsum.photos/640/360?random=1',
        duration: '12:34',
        channel_name: 'Tech Explained',
        transcript: 'Welcome to this video about artificial intelligence. Today we will explore the fundamentals of machine learning, neural networks, and how AI is transforming various industries. Machine learning is a subset of AI that enables computers to learn from data without being explicitly programmed. Neural networks are inspired by the human brain and consist of interconnected nodes that process information. Deep learning uses multiple layers of neural networks to analyze complex patterns in data.',
        summary: 'This video provides a comprehensive introduction to artificial intelligence and machine learning. The presenter explains the fundamental concepts including neural networks, deep learning, and their real-world applications. Key topics covered include how machines learn from data, the architecture of neural networks, and the impact of AI on various industries such as healthcare, finance, and transportation.',
        topics: ['Artificial Intelligence', 'Machine Learning', 'Neural Networks', 'Deep Learning', 'Technology']
    },
    tiktok: {
        platform: 'tiktok',
        video_id: '123456789',
        title: 'Quick Coding Tips #programming',
        description: '5 tips to improve your coding skills',
        thumbnail_url: 'https://picsum.photos/640/360?random=2',
        duration: '0:45',
        channel_name: '@codingtips',
        transcript: 'Here are 5 quick tips to improve your coding. First, practice every day. Second, read other peoples code. Third, work on real projects. Fourth, learn to debug effectively. Fifth, never stop learning.',
        summary: 'A quick TikTok video sharing 5 essential tips for improving coding skills: daily practice, reading others code, working on real projects, effective debugging, and continuous learning.',
        topics: ['Programming', 'Coding Tips', 'Software Development', 'Learning']
    }
};

// Utility functions
function showLoading(text = 'Analyzing video...') {
    loadingText.textContent = text;
    loadingOverlay.classList.add('active');
}

function hideLoading() {
    loadingOverlay.classList.remove('active');
}

function detectPlatform(url) {
    if (url.includes('youtube.com') || url.includes('youtu.be')) return 'youtube';
    if (url.includes('tiktok.com')) return 'tiktok';
    if (url.includes('twitter.com') || url.includes('x.com')) return 'twitter';
    if (url.includes('instagram.com')) return 'instagram';
    return null;
}

// Simulate API call with mock data
async function analyzeVideo(url) {
    const platform = detectPlatform(url);
    
    if (!platform) {
        throw new Error('Unsupported URL. Please use YouTube, TikTok, Twitter, or Instagram.');
    }
    
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // Return mock data based on platform
    const baseData = mockVideos[platform] || mockVideos.youtube;
    return {
        ...baseData,
        url: url,
        id: Date.now()
    };
}

// Simulate AI chat response
async function getChatResponse(video, messages, userMessage) {
    await new Promise(resolve => setTimeout(resolve, 800));
    
    const responses = [
        `Based on the video "${video.title}", ${userMessage.toLowerCase().includes('summary') ? 'here\'s a brief summary: ' + video.summary : 'I can help you understand the content better.'}`,
        `The video discusses ${video.topics.slice(0, 3).join(', ')}. ${userMessage.toLowerCase().includes('topic') ? 'These are the main themes covered.' : 'Would you like me to elaborate on any specific topic?'}`,
        `Great question! The video by ${video.channel_name} covers this topic around the middle section. The key point is that ${video.summary.split('.')[0]}.`,
        `From the transcript, I can see that the creator explains this concept clearly. The main takeaway is related to ${video.topics[0]}.`
    ];
    
    return responses[Math.floor(Math.random() * responses.length)];
}


// Display video info
function displayVideoInfo(video) {
    currentVideo = video;
    
    document.getElementById('videoThumbnail').src = video.thumbnail_url;
    document.getElementById('videoTitle').textContent = video.title;
    document.getElementById('channelName').textContent = `👤 ${video.channel_name}`;
    document.getElementById('videoDuration').textContent = `⏱️ ${video.duration}`;
    
    const platformBadge = document.getElementById('platformBadge');
    platformBadge.textContent = video.platform.toUpperCase();
    platformBadge.className = `platform-badge platform-${video.platform}`;
    
    // Topics
    const topicsContainer = document.getElementById('topicsContainer');
    topicsContainer.innerHTML = video.topics.map(topic => 
        `<span class="topic-tag">${topic}</span>`
    ).join('');
    
    // Summary
    document.getElementById('videoSummary').textContent = video.summary;
    
    // Transcript
    document.getElementById('transcriptContent').textContent = video.transcript || 'Transcript not available';
    
    videoInfoCard.style.display = 'block';
    
    // Enable chat
    chatPlaceholder.style.display = 'none';
    chatInputContainer.style.display = 'flex';
    
    // Add to history
    addToHistory(video);
}

// Add video to history
function addToHistory(video) {
    // Check if already exists
    const exists = videoHistory.find(v => v.url === video.url);
    if (!exists) {
        videoHistory.unshift(video);
        if (videoHistory.length > 20) videoHistory.pop();
        renderHistory();
    }
}

// Render history sidebar
function renderHistory() {
    if (videoHistory.length === 0) {
        historyList.innerHTML = `
            <div class="empty-state">
                <p>No videos analyzed yet.</p>
                <p>Enter a URL to get started!</p>
            </div>
        `;
        return;
    }
    
    historyList.innerHTML = videoHistory.map(video => `
        <div class="history-item" data-url="${video.url}">
            <img src="${video.thumbnail_url}" alt="${video.title}">
            <h4>${video.title}</h4>
            <div class="meta">${video.platform} • ${video.duration}</div>
        </div>
    `).join('');
    
    // Add click handlers
    document.querySelectorAll('.history-item').forEach(item => {
        item.addEventListener('click', () => {
            const url = item.dataset.url;
            const video = videoHistory.find(v => v.url === url);
            if (video) {
                displayVideoInfo(video);
                chatMessages = [];
                renderChatMessages();
            }
        });
    });
}

// Add chat message
function addChatMessage(role, content) {
    chatMessages.push({ role, content });
    renderChatMessages();
}

// Render chat messages
function renderChatMessages() {
    if (chatMessages.length === 0) {
        chatMessagesEl.innerHTML = '';
        chatActions.style.display = 'none';
        return;
    }
    
    chatMessagesEl.innerHTML = chatMessages.map(msg => `
        <div class="message ${msg.role}">${msg.content}</div>
    `).join('');
    
    chatActions.style.display = 'flex';
    chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
}

// Event Listeners
analyzeBtn.addEventListener('click', async () => {
    const url = videoUrlInput.value.trim();
    if (!url) {
        alert('Please enter a video URL');
        return;
    }
    
    try {
        showLoading('Extracting video information...');
        const video = await analyzeVideo(url);
        
        showLoading('Generating AI summary...');
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        hideLoading();
        displayVideoInfo(video);
        chatMessages = [];
        renderChatMessages();
    } catch (error) {
        hideLoading();
        alert(error.message);
    }
});

// Send chat message
async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message || !currentVideo) return;
    
    chatInput.value = '';
    addChatMessage('user', message);
    
    sendBtn.disabled = true;
    const response = await getChatResponse(currentVideo, chatMessages, message);
    sendBtn.disabled = false;
    
    addChatMessage('assistant', response);
}

sendBtn.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});

// Clear chat
document.getElementById('clearChatBtn').addEventListener('click', () => {
    chatMessages = [];
    renderChatMessages();
});

// Export functions
function downloadFile(content, filename) {
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

document.getElementById('exportSummaryBtn').addEventListener('click', () => {
    if (!currentVideo) return;
    const content = `# ${currentVideo.title}\n\n**Channel:** ${currentVideo.channel_name}\n**Duration:** ${currentVideo.duration}\n**Platform:** ${currentVideo.platform}\n\n## Topics\n${currentVideo.topics.map(t => `- ${t}`).join('\n')}\n\n## Summary\n${currentVideo.summary}`;
    downloadFile(content, `${currentVideo.title.slice(0, 30)}_summary.md`);
});

document.getElementById('exportAllBtn').addEventListener('click', () => {
    if (!currentVideo) return;
    let content = `# ${currentVideo.title}\n\n**Channel:** ${currentVideo.channel_name}\n**Duration:** ${currentVideo.duration}\n\n## Summary\n${currentVideo.summary}\n\n## Chat History\n`;
    chatMessages.forEach(msg => {
        content += `\n**${msg.role === 'user' ? 'You' : 'AI'}:** ${msg.content}\n`;
    });
    downloadFile(content, `${currentVideo.title.slice(0, 30)}_full.md`);
});

document.getElementById('exportChatBtn').addEventListener('click', () => {
    if (!currentVideo || chatMessages.length === 0) return;
    let content = `# Chat about: ${currentVideo.title}\n\n`;
    chatMessages.forEach(msg => {
        content += `**${msg.role === 'user' ? 'You' : 'AI'}:** ${msg.content}\n\n`;
    });
    downloadFile(content, 'chat_export.md');
});

// Batch processing
document.getElementById('batchProcessBtn').addEventListener('click', async () => {
    const urls = document.getElementById('batchUrls').value.trim().split('\n').filter(u => u.trim());
    if (urls.length === 0) {
        alert('Please enter at least one URL');
        return;
    }
    
    const progressEl = document.getElementById('batchProgress');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const resultsEl = document.getElementById('batchResults');
    
    progressEl.style.display = 'block';
    resultsEl.innerHTML = '';
    
    for (let i = 0; i < urls.length; i++) {
        const url = urls[i].trim();
        progressText.textContent = `Processing video ${i + 1}/${urls.length}...`;
        progressFill.style.width = `${((i) / urls.length) * 100}%`;
        
        try {
            const video = await analyzeVideo(url);
            addToHistory(video);
            resultsEl.innerHTML += `<div class="batch-result-item success">✅ ${video.title}</div>`;
        } catch (error) {
            resultsEl.innerHTML += `<div class="batch-result-item error">❌ ${url.slice(0, 50)}... - ${error.message}</div>`;
        }
    }
    
    progressFill.style.width = '100%';
    progressText.textContent = '✅ Batch processing complete!';
});

// Search and filter
document.getElementById('searchInput').addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase();
    document.querySelectorAll('.history-item').forEach(item => {
        const title = item.querySelector('h4').textContent.toLowerCase();
        item.style.display = title.includes(query) ? 'block' : 'none';
    });
});

document.getElementById('platformFilter').addEventListener('change', (e) => {
    const platform = e.target.value;
    document.querySelectorAll('.history-item').forEach(item => {
        const meta = item.querySelector('.meta').textContent.toLowerCase();
        item.style.display = (platform === 'all' || meta.includes(platform)) ? 'block' : 'none';
    });
});

// Initialize
renderHistory();
