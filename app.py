import streamlit as st
import groq
import json
import time
import hashlib
import uuid
import re
from datetime import datetime, timedelta
from collections import defaultdict, deque
from typing import Optional
import random

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NexusAI · Middleware Dashboard",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:ital,wght@0,300;0,400;0,600;1,400&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem; }
.stApp { background: #03030a; }
.main { background: #03030a; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #06060f;
    border-right: 1px solid rgba(0,255,163,0.1);
}
[data-testid="stSidebar"] * { color: #a0aec0 !important; }
[data-testid="stSidebar"] .stTextInput input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(0,255,163,0.2) !important;
    color: #e2e8f0 !important;
    border-radius: 6px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.8rem !important;
}
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(0,255,163,0.2) !important;
    color: #e2e8f0 !important;
}

/* Header */
.nexus-header {
    display: flex;
    align-items: baseline;
    gap: 1rem;
    padding: 1rem 0;
    border-bottom: 1px solid rgba(0,255,163,0.15);
    margin-bottom: 1.5rem;
}
.nexus-logo {
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    font-size: 1.8rem;
    color: #00ffa3;
    letter-spacing: -0.03em;
}
.nexus-logo span { color: #7c3aed; }
.nexus-version {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    color: rgba(0,255,163,0.4);
    letter-spacing: 0.15em;
    border: 1px solid rgba(0,255,163,0.2);
    padding: 0.15rem 0.5rem;
    border-radius: 3px;
}
.nexus-status {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    color: #00ffa3;
    letter-spacing: 0.1em;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.status-dot {
    width: 6px; height: 6px;
    background: #00ffa3;
    border-radius: 50%;
    animation: blink 2s infinite;
}
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.2; }
}

/* Metric cards */
.metric-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.75rem; margin-bottom: 1.5rem; }
.metric-card {
    background: rgba(0,255,163,0.03);
    border: 1px solid rgba(0,255,163,0.12);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #00ffa3, transparent);
}
.metric-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.8rem;
    font-weight: 600;
    color: #00ffa3;
    line-height: 1;
}
.metric-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.62rem;
    color: rgba(160,174,192,0.6);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-top: 0.3rem;
}

