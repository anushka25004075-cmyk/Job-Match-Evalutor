"""
Resume & Job Match Evaluator - Streamlit App
Beautiful UI for analyzing resume-job matches with AI
"""

import streamlit as st
import uuid
import time
import traceback
import json
from typing import Dict

# Import agent utilities
try:
    from agent import create_agent, chat as agent_chat
except Exception as imp_err:
    create_agent = None
    agent_chat = None
    IMPORT_ERROR = imp_err
else:
    IMPORT_ERROR = None

# =============================================================================
# Page Configuration & Custom Styling
# =============================================================================

st.set_page_config(
    page_title="Resume Match Evaluator",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS with distinctive design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    * {
        font-family: 'Sora', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
        color: #e8edf4;
    }
    
    /* Header styling */
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    
    .main-title {
        font-size: 2.8rem;
        font-weight: 700;
        color: white;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .subtitle {
        font-size: 1.1rem;
        color: rgba(255, 255, 255, 0.9);
        margin-top: 0.5rem;
        font-weight: 300;
    }
    
    /* Card styling */
    .card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
    }
    
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.4);
    }
    
    .score-number {
        font-size: 5rem;
        font-weight: 700;
        color: white;
        line-height: 1;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .score-label {
        font-size: 1.2rem;
        color: rgba(255, 255, 255, 0.9);
        margin-top: 0.5rem;
        font-weight: 300;
    }
    
    /* Skill tags */
    .skill-tag {
        display: inline-block;
        padding: 0.4rem 0.9rem;
        margin: 0.3rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .skill-matched {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    
    .skill-missing {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }
    
    /* Suggestion cards */
    .suggestion-card {
        background: rgba(255, 255, 255, 0.03);
        border-left: 4px solid #667eea;
        border-radius: 8px;
        padding: 1.2rem;
        margin: 0.8rem 0;
    }
    
    .suggestion-priority-high {
        border-left-color: #ef4444;
    }
    
    .suggestion-priority-medium {
        border-left-color: #f59e0b;
    }
    
    .suggestion-category {
        font-size: 0.9rem;
        font-weight: 600;
        color: #667eea;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Text areas */
    .stTextArea textarea {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        color: #6b9bff;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.9rem;
    }
    
    .stTextArea textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
    }
    
    /* Progress bars */
    .progress-container {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        height: 24px;
        margin: 0.5rem 0;
        overflow: hidden;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        height: 100%;
        border-radius: 10px;
        transition: width 0.6s ease;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    /* Chat messages */
    .chat-message {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1rem;
        margin: 0.8rem 0;
        border-left: 3px solid #667eea;
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    .status-success {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
    }
    
    .status-warning {
        background: rgba(245, 158, 11, 0.2);
        color: #f59e0b;
    }
    
    .status-error {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
        margin: 2rem 0;
    }
    
    /* Info box */
    .info-box {
        background: rgba(102, 126, 234, 0.1);
        border: 1px solid rgba(102, 126, 234, 0.3);
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# Session State Initialization
# =============================================================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_ready" not in st.session_state:
    st.session_state.agent_ready = False

if "agent_executor" not in st.session_state:
    st.session_state.agent_executor = None

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None

if "last_error" not in st.session_state:
    st.session_state.last_error = None

# =============================================================================
# Agent Initialization
# =============================================================================

@st.cache_resource(show_spinner=False)
def get_agent_executor_cached():
    """Cache the agent executor to avoid reinitializing."""
    if create_agent is None:
        raise RuntimeError(f"Agent import failed: {IMPORT_ERROR}")
    return create_agent()

def ensure_agent_ready():
    """Ensure agent is initialized and ready."""
    if st.session_state.agent_ready and st.session_state.agent_executor:
        return st.session_state.agent_executor
    
    agent_exec = get_agent_executor_cached()
    st.session_state.agent_executor = agent_exec
    st.session_state.agent_ready = True
    return agent_exec

# =============================================================================
# UI Components
# =============================================================================

def render_header():
    """Render the app header."""
    st.markdown("""
        <div class="header-container">
            <h1 class="main-title">📄 Resume Match Evaluator</h1>
            <p class="subtitle">AI-powered analysis to optimize your resume for any job description</p>
        </div>
    """, unsafe_allow_html=True)

def render_score_card(score: float):
    """Render the overall match score card."""
    color = "#10b981" if score >= 70 else "#f59e0b" if score >= 50 else "#ef4444"
    st.markdown(f"""
        <div class="score-card">
            <div class="score-number" style="color: {color}">{int(score)}</div>
            <div class="score-label">Overall Match Score</div>
        </div>
    """, unsafe_allow_html=True)

def render_skill_section(title: str, skills: list, is_matched: bool = True):
    """Render a section of skill tags."""
    if not skills:
        return
    
    st.markdown(f"### {title}")
    skill_class = "skill-matched" if is_matched else "skill-missing"
    
    skills_html = "".join([
        f'<span class="skill-tag {skill_class}">{skill}</span>'
        for skill in skills
    ])
    st.markdown(f'<div style="margin: 1rem 0;">{skills_html}</div>', unsafe_allow_html=True)

def render_progress_bar(label: str, value: float, max_value: float = 100):
    """Render a progress bar."""
    percentage = (value / max_value) * 100
    st.markdown(f"""
        <div style="margin: 1rem 0;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                <span style="font-weight: 600;">{label}</span>
                <span style="color: #667eea; font-weight: 600;">{value:.1f}/{max_value}</span>
            </div>
            <div class="progress-container">
                <div class="progress-bar" style="width: {percentage}%;">
                    {percentage:.1f}%
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_suggestions(suggestions: list):
    """Render improvement suggestions."""
    if not suggestions:
        return
    
    st.markdown("### 💡 Improvement Suggestions")
    
    for suggestion in suggestions:
        priority = suggestion.get('priority', 'Medium')
        category = suggestion.get('category', 'General')
        text = suggestion.get('suggestion', '')
        
        priority_class = f"suggestion-priority-{priority.lower()}"
        
        st.markdown(f"""
            <div class="suggestion-card {priority_class}">
                <div class="suggestion-category">{category}</div>
                <p style="margin: 0; line-height: 1.6;">{text}</p>
                <span class="status-badge status-{'error' if priority == 'High' else 'warning'}">{priority} Priority</span>
            </div>
        """, unsafe_allow_html=True)

# =============================================================================
# Main App
# =============================================================================

def main():
    render_header()
    
    # Initialize agent
    if not st.session_state.agent_ready:
        with st.spinner("🚀 Initializing AI agent..."):
            try:
                ensure_agent_ready()
                st.success("✅ Agent ready!")
            except Exception as e:
                st.error(f"❌ Failed to initialize agent: {str(e)}")
                st.stop()
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📋 Analysis", "💬 Chat Assistant", "ℹ️ About"])
    
    with tab1:
        st.markdown("### Enter Your Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("**Resume**")
            resume_text = st.text_area(
                "Paste your resume text here",
                height=300,
                placeholder="Copy and paste your complete resume text here...",
                label_visibility="collapsed"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("**Job Description**")
            job_desc = st.text_area(
                "Paste job description here",
                height=300,
                placeholder="Copy and paste the job description you're targeting...",
                label_visibility="collapsed"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
        
        with col_btn1:
            analyze_btn = st.button("🔍 Analyze Match", use_container_width=True)
        
        with col_btn2:
            clear_btn = st.button("🗑️ Clear Results", use_container_width=True)
        
        if clear_btn:
            st.session_state.analysis_results = None
            st.rerun()
        
        if analyze_btn:
            if not resume_text or not job_desc:
                st.warning("⚠️ Please provide both resume and job description!")
            else:
                with st.spinner("🤖 AI is analyzing your resume match..."):
                    try:
                        agent_exec = st.session_state.agent_executor or ensure_agent_ready()
                        
                        # Create analysis prompt
                        prompt = f"""Analyze this resume against the job description and provide:
1. Skills match analysis
2. Overall match score
3. Improvement suggestions

Resume:
{resume_text}

Job Description:
{job_desc}

Please use all available tools to provide a comprehensive analysis."""
                        
                        response = agent_chat(prompt, agent_exec)
                        
                        # Store results
                        st.session_state.analysis_results = {
                            "response": response,
                            "resume": resume_text,
                            "job_desc": job_desc,
                            "timestamp": time.time()
                        }
                        
                        st.success("✅ Analysis complete!")
                        
                    except Exception as e:
                        st.error(f"❌ Analysis failed: {str(e)}")
                        st.session_state.last_error = traceback.format_exc()
        
        # Display results
        if st.session_state.analysis_results:
            st.markdown("---")
            st.markdown("## 📊 Analysis Results")
            
            results = st.session_state.analysis_results
            response = results.get("response", "")
            
            # Try to extract structured data from response
            try:
                # Display the main response
                st.markdown('<div class="chat-message">', unsafe_allow_html=True)
                st.markdown(response)
                st.markdown('</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.markdown('<div class="chat-message">', unsafe_allow_html=True)
                st.markdown(response)
                st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown("### 💬 Chat with Resume Assistant")
        st.markdown('<div class="info-box">Ask follow-up questions about your resume, get career advice, or request specific improvements.</div>', unsafe_allow_html=True)
        
        # Display chat history
        for msg in st.session_state.messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "user":
                st.markdown(f"""
                    <div class="chat-message" style="border-left-color: #667eea;">
                        <strong>You:</strong><br>{content}
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class="chat-message" style="border-left-color: #10b981;">
                        <strong>AI Assistant:</strong><br>{content}
                    </div>
                """, unsafe_allow_html=True)
        
        # Chat input
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_area(
                "Your question",
                height=100,
                placeholder="E.g., 'How can I improve my technical skills section?' or 'What certifications should I add?'"
            )
            submit = st.form_submit_button("Send 📤", use_container_width=True)
        
        if submit and user_input:
            # Add user message
            st.session_state.messages.append({
                "role": "user",
                "content": user_input,
                "timestamp": time.time()
            })
            
            # Get AI response
            with st.spinner("🤖 Thinking..."):
                try:
                    agent_exec = st.session_state.agent_executor or ensure_agent_ready()
                    response = agent_chat(user_input, agent_exec)
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "timestamp": time.time()
                    })
                    
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    with tab3:
        st.markdown("### About This Tool")
        
        st.markdown("""
        <div class="card">
        <h4>🎯 What This Tool Does</h4>
        <p>The Resume Match Evaluator uses advanced AI to analyze how well your resume aligns with a specific job description. It provides:</p>
        <ul>
            <li><strong>Skills Analysis:</strong> Identifies matched and missing skills</li>
            <li><strong>Match Scoring:</strong> Quantitative assessment across multiple dimensions</li>
            <li><strong>Actionable Suggestions:</strong> Specific recommendations to improve your resume</li>
            <li><strong>Interactive Chat:</strong> Ask follow-up questions and get personalized advice</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="card">
        <h4>🚀 How to Use</h4>
        <ol>
            <li>Paste your complete resume text in the left box</li>
            <li>Paste the target job description in the right box</li>
            <li>Click "Analyze Match" to get your results</li>
            <li>Review the detailed analysis and suggestions</li>
            <li>Use the Chat tab for follow-up questions</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="card">
        <h4>⚙️ Powered By</h4>
        <ul>
            <li><strong>Groq LLM:</strong> Fast, powerful language model</li>
            <li><strong>LangChain:</strong> Agent framework with tool calling</li>
            <li><strong>Tavily Search:</strong> Real-time job market research</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
        <strong>💡 Pro Tip:</strong> For best results, include your complete resume with all sections (summary, experience, education, skills) and paste the full job description including requirements and qualifications.
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()