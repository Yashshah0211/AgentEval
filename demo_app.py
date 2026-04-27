import streamlit as st
from datetime import datetime
import time
import re
from agent_loop import agent_streamlit_response
from evaluator_agent import evaluate_response

st.set_page_config(page_title="AgentEval: Autonomous Reasoning Agent", page_icon="🤖", layout="centered")
st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Montserrat:wght@700&family=Fira+Mono:wght@500&display=swap" rel="stylesheet">
    <style>
        body {background:#f4f7f6;}
        .stApp {background:#f4f7f6;}
        .agenteval-title {
            font-family:'Montserrat',sans-serif;
            font-size:2.8rem;
            color:#1e293b;
            font-weight:700;
            letter-spacing: 1px;
            margin-bottom: 0.25em;
        }
        .agenteval-subtitle {
            color:#475569;
            font-size:1.2rem;
            font-family:'Inter',sans-serif;
            letter-spacing:0.5px;
        }
        .agenteval-desc {
            color:#334155;
            font-size:1.07rem;
            margin-bottom:2em;
            font-family:'Inter',sans-serif;
            background: #ffffff;
            padding: 1.5em;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            border-left: 5px solid #3b82f6;
        }
        .bubble-user {
            background:#ffffff;
            color:#1e293b;
            border-radius:18px 18px 4px 18px;
            padding:1em 1.4em;
            margin-bottom:0.6em;
            margin-left:30px;
            font-family:'Inter',sans-serif;
            font-size:1.05rem;
            font-weight:500;
            box-shadow: 0 2px 4px rgba(0,0,0,0.04);
            border: 1px solid #e2e8f0;
        }
        .bubble-agent {
            background:#eff6ff;
            color:#1e293b;
            border-radius:18px 18px 18px 4px;
            padding:1em 1.4em;
            margin-bottom:0.6em;
            margin-right:30px;
            font-family:'Inter',sans-serif;
            font-size:1.05rem;
            font-weight:500;
            box-shadow: 0 2px 4px rgba(0,0,0,0.04);
            border: 1px solid #bfdbfe;
        }
        .bubble-user-new {
            background:#ffffff;
            color:#1e293b;
            border-radius:18px 18px 4px 18px;
            padding:1em 1.4em;
            margin-bottom:0.6em;
            margin-left:30px;
            font-family:'Inter',sans-serif;
            font-size:1.05rem;
            font-weight:600;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            border: 2px solid #cbd5e1;
        }
        .bubble-agent-new {
            background:#eff6ff;
            color:#1e293b;
            border-radius:18px 18px 18px 4px;
            padding:1em 1.4em;
            margin-bottom:0.6em;
            margin-right:30px;
            font-family:'Inter',sans-serif;
            font-size:1.05rem;
            font-weight:600;
            box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
            border: 2px solid #93c5fd;
        }
        .user-label {
            color:#64748b;
            font-weight:700;
            padding-right:0.5em;
            font-family:'Montserrat',sans-serif;
            font-size:0.9em;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }
        .agent-label {
            color:#2563eb;
            font-weight:700;
            padding-right:0.5em;
            font-family:'Montserrat',sans-serif;
            font-size:0.9em;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }
        .timestamp {
            color:#94a3b8;
            font-size:0.85em;
            padding-left:0.7em;
            font-family:'Fira Mono',monospace;
        }
        .category-label {
            color:#d97706;
            font-size:0.9em;
            font-family:'Inter',sans-serif;
            font-weight:600;
            background: #fef3c7;
            padding: 2px 8px;
            border-radius: 12px;
        }
        .tool-label {
            color:#0284c7;
            font-size:0.9em;
            font-family:'Inter',sans-serif;
            font-weight:600;
            background: #e0f2fe;
            padding: 2px 8px;
            border-radius: 12px;
        }
        .time-label {
            color:#059669;
            font-size:0.9em;
            font-family:'Fira Mono',monospace;
            font-weight:600;
            background: #d1fae5;
            padding: 2px 8px;
            border-radius: 12px;
        }
        .input-area textarea {
            background:#ffffff;
            color:#1e293b;
            border-radius:12px;
            font-family:'Inter',sans-serif;
            font-size:1.11em;
            border: 1px solid #cbd5e1;
        }
        .stButton > button {
            background:#3b82f6;
            color:#ffffff;
            font-weight:700;
            border-radius:12px;
            font-family:'Montserrat',sans-serif;
            font-size:1.08em;
            letter-spacing: 0.5px;
            border: none;
            transition: background 0.2s;
        }
        .stButton > button:hover {
            background:#2563eb;
            color:#ffffff;
        }
        .spinner {color:#3b82f6;font-size:1.2em;}
        /* Make markdown code blocks use Fira Mono */
        .element-container pre, .element-container code, code {
            font-family: 'Fira Mono', 'Fira Code', 'Menlo', 'Consolas', monospace !important;
            font-size: 0.95em !important;
            background: #f1f5f9 !important;
            color: #334155 !important;
            border-radius: 6px !important;
            padding: 0.2em 0.5em !important;
            border: 1px solid #e2e8f0 !important;
        }
        .eval-metrics {
            background: #ffffff;
            border-left: 5px solid #3b82f6;
            border-radius: 12px;
            padding: 1.5em;
            margin-top: 1em;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.025);
            font-family: 'Inter', sans-serif;
            border-top: 1px solid #f1f5f9;
            border-right: 1px solid #f1f5f9;
            border-bottom: 1px solid #f1f5f9;
        }
        .eval-header {
            font-size: 1.2em;
            margin-bottom: 1em;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 0.5em;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .eval-metric-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.8em;
            background: #f8fafc;
            padding: 0.8em 1.2em;
            border-radius: 8px;
            transition: transform 0.2s ease, box-shadow 0.2s;
            border: 1px solid #e2e8f0;
        }
        .eval-metric-row:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        }
        .eval-label {
            color: #334155;
            font-weight: 600;
            display: flex;
            flex-direction: column;
            min-width: 160px;
        }
        .eval-label-desc {
            font-size: 0.75em;
            color: #64748b;
            font-weight: 400;
            margin-top: 2px;
        }
        .eval-bar-bg {
            flex-grow: 1;
            height: 10px;
            background: #e2e8f0;
            border-radius: 5px;
            margin: 0 20px;
            overflow: hidden;
        }
        .eval-bar-fill {
            height: 100%;
            border-radius: 5px;
            transition: width 1s ease-in-out;
        }
        .eval-value {
            color: #0f172a;
            font-weight: 700;
            min-width: 50px;
            text-align: right;
            font-family: 'Fira Mono', monospace;
        }
        .eval-suggestion {
            background: #fffbeb;
            color: #b45309;
            margin-top: 1.2em;
            padding: 1em 1.2em;
            border-radius: 8px;
            border-left: 4px solid #f59e0b;
            font-style: italic;
            font-size: 0.95em;
        }
        .eval-score {
            display: inline-block;
            background: #f1f5f9;
            border-radius: 6px;
            padding: 0.4em 0.8em;
            font-weight: 700;
            font-size: 0.9em;
            border: 1px solid #e2e8f0;
        }
        .eval-excellent {
            color: #15803d;
            border-left: 3px solid #22c55e;
            background: #f0fdf4;
        }
        .eval-good {
            color: #0369a1;
            border-left: 3px solid #38bdf8;
            background: #f0f9ff;
        }
        .eval-fair {
            color: #b45309;
            border-left: 3px solid #fbbf24;
            background: #fffbeb;
        }
        .eval-poor {
            color: #be123c;
            border-left: 3px solid #fb7185;
            background: #fff1f2;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="agenteval-title">⚡🧠 AgentEval: Autonomous Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="agenteval-subtitle">Evaluate and interact with real-time, real-world data reasoning.</div>', unsafe_allow_html=True)
st.markdown("""
    <div class="agenteval-desc">
    <b>AgentEval</b> extends autonomous capabilities into a premium light-theme dashboard.<br>
    It answers questions on stocks, time/date, weather, sports, politics, and more, while self-evaluating its responses for <i>Relevance</i>, <i>Completeness</i>, and <i>Factuality</i>.
    </div>
""", unsafe_allow_html=True)

st.write("")

def format_weather_forecast(text: str) -> str:
    """
    Format a weather forecast string for nice display.
    """
    first_period = text.find(".")
    summary = text
    forecast = ""
    if first_period != -1:
        summary = text[:first_period+1]
        forecast = text[first_period+1:]
    forecast_lines = []
    for match in re.finditer(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}): ([^,]+), ([\d\.]+°C)", forecast):
        dt, desc, temp = match.groups()
        forecast_lines.append(f"- `{dt}`: {desc}, **{temp}**")
    if forecast_lines:
        return f"{summary}\n\n**Forecast:**\n" + "\n".join(forecast_lines)
    neat = re.sub(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}):", r"\n- `\1`:", text)
    return neat