/* Model status grid */
.model-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.75rem; }
.model-card {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 10px;
    padding: 1rem;
}
.model-name {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    color: #e2e8f0;
    font-weight: 600;
}
.model-status-ok { color: #4ade80; }
.model-status-warn { color: #fbbf24; }
.model-status-err { color: #f87171; }
.model-bar { height: 3px; background: rgba(255,255,255,0.08); border-radius: 2px; margin-top: 0.75rem; overflow: hidden; }
.model-bar-fill { height: 100%; background: #00ffa3; border-radius: 2px; transition: width 0.5s ease; }

/* Request log */
.log-container {
    background: rgba(0,0,0,0.5);
    border: 1px solid rgba(0,255,163,0.1);
    border-radius: 10px;
    padding: 1rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    max-height: 280px;
    overflow-y: auto;
}
.log-line { padding: 0.25rem 0; border-bottom: 1px solid rgba(255,255,255,0.04); color: #a0aec0; }
.log-line:last-child { border-bottom: none; }
.log-ts { color: rgba(0,255,163,0.5); }

/* Request panel */
.request-panel {
    background: rgba(0,0,0,0.4);
    border: 1px solid rgba(0,255,163,0.15);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

/* Cost tracker */
.cost-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.5rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    font-size: 0.82rem;
}
.cost-row:last-child { border-bottom: none; }
.cost-model { font-family: 'IBM Plex Mono', monospace; color: #a0aec0; font-size: 0.75rem; }
.cost-amount { font-family: 'IBM Plex Mono', monospace; color: #fbbf24; font-weight: 600; }

/* Response display */
.response-box {
    background: rgba(0,0,0,0.6);
    border: 1px solid rgba(0,255,163,0.2);
    border-radius: 10px;
    padding: 1.25rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.82rem;
    color: #e2e8f0;
    line-height: 1.7;
    min-height: 100px;
    max-height: 400px;
    overflow-y: auto;
}
.response-meta {
    display: flex;
    gap: 1.5rem;
    margin-bottom: 0.75rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid rgba(0,255,163,0.1);
}
.resp-badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    padding: 0.2rem 0.6rem;
    border-radius: 4px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.badge-ok { background: rgba(74,222,128,0.1); color: #4ade80; border: 1px solid rgba(74,222,128,0.3); }
.badge-fallback { background: rgba(251,191,36,0.1); color: #fbbf24; border: 1px solid rgba(251,191,36,0.3); }
.badge-cache { background: rgba(192,132,252,0.1); color: #c084fc; border: 1px solid rgba(192,132,252,0.3); }
.badge-err { background: rgba(248,113,113,0.1); color: #f87171; border: 1px solid rgba(248,113,113,0.3); }

/* Section headers */
.section-header {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    color: rgba(0,255,163,0.5);
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.section-header::after {
    content: '';
    flex: 1;
    height: 1px;
    background: rgba(0,255,163,0.1);
}

/* Buttons */
.stButton > button {
    background: rgba(0,255,163,0.08) !important;
    color: #00ffa3 !important;
    border: 1px solid rgba(0,255,163,0.3) !important;
    border-radius: 8px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: rgba(0,255,163,0.15) !important;
    border-color: #00ffa3 !important;
    box-shadow: 0 0 15px rgba(0,255,163,0.15) !important;
}

/* Text areas & inputs */
.stTextArea textarea, .stTextInput input {
    background: rgba(0,0,0,0.5) !important;
    border: 1px solid rgba(0,255,163,0.2) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.82rem !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #00ffa3 !important;
    box-shadow: 0 0 0 2px rgba(0,255,163,0.1) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: transparent;
    border-bottom: 1px solid rgba(0,255,163,0.1);
    gap: 0;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
    color: rgba(160,174,192,0.6) !important;
    letter-spacing: 0.1em !important;
    padding: 0.6rem 1.2rem !important;
    border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #00ffa3 !important;
    border-bottom-color: #00ffa3 !important;
    background: rgba(0,255,163,0.05) !important;
}

label {
    color: rgba(160,174,192,0.8) !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.05em;
}

::-webkit-scrollbar { width: 3px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(0,255,163,0.3); border-radius: 2px; }

hr { border-color: rgba(0,255,163,0.1) !important; }
</style>
""", unsafe_allow_html=True)

# ─── Middleware Engine ────────────────────────────────────────────────────────

GROQ_MODELS = {
    "llama-3.3-70b-versatile": {"label": "Llama 3.3 70B", "priority": 1, "cost_per_1k": 0.00059, "ctx": 131072},
    "llama-3.1-8b-instant":    {"label": "Llama 3.1 8B",  "priority": 2, "cost_per_1k": 0.00005, "ctx": 131072},
    "mixtral-8x7b-32768":      {"label": "Mixtral 8x7B",  "priority": 3, "cost_per_1k": 0.00024, "ctx": 32768},
    "gemma2-9b-it":            {"label": "Gemma2 9B",     "priority": 4, "cost_per_1k": 0.00020, "ctx": 8192},
}

ROUTING_STRATEGIES = {
    "Intelligent (Auto)": "auto",
    "Always Primary": "primary",
    "Load Balance (Random)": "random",
    "Cheapest First": "cheapest",
    "Fastest First": "fastest",
}

def init_middleware_state():
    defaults = {
        "request_log": deque(maxlen=100),
        "total_requests": 0,
        "successful_requests": 0,
        "fallback_count": 0,
        "cache_hits": 0,
        "total_tokens": 0,
        "total_cost_usd": 0.0,
        "cost_by_model": defaultdict(float),
        "tokens_by_model": defaultdict(int),
        "request_cache": {},
        "rate_limit_tracker": defaultdict(list),
        "batch_queue": [],
        "model_health": {m: {"status": "ok", "requests": 0, "errors": 0} for m in GROQ_MODELS},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_middleware_state()

def add_log(level: str, message: str):
    ts = datetime.now().strftime("%H:%M:%S.%f")[:12]
    st.session_state.request_log.appendleft({
        "ts": ts, "level": level, "message": message
    })

def check_rate_limit(api_key: str, limit: int, window_seconds: int) -> bool:
    now = time.time()
    key = hashlib.md5(api_key.encode()).hexdigest()[:8]
    tracker = st.session_state.rate_limit_tracker[key]
    tracker[:] = [t for t in tracker if now - t < window_seconds]
    if len(tracker) >= limit:
        return False
    tracker.append(now)
    return True

def get_cache_key(prompt: str, model: str, temperature: float) -> str:
    data = f"{prompt.strip()}|{model}|{temperature:.2f}"
    return hashlib.sha256(data.encode()).hexdigest()

def select_model(strategy: str, preferred: str) -> list[str]:
    models = list(GROQ_MODELS.keys())
    if strategy == "primary":
        fallbacks = [m for m in models if m != preferred]
        return [preferred] + fallbacks
    elif strategy == "cheapest":
        return sorted(models, key=lambda m: GROQ_MODELS[m]["cost_per_1k"])
    elif strategy == "fastest":
        return sorted(models, key=lambda m: GROQ_MODELS[m]["cost_per_1k"])
    elif strategy == "random":
        order = models[:]
        random.shuffle(order)
        return order
    else:  # auto
        others = sorted(
            [m for m in models if m != preferred],
            key=lambda m: GROQ_MODELS[m]["priority"],
        )
        return [preferred] + others

def call_groq_with_fallback(
    client, prompt: str, system: str, model_chain: list[str],
    temperature: float, max_tokens: int, enable_cache: bool,
) -> dict:
    request_id = str(uuid.uuid4())[:8].upper()

    if enable_cache:
        cache_key = get_cache_key(prompt, model_chain[0], temperature)
        if cache_key in st.session_state.request_cache:
            st.session_state.cache_hits += 1
            cached = st.session_state.request_cache[cache_key]
            add_log("CACHE", f"[{request_id}] HIT -> serving cached response ({cached['model']})")
            return {**cached, "from_cache": True, "request_id": request_id}

    for i, model_id in enumerate(model_chain):
        is_fallback = i > 0
        label = GROQ_MODELS[model_id]["label"]
        try:
            if is_fallback:
                add_log("WARN", f"[{request_id}] Falling back to {label}")
                st.session_state.fallback_count += 1

            add_log("INFO", f"[{request_id}] -> {label} (T={temperature})")
            start = time.time()

            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            response = client.chat.completions.create(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            elapsed = time.time() - start
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            cost = (tokens_used / 1000) * GROQ_MODELS[model_id]["cost_per_1k"]

            st.session_state.total_tokens += tokens_used
            st.session_state.total_cost_usd += cost
            st.session_state.cost_by_model[label] += cost
            st.session_state.tokens_by_model[label] += tokens_used
            st.session_state.successful_requests += 1
            st.session_state.model_health[model_id]["requests"] += 1

            result = {
                "content": content,
                "model": label,
                "model_id": model_id,
                "tokens": tokens_used,
                "cost_usd": cost,
                "latency": round(elapsed, 3),
                "is_fallback": is_fallback,
                "from_cache": False,
                "request_id": request_id,
            }

            if enable_cache:
                st.session_state.request_cache[cache_key] = result

            add_log("OK", f"[{request_id}] {label} - {tokens_used} tokens - ${cost:.6f} - {elapsed:.2f}s")
            return result

        except Exception as e:
            err_str = str(e)[:80]
            st.session_state.model_health[model_id]["errors"] += 1
            add_log("ERR", f"[{request_id}] {label}: {err_str}")
            if i == len(model_chain) - 1:
                add_log("ERR", f"[{request_id}] All models exhausted - request failed")
                return {"error": str(e), "request_id": request_id}

    return {"error": "No models available", "request_id": request_id}

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## NexusAI Config")
    st.divider()

    st.markdown("#### Routing")
    routing_name = st.selectbox("Strategy", list(ROUTING_STRATEGIES.keys()), label_visibility="collapsed")
    routing_strategy = ROUTING_STRATEGIES[routing_name]

    primary_model = st.selectbox(
        "Primary Model",
        list(GROQ_MODELS.keys()),
        format_func=lambda m: GROQ_MODELS[m]["label"],
    )

    st.divider()
    st.markdown("#### Rate Limiting")
    rate_limit = st.slider("Requests / minute", 5, 100, 30)
    st.markdown(f'<div style="font-family:IBM Plex Mono,monospace; font-size:0.72rem; color:#a0aec0;">Window: 60s - Limit: {rate_limit} req</div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("#### Request Settings")
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.05)
    max_tokens = st.slider("Max Tokens", 128, 4096, 1024, 128)
    enable_cache = st.toggle("Response Cache", value=True)
    enable_logging = st.toggle("Prompt Logging", value=True)

    st.divider()
    if st.button("Reset Metrics", use_container_width=True):
        for key in ["total_requests", "successful_requests", "fallback_count",
                    "cache_hits", "total_tokens", "total_cost_usd"]:
            st.session_state[key] = 0 if isinstance(st.session_state[key], (int, float)) else st.session_state[key].__class__()
        st.session_state.request_log = deque(maxlen=100)
        st.session_state.request_cache = {}
        st.session_state.cost_by_model = defaultdict(float)
        st.session_state.tokens_by_model = defaultdict(int)
        st.rerun()

# ─── Header ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="nexus-header">
    <div class="nexus-logo">Nexus<span>AI</span></div>
    <div class="nexus-version">v1.0.0</div>
    <div style="flex:1"></div>
    <div class="nexus-status">
        <div class="status-dot"></div>
        MIDDLEWARE ACTIVE - GROQ BACKEND
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Metrics Bar ─────────────────────────────────────────────────────────────
total = st.session_state.total_requests
success = st.session_state.successful_requests
sr = f"{(success/total*100):.1f}%" if total > 0 else "-"
cache_rate = f"{(st.session_state.cache_hits/total*100):.1f}%" if total > 0 else "-"

st.markdown(f"""
<div class="metric-grid">
    <div class="metric-card">
        <div class="metric-value">{total}</div>
        <div class="metric-label">Total Requests</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{sr}</div>
        <div class="metric-label">Success Rate</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{cache_rate}</div>
        <div class="metric-label">Cache Hit Rate</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">${st.session_state.total_cost_usd:.4f}</div>
        <div class="metric-label">Total Cost (USD)</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "REQUEST GATEWAY",
    "ANALYTICS",
    "MODEL HEALTH",
    "REQUEST LOG",
])

# ── TAB 1: Request Gateway ────────────────────────────────────────────────────
with tab1:
    col_req, col_res = st.columns([1, 1], gap="large")

    with col_req:
        st.markdown('<div class="section-header">API AUTHENTICATION</div>', unsafe_allow_html=True)
        api_key = st.text_input("Groq API Key", type="password", placeholder="Enter gsk_...", label_visibility="collapsed")
        
        if api_key:
            try:
                client = groq.Groq(api_key=api_key)
                st.markdown('<div style="color:#4ade80; font-family:\'IBM Plex Mono\',monospace; font-size:0.75rem; margin:-0.5rem 0 1rem 0;">CONNECTED</div>', unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f'<div style="color:#f87171; font-family:\'IBM Plex Mono\',monospace; font-size:0.75rem; margin:-0.5rem 0 1rem 0;">INIT ERROR: {e}</div>', unsafe_allow_html=True)
                client = None
        else:
            client = None

        st.markdown('<div class="section-header">SEND REQUEST</div>', unsafe_allow_html=True)
        st.markdown('<div class="request-panel">', unsafe_allow_html=True)

        system_prompt = st.text_area(
            "System Prompt (optional)",
            placeholder="You are a helpful assistant...",
            height=80,
            label_visibility="collapsed",
        )
        user_prompt = st.text_area(
            "User Prompt",
            placeholder="Enter your prompt here...",
            height=150,
            label_visibility="collapsed",
        )

        batch_mode = st.toggle("Batch Mode (simulate 3 requests)", value=False)
        send_btn = st.button("ROUTE REQUEST", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if api_key:
            model_chain = select_model(routing_strategy, primary_model)
            chain_labels = " -> ".join(GROQ_MODELS[m]["label"] for m in model_chain[:3])
            st.markdown(f"""
            <div style="font-family:'IBM Plex Mono',monospace; font-size:0.68rem; color:rgba(0,255,163,0.5); margin-top:0.5rem;">
                ROUTE: {chain_labels}{' -> ...' if len(model_chain) > 3 else ''}
            </div>
            """, unsafe_allow_html=True)

    with col_res:
        st.markdown('<div class="section-header">RESPONSE</div>', unsafe_allow_html=True)

        if "last_result" not in st.session_state:
            st.markdown("""
            <div class="response-box" style="color:rgba(160,174,192,0.3); display:flex; align-items:center; justify-content:center;">
                Awaiting request...
            </div>
            """, unsafe_allow_html=True)
        else:
            r = st.session_state.last_result
            if "error" in r:
                st.markdown(f"""
                <div class="response-box">
                    <div class="response-meta">
                        <span class="resp-badge badge-err">ERROR</span>
                        <span style="color:#a0aec0; font-size:0.68rem">REQ-{r.get('request_id','?')}</span>
                    </div>
                    <span style="color:#f87171">{r['error']}</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                status_badge = "badge-cache" if r["from_cache"] else ("badge-fallback" if r["is_fallback"] else "badge-ok")
                status_label = "CACHED" if r["from_cache"] else ("FALLBACK" if r["is_fallback"] else "OK")
                content_safe = r["content"].replace("<", "&lt;").replace(">", "&gt;")
                st.markdown(f"""
                <div class="response-box">
                    <div class="response-meta">
                        <span class="resp-badge {status_badge}">{status_label}</span>
                        <span style="color:#a0aec0; font-size:0.68rem">{r['model']}</span>
                        <span style="color:#a0aec0; font-size:0.68rem">REQ-{r['request_id']}</span>
                    </div>
                    <div>{content_safe}</div>
                </div>
                """, unsafe_allow_html=True)

                if not r["from_cache"]:
                    meta_cols = st.columns(4)
                    meta_cols[0].metric("Tokens", r["tokens"])
                    meta_cols[1].metric("Latency", f"{r['latency']}s")
                    meta_cols[2].metric("Cost", f"${r['cost_usd']:.6f}")
                    meta_cols[3].metric("Model", r["model"].split()[0])

    if send_btn:
        if not client:
            st.error("Enter your Groq API key above")
        elif not user_prompt.strip():
            st.error("Enter a prompt to send")
        else:
            if not check_rate_limit(api_key, rate_limit, 60):
                st.error(f"Rate limit exceeded: {rate_limit} requests/minute. Wait and try again.")
                add_log("WARN", f"Rate limit hit for key ...{api_key[-4:]}")
            else:
                model_chain = select_model(routing_strategy, primary_model)
                prompts = [user_prompt.strip()]
                if batch_mode:
                    prompts = [user_prompt.strip()] * 3
                    add_log("INFO", f"Batch mode: dispatching {len(prompts)} requests")

                st.session_state.total_requests += len(prompts)
                if enable_logging:
                    add_log("INFO", f"Prompt: \"{user_prompt.strip()[:60]}...\"")

                with st.spinner("Routing request..."):
                    result = call_groq_with_fallback(
                        client,
                        prompts[0],
                        system_prompt.strip(),
                        model_chain,
                        temperature,
                        max_tokens,
                        enable_cache,
                    )
                    st.session_state.last_result = result
                    if batch_mode and len(prompts) > 1:
                        for _ in prompts[1:]:
                            st.session_state.total_requests += 1
                            call_groq_with_fallback(client, _, system_prompt.strip(), model_chain, temperature, max_tokens, enable_cache)

                st.rerun()

# ── TAB 2: Analytics ──────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">COST BREAKDOWN BY MODEL</div>', unsafe_allow_html=True)

    if st.session_state.cost_by_model:
        for model_label, cost in sorted(st.session_state.cost_by_model.items(), key=lambda x: x[1], reverse=True):
            tokens = st.session_state.tokens_by_model.get(model_label, 0)
            max_cost = max(st.session_state.cost_by_model.values()) or 1
            pct = int(cost / max_cost * 100)
            st.markdown(f"""
            <div class="cost-row">
                <span class="cost-model">{model_label}</span>
                <div style="flex:1; margin: 0 1rem;">
                    <div style="height:4px; background:rgba(255,255,255,0.06); border-radius:2px; overflow:hidden;">
                        <div style="height:100%; width:{pct}%; background:#00ffa3; border-radius:2px;"></div>
                    </div>
                </div>
                <span style="color:#a0aec0; font-size:0.75rem; font-family:'IBM Plex Mono',monospace;">{tokens:,} tokens</span>
                <span class="cost-amount" style="margin-left:1rem;">${cost:.6f}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown('<div style="color:rgba(160,174,192,0.3); font-family:IBM Plex Mono,monospace; font-size:0.8rem; text-align:center; padding:2rem;">No requests yet</div>', unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="section-header">SESSION SUMMARY</div>', unsafe_allow_html=True)
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total Spend", f"${st.session_state.total_cost_usd:.6f}")
    col_b.metric("Total Tokens", f"{st.session_state.total_tokens:,}")
    avg_cost = st.session_state.total_cost_usd / max(1, st.session_state.successful_requests)
    col_c.metric("Avg Cost/Request", f"${avg_cost:.6f}")

    if st.session_state.request_cache:
        st.divider()
        st.markdown('<div class="section-header">CACHE INSPECTOR</div>', unsafe_allow_html=True)
        cache_keys = list(st.session_state.request_cache.keys())
        st.markdown(f"""
        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.75rem; color:#a0aec0; margin-bottom:0.75rem;">
            {len(cache_keys)} entries cached - Est. savings: ${st.session_state.cache_hits * avg_cost:.6f}
        </div>
        """, unsafe_allow_html=True)
        for k in cache_keys[:5]:
            v = st.session_state.request_cache[k]
            st.markdown(f"""
            <div style="font-family:'IBM Plex Mono',monospace; font-size:0.68rem; padding:0.5rem; background:rgba(0,0,0,0.3); border-radius:6px; margin-bottom:0.35rem; color:#a0aec0;">
                <span style="color:#c084fc">{k[:16]}...</span> -> {v['model']} - {v['tokens']} tokens
            </div>
            """, unsafe_allow_html=True)

# ── TAB 3: Model Health ────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">PROVIDER STATUS</div>', unsafe_allow_html=True)
    cols = st.columns(2, gap="medium")
    for i, (model_id, info) in enumerate(GROQ_MODELS.items()):
        health = st.session_state.model_health[model_id]
        total_calls = health["requests"] + health["errors"]
        err_rate = (health["errors"] / total_calls * 100) if total_calls > 0 else 0
        success_rate = 100 - err_rate

        if err_rate == 0:
            status_str = "HEALTHY"
            status_cls = "model-status-ok"
            indicator = "-"
        elif err_rate < 20:
            status_str = "DEGRADED"
            status_cls = "model-status-warn"
            indicator = "-"
        else:
            status_str = "FAILING"
            status_cls = "model-status-err"
            indicator = "-"

        with cols[i % 2]:
            priority_label = ["PRIMARY", "SECONDARY", "TERTIARY", "QUATERNARY"][GROQ_MODELS[model_id]["priority"] - 1]
            st.markdown(f"""
            <div class="model-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div class="model-name">{info['label']}</div>
                    <span class="{status_cls}" style="font-family:'IBM Plex Mono',monospace; font-size:0.65rem; letter-spacing:0.1em;">
                        {status_str}
                    </span>
                </div>
                <div style="font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:rgba(160,174,192,0.4); margin-top:0.25rem; letter-spacing:0.1em;">
                    {priority_label} - CTX {info['ctx']//1000}K - ${info['cost_per_1k']:.5f}/1K
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:0.5rem; margin-top:0.75rem;">
                    <div>
                        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:rgba(160,174,192,0.4);">REQUESTS</div>
                        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.95rem; color:#e2e8f0; font-weight:600;">{health['requests']}</div>
                    </div>
                    <div>
                        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:rgba(160,174,192,0.4);">ERRORS</div>
                        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.95rem; color:#f87171; font-weight:600;">{health['errors']}</div>
                    </div>
                    <div>
                        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:rgba(160,174,192,0.4);">SUCCESS</div>
                        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.95rem; color:#4ade80; font-weight:600;">{success_rate:.0f}%</div>
                    </div>
                </div>
                <div class="model-bar"><div class="model-bar-fill" style="width:{success_rate}%"></div></div>
            </div>
            """, unsafe_allow_html=True)

# ── TAB 4: Request Log ────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header">LIVE MIDDLEWARE TELEMETRY</div>', unsafe_allow_html=True)
    if st.session_state.request_log:
        log_html = '<div class="log-container">'
        for log in st.session_state.request_log:
            lvl = log["level"]
            cls = "log-info"
            if lvl == "OK": cls = "log-ok"
            elif lvl == "ERR": cls = "log-err"
            elif lvl == "WARN": cls = "log-warn"
            elif lvl == "CACHE": cls = "log-cache"
            
            log_html += f'<div class="log-line"><span class="log-ts">[{log["ts"]}]</span> <span class="{cls}">[{lvl}]</span> {log["message"]}</div>'
        log_html += '</div>'
        st.markdown(log_html, unsafe_allow_html=True)
    else:
        st.markdown('<div style="color:rgba(160,174,192,0.3); font-family:IBM Plex Mono,monospace; font-size:0.8rem; text-align:center; padding:2rem;">Log queue empty</div>', unsafe_allow_html=True)