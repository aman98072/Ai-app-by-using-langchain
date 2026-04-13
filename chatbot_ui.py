import streamlit as st
from datetime import datetime
import time
import requests
import json

# ==============================
# CONFIG
# ==============================
API_URL = "http://127.0.0.1:8002/chat"
API_URL_ASYNC = "http://127.0.0.1:8002/chat/async"
API_URL_STATUS = "http://127.0.0.1:8002/chat/status"

st.set_page_config(
    page_title="AI Article Generator",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================
# CUSTOM CSS
# ==============================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    * { font-family: 'Inter', sans-serif !important; }

    /* === Base === */
    .stApp { background: #f8fafc; }

    /* === Main Container === */
    [data-testid="stMainBlockContainer"] {
        max-width: 1100px !important;
        margin: 0 auto !important;
        padding: 20px !important;
    }

    /* === Header === */
    .header {
        text-align: center;
        padding: 30px 0 40px;
    }
    .header-icon {
        font-size: 56px;
        margin-bottom: 16px;
    }
    .header h1 {
        font-size: 36px;
        font-weight: 700;
        color: #1e293b;
        margin: 0 0 8px 0;
        letter-spacing: -0.5px;
    }
    .header p {
        color: #64748b;
        font-size: 16px;
        margin: 0;
    }

    /* === Input Card === */
    .input-card {
        background: white;
        border-radius: 20px;
        padding: 24px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.06);
        margin-bottom: 30px;
        border: 1px solid #e2e8f0;
    }
    .input-card h3 {
        color: #1e293b;
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 16px;
    }

    /* === Input Box === */
    .stTextInput > div > div > input {
        background: #f8fafc !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 16px 20px !important;
        font-size: 16px !important;
        transition: all 0.3s;
    }
    .stTextInput > div > div > input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.1) !important;
    }

    /* === Generate Button === */
    .generate-btn > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 14px 32px !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4) !important;
        transition: all 0.3s;
        width: 100%;
    }
    .generate-btn > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(99, 102, 241, 0.5) !important;
    }

    /* === Loading Spinner === */
    .loading-card {
        background: white;
        border-radius: 20px;
        padding: 60px 40px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0;
    }
    .loading-icon {
        font-size: 48px;
        margin-bottom: 20px;
        animation: pulse 1.5s infinite;
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.1); opacity: 0.7; }
    }
    .loading-text {
        color: #64748b;
        font-size: 18px;
        font-weight: 500;
    }
    .loading-steps {
        margin-top: 20px;
        color: #94a3b8;
        font-size: 14px;
    }

    /* === Result Card === */
    .result-card {
        background: white;
        border-radius: 20px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0;
        margin-bottom: 24px;
    }
    .result-header {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        padding: 20px 24px;
        color: white;
    }
    .result-header h2 {
        margin: 0;
        font-size: 20px;
        font-weight: 600;
    }

    /* === Tabs === */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f1f5f9;
        border-radius: 12px;
        padding: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        color: #64748b;
    }
    .stTabs [aria-selected="true"] {
        background: white !important;
        color: #6366f1 !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }

    /* === Article Content === */
    .article-content {
        background: #fafafa;
        border-radius: 12px;
        padding: 24px;
        line-height: 1.8;
        color: #334155;
        font-size: 15px;
    }
    .article-content h1 {
        color: #1e293b;
        font-size: 28px;
        margin: 0 0 20px 0;
        padding-bottom: 12px;
        border-bottom: 2px solid #6366f1;
    }
    .article-content h2 {
        color: #1e293b;
        font-size: 22px;
        margin: 24px 0 12px 0;
    }
    .article-content h3 {
        color: #475569;
        font-size: 18px;
        margin: 20px 0 10px 0;
    }
    .article-content p {
        margin: 12px 0;
    }
    .article-content ul, .article-content ol {
        margin: 12px 0;
        padding-left: 24px;
    }
    .article-content li {
        margin: 6px 0;
    }
    .article-content blockquote {
        background: #f1f5f9;
        border-left: 4px solid #6366f1;
        padding: 16px 20px;
        margin: 16px 0;
        border-radius: 0 8px 8px 0;
        font-style: italic;
        color: #64748b;
    }

    /* === Tags === */
    .tags-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 20px;
    }
    .tag {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 500;
    }

    /* === Rating Card === */
    .rating-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 16px;
        padding: 24px;
    }
    .rating-item {
        background: #f8fafc;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .rating-label {
        color: #64748b;
        font-size: 13px;
        font-weight: 500;
        margin-bottom: 8px;
    }
    .rating-score {
        font-size: 32px;
        font-weight: 700;
        color: #6366f1;
    }
    .rating-max {
        font-size: 16px;
        color: #94a3b8;
    }
    .rating-bar {
        height: 6px;
        background: #e2e8f0;
        border-radius: 3px;
        margin-top: 10px;
        overflow: hidden;
    }
    .rating-fill {
        height: 100%;
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
        border-radius: 3px;
        transition: width 1s ease;
    }

    /* === Plagiarism Card === */
    .plagiarism-card {
        padding: 24px;
    }
    .plagiarism-percentage {
        text-align: center;
        padding: 30px;
        background: #f0fdf4;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .plagiarism-number {
        font-size: 64px;
        font-weight: 700;
        color: #22c55e;
    }
    .plagiarism-label {
        color: #64748b;
        font-size: 14px;
        margin-top: 8px;
    }
    .plagiarism-section h4 {
        color: #1e293b;
        font-size: 16px;
        margin: 20px 0 12px 0;
    }
    .plagiarism-section p {
        color: #64748b;
        line-height: 1.7;
    }

    /* === Status Badge === */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 500;
    }
    .status-badge.processing {
        background: #fef3c7;
        color: #d97706;
    }
    .status-badge.completed {
        background: #dcfce7;
        color: #16a34a;
    }

    /* === Divider === */
    .stDivider { border-color: #e2e8f0 !important; }

    /* === Footer === */
    .footer {
        text-align: center;
        padding: 30px 0;
        color: #94a3b8;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# ==============================
# SESSION STATE
# ==============================
if "result" not in st.session_state:
    st.session_state.result = None

if "loading" not in st.session_state:
    st.session_state.loading = False

if "task_id" not in st.session_state:
    st.session_state.task_id = None


# ==============================
# HELPER FUNCTIONS
# ==============================
def poll_task_status(task_id: str, timeout: int = 300) -> dict:
    """Poll task status until completed"""
    start_time = time.time()
    status_container = st.empty()

    while time.time() - start_time < timeout:
        try:
            resp = requests.get(f"{API_URL_STATUS}/{task_id}", timeout=10)
            data = resp.json()

            if data.get("status") == "completed":
                return {"success": True, "result": data.get("result")}

            elif data.get("status") == "failed":
                return {"success": False, "error": data.get("error")}

            elif data.get("status") == "running":
                status_container.info("🔄 Processing... Please wait")

        except Exception as e:
            return {"success": False, "error": str(e)}

        time.sleep(3)

    return {"success": False, "error": "Timeout exceeded"}


def generate_article(topic: str) -> dict:
    """Start async task and poll for results"""
    try:
        # Start task
        resp = requests.post(API_URL_ASYNC, json={"message": topic}, timeout=30)
        data = resp.json()
        task_id = data.get("task_id")

        if not task_id:
            return {"success": False, "error": "Failed to start task"}

        # Poll for results
        result = poll_task_status(task_id)
        return result

    except Exception as e:
        return {"success": False, "error": str(e)}


def render_rating(rating_text):
    """Render rating - handles both int and string."""
    import re

    # If rating is already a number, show it directly
    if isinstance(rating_text, (int, float)):
        score = float(rating_text)
        st.markdown(f"""
        <div class="rating-grid">
            <div class="rating-item">
                <div class="rating-label">Overall Rating</div>
                <div class="rating-score">{int(score)}<span class="rating-max">/10</span></div>
                <div class="rating-bar"><div class="rating-fill" style="width:{score*10}%"></div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return
    scores = {}
    patterns = [
        (r'Content Quality[:\s]+(\d+(?:\.\d+)?)', 'Content Quality'),
        (r'Relevance[:\s]+(\d+(?:\.\d+)?)', 'Relevance'),
        (r'Grammar[:\s]+(\d+(?:\.\d+)?)', 'Grammar'),
        (r'Overall Quality[:\s]+(\d+(?:\.\d+)?)', 'Overall Quality'),
        (r'Overall Rating[:\s]+(\d+(?:\.\d+)?)', 'Overall'),
    ]

    for pattern, label in patterns:
        match = re.search(pattern, rating_text, re.IGNORECASE)
        if match:
            scores[label] = float(match.group(1))

    if scores:
        st.markdown("""
        <div class="rating-grid">
            <div class="rating-item">
                <div class="rating-label">Content Quality</div>
                <div class="rating-score">{}<span class="rating-max">/10</span></div>
                <div class="rating-bar"><div class="rating-fill" style="width:{}%"></div></div>
            </div>
            <div class="rating-item">
                <div class="rating-label">Relevance</div>
                <div class="rating-score">{}<span class="rating-max">/10</span></div>
                <div class="rating-bar"><div class="rating-fill" style="width:{}%"></div></div>
            </div>
            <div class="rating-item">
                <div class="rating-label">Grammar</div>
                <div class="rating-score">{}<span class="rating-max">/10</span></div>
                <div class="rating-bar"><div class="rating-fill" style="width:{}%"></div></div>
            </div>
            <div class="rating-item">
                <div class="rating-label">Overall</div>
                <div class="rating-score">{}<span class="rating-max">/10</span></div>
                <div class="rating-bar"><div class="rating-fill" style="width:{}%"></div></div>
            </div>
        </div>
        """.format(
            scores.get('Content Quality', 0), (scores.get('Content Quality', 0) / 10) * 100,
            scores.get('Relevance', 0), (scores.get('Relevance', 0) / 10) * 100,
            scores.get('Grammar', 0), (scores.get('Grammar', 0) / 10) * 100,
            scores.get('Overall', 0), (scores.get('Overall', 0) / 10) * 100
        ), unsafe_allow_html=True)
    else:
        st.markdown(rating_text)


def render_plagiarism(report):
    """Render plagiarism report - handles both str and None."""
    import re

    if not report:
        st.info("No plagiarism report available.")
        return

    # Extract percentage
    match = re.search(r'(\d+(?:\.\d+)?)\s*%', report)
    percentage = float(match.group(1)) if match else 0

    # Determine color
    if percentage < 20:
        color = "#22c55e"  # Green
        status = "Excellent"
    elif percentage < 50:
        color = "#f59e0b"  # Yellow
        status = "Moderate"
    else:
        color = "#ef4444"  # Red
        status = "High"

    st.markdown(f"""
    <div class="plagiarism-card">
        <div class="plagiarism-percentage">
            <div class="plagiarism-number" style="color:{color}">{percentage}%</div>
            <div class="plagiarism-label">{status} Plagiarism Score</div>
        </div>
        <div class="plagiarism-section">
            <h4>📋 Detailed Analysis</h4>
            <p>{report}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==============================
# HEADER
# ==============================
st.markdown("""
<div class="header">
    <div class="header-icon">✍️</div>
    <h1>AI Article Generator</h1>
    <p>Generate high-quality articles with AI-powered content, ratings & plagiarism checks</p>
</div>
""", unsafe_allow_html=True)


# ==============================
# INPUT SECTION
# ==============================
st.markdown('<div class="input-card">', unsafe_allow_html=True)
st.markdown("<h3>📝 Enter Your Article Topic</h3>", unsafe_allow_html=True)

col1, col2 = st.columns([4, 1])

with col1:
    topic = st.text_input(
        "",
        placeholder="e.g., Benefits of Artificial Intelligence in Healthcare...",
        label_visibility="collapsed"
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="generate-btn">', unsafe_allow_html=True)
    generate_clicked = st.button("🚀 Generate Article", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)


# ==============================
# GENERATE ARTICLE
# ==============================
if generate_clicked and topic.strip():
    st.session_state.loading = True
    st.session_state.result = None

    with st.container():
        st.markdown("""
        <div class="loading-card">
            <div class="loading-icon">⚡</div>
            <div class="loading-text">Generating your article...</div>
            <div class="loading-steps">Writing content → Rating quality → Checking plagiarism</div>
        </div>
        """, unsafe_allow_html=True)

    result = generate_article(topic.strip())
    st.session_state.loading = False

    if result.get("success"):
        st.session_state.result = result.get("result")
    else:
        st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
        st.session_state.result = None


# ==============================
# DISPLAY RESULTS
# ==============================
if st.session_state.result:
    result = st.session_state.result
    article = result.get("article", "")
    rating = result.get("rating", "")
    plagiarism = result.get("plagiarism_report", "")

    # Extract tags from article
    import re
    tags = re.findall(r'#\w+', article)
    if tags:
        tags_html = " ".join([f'<span class="tag">{t}</span>' for t in tags])
        article = re.sub(r'Tags:\s*.*', '', article)

    st.success("✅ Article generated successfully!")

    # Tabs for organized display
    tab1, tab2, tab3 = st.tabs(["📄 Article", "⭐ Rating", "🔍 Plagiarism"])

    with tab1:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        st.markdown('<div class="result-header"><h2>📝 Generated Article</h2></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="article-content">{article}</div>', unsafe_allow_html=True)
        if tags:
            st.markdown(f'<div class="tags-container">{tags_html}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        st.markdown('<div class="result-header"><h2>⭐ Content Rating</h2></div>', unsafe_allow_html=True)
        render_rating(rating)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        st.markdown('<div class="result-header"><h2>🔍 Plagiarism Report</h2></div>', unsafe_allow_html=True)
        render_plagiarism(plagiarism)
        st.markdown('</div>', unsafe_allow_html=True)


# ==============================
# FOOTER
# ==============================
st.markdown("""
<div class="footer">
    <p>🚀 Powered by CrewAI Agents • FastAPI • Streamlit</p>
</div>
""", unsafe_allow_html=True)