def get_quality_color_class(rating: str) -> str:
    """Get CSS class based on quality rating."""
    rating_lower = rating.lower()
    if rating_lower == "excellent":
        return "eval-excellent"
    elif rating_lower == "good":
        return "eval-good"
    elif rating_lower == "fair":
        return "eval-fair"
    else:
        return "eval-poor"

def format_evaluation_metrics_html(evaluation: dict) -> str:
    """
    Format evaluation metrics as HTML for Streamlit display.
    """
    rating = evaluation.get('quality_rating', 'Unknown')
    score = evaluation.get('overall_score', 0)
    relevance = evaluation['relevance']['relevance_score']
    completeness = evaluation['completeness']['completeness_score']
    confidence = evaluation['factuality']['confidence_level'].upper()
    suggestions = evaluation.get('suggestions', [])
    
    color_class = get_quality_color_class(rating)
    
    # Map confidence to a percentage for the bar
    conf_percent = 100 if confidence == 'HIGH' else (60 if confidence == 'MEDIUM' else 20)
    
    html = f"""<div class="eval-metrics">
<div class="eval-header">
<span style="font-weight: 700; color: #1e293b;">📊 Evaluation Results</span>
<div class="eval-score {color_class}">Overall: {rating} ({score}/100)</div>
</div>
<div class="eval-metric-row">
<div class="eval-label">
🎯 Relevance
<span class="eval-label-desc">Does it answer the core question?</span>
</div>
<div class="eval-bar-bg">
<div class="eval-bar-fill" style="width: {relevance}%; background: #ec4899;"></div>
</div>
<span class="eval-value">{relevance}/100</span>
</div>
<div class="eval-metric-row">
<div class="eval-label">
✅ Completeness
<span class="eval-label-desc">Is all requested info provided?</span>
</div>
<div class="eval-bar-bg">
<div class="eval-bar-fill" style="width: {completeness}%; background: #0ea5e9;"></div>
</div>
<span class="eval-value">{completeness}/100</span>
</div>
<div class="eval-metric-row">
<div class="eval-label">
🔍 Factuality
<span class="eval-label-desc">Confidence in specific details</span>
</div>
<div class="eval-bar-bg">
<div class="eval-bar-fill" style="width: {conf_percent}%; background: #f59e0b;"></div>
</div>
<span class="eval-value">{confidence}</span>
</div>
"""
    
    # Add first suggestion if available
    if suggestions and suggestions[0] != "Response meets quality standards.":
        html += f"""<div class="eval-suggestion">
💡 <b>Suggestion:</b> {suggestions[0]}
</div>"""
    
    html += "</div>"
    return html


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display chat statistics
def get_chat_stats():
    """Calculate statistics from chat history."""
    agent_messages = [msg for msg in st.session_state.chat_history if msg["role"] == "agent" and msg.get("evaluation")]
    if not agent_messages:
        return None
    
    scores = [msg["evaluation"]["overall_score"] for msg in agent_messages]
    avg_score = sum(scores) / len(scores) if scores else 0
    ratings = [msg["evaluation"]["quality_rating"] for msg in agent_messages]
    excellent_count = sum(1 for r in ratings if r == "Excellent")
    good_count = sum(1 for r in ratings if r == "Good")
    
    return {
        "total_responses": len(agent_messages),
        "avg_score": avg_score,
        "excellent": excellent_count,
        "good": good_count
    }

# Show stats if chat has responses
stats = get_chat_stats()
if stats and stats["total_responses"] > 0:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Responses", stats["total_responses"])
    with col2:
        st.metric("Avg Score", f"{stats['avg_score']:.1f}/100")
    with col3:
        st.metric("Excellent", stats["excellent"])
    with col4:
        st.metric("Good", stats["good"])

with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input(
        "Type your question here:", key="user_input",
        placeholder="Ask about weather, sports, politics, general knowledge, etc."
    )
    submit = st.form_submit_button("Ask")

if submit and user_input:
    start_time = time.time()
    answer, category, tool = agent_streamlit_response(user_input)
    elapsed = time.time() - start_time
    timestamp = datetime.now().strftime("%H:%M")
    
    # Evaluate the response
    try:
        evaluation = evaluate_response(user_input, answer, tool_used=tool)
    except Exception as e:
        # Fallback if evaluation fails (e.g., Ollama not running)
        evaluation = {
            'overall_score': 0,
            'quality_rating': 'Unknown',
            'relevance': {'relevance_score': 0, 'is_relevant': False, 'explanation': 'Evaluation unavailable'},
            'completeness': {'completeness_score': 0, 'is_complete': False, 'missing_info': 'N/A'},
            'factuality': {'has_specifics': False, 'has_qualifiers': False, 'confidence_level': 'low'},
            'suggestions': [f'Evaluation unavailable: {str(e)}']
        }
    
    # Insert new messages at the top (index 0) for newest-first chat order
    st.session_state.chat_history.insert(0, {
        "role": "agent", "text": answer, "category": category, "tool": tool, 
        "time": timestamp, "elapsed": elapsed, "evaluation": evaluation
    })
    st.session_state.chat_history.insert(0, {
        "role": "user", "text": user_input, "category": category, "time": timestamp
    })

# Display chat history, newest first (top), with nice separator and green time, highlight newest
for idx, msg in enumerate(st.session_state.chat_history):
    is_new = idx == 0 or idx == 1  # highlight the topmost user+agent pair
    bubble_class = "bubble-agent" if msg["role"] == "agent" else "bubble-user"
    if is_new:
        bubble_class += "-new"
    field_html = f'<span class="category-label">Field: {msg.get("category", "Unknown")}</span>'
    tool_html = f'<span class="tool-label">Tool: {msg.get("tool", "Unknown")}</span>' if msg["role"] == "agent" else ""
    time_html = f'<span class="time-label">Time taken: {msg.get("elapsed",0):.2f}s</span>' if msg["role"] == "agent" else ""
    separator = '<span style="color:#888;padding:0 6px;">•</span>'
    meta_html = separator.join(filter(None, [field_html, tool_html, time_html]))
    if msg["role"] == "user":
        st.markdown(
            f'<div class="{bubble_class}"><span class="user-label">You:</span>{msg["text"]}'
            f'<span class="timestamp">{msg["time"]}</span><br>{field_html}</div>',
            unsafe_allow_html=True,
        )
    else:
        agent_text = msg["text"]
        if msg.get("tool", "").lower() == "weather":
            agent_text = format_weather_forecast(agent_text)
        st.markdown(
            f'<div class="{bubble_class}"><span class="agent-label">🤖 Agent:</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'{agent_text}\n\n{meta_html}',
            unsafe_allow_html=True,
        )
        
        # Display evaluation metrics if available
        if msg.get("evaluation"):
            eval_html = format_evaluation_metrics_html(msg["evaluation"])
            st.markdown(eval_html, unsafe_allow_html=True)

if st.button("🗑️ New Chat"):
    st.session_state.chat_history = []