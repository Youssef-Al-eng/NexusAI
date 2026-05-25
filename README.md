# ⚡ NexusAI — Production AI Middleware Service

> A full-featured AI middleware dashboard that sits between your application and multiple LLM models. Built with intelligent routing, automatic fallback chains, rate limiting, cost tracking, response caching, and a real-time operations dashboard — all powered by **Groq**.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🛣️ **Intelligent Routing** | 5 strategies: Auto, Primary, Load Balance, Cheapest First, Fastest First |
| 🔄 **Fallback Chain** | Auto-retries next model on failure — zero downtime |
| 🛡️ **Rate Limiting** | Configurable requests/minute with sliding window |
| 📦 **Response Cache** | SHA-256 keyed cache — identical prompts never hit the API twice |
| 💰 **Cost Tracking** | Per-model cost breakdown with USD estimates |
| 📊 **Token Counting** | Per-request and cumulative token usage |
| 📝 **Prompt Logging** | Full structured request log with timestamps |
| 🤖 **Model Health** | Live health monitoring per model with error rates |
| 📦 **Batch Mode** | Simulate multi-request batching in one click |
| 🖥️ **Ops Dashboard** | Real-time 8-metric status bar + 4 detailed tabs |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get a free Groq API key
Visit → https://console.groq.com

### 3. Run the app
```bash
streamlit run app.py
```

### 4. Open in browser
```
http://localhost:8501
```

---

## 🧩 Project Structure

```
project3_ai_middleware/
├── app.py              # Main Streamlit application (middleware engine + dashboard)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🛣️ Routing Strategies

| Strategy | Behavior |
|---|---|
| **Intelligent (Auto)** | Uses primary model, falls back in priority order |
| **Always Primary** | Always starts with your chosen primary model |
| **Load Balance** | Randomly distributes across all models |
| **Cheapest First** | Routes to lowest cost-per-token model first |
| **Fastest First** | Routes to smallest/fastest model first |

---

## 🔄 Fallback Chain

When a model fails (timeout, error, rate limit), the middleware automatically tries the next model in the chain:

```
Llama 3.3 70B → Llama 3.1 8B → Mixtral 8×7B → Gemma2 9B
```

All fallbacks are logged, counted, and visible in the dashboard.

---

## 📦 Caching System

Responses are cached using a compound SHA-256 key:

```python
cache_key = SHA256(prompt + "|" + model_id + "|" + temperature)
```

- Same prompt + same model + same temperature = instant cached response
- Cache hits are tracked and displayed in the metrics bar
- Estimated savings are shown in the Analytics tab

---

## 🛡️ Rate Limiting

Sliding window rate limiter:
- Configurable limit (5–100 requests/minute)
- Per-API-key tracking using hashed key fingerprint
- Requests blocked when limit is exceeded with a clear error message

---

## 💰 Cost Tracking (Approximate)

| Model | Cost per 1K tokens |
|---|---|
| Llama 3.3 70B | $0.00059 |
| Mixtral 8×7B | $0.00024 |
| Gemma2 9B | $0.00020 |
| Llama 3.1 8B | $0.00005 |

*Groq pricing approximations — verify at console.groq.com*

---

## 📊 Dashboard Tabs

| Tab | Contents |
|---|---|
| **⚡ Request Gateway** | Send prompts, view routed responses with metadata |
| **📊 Analytics** | Cost breakdown by model, cache inspector, session totals |
| **🤖 Model Health** | Per-model request counts, error rates, health status |
| **📋 Request Log** | Timestamped structured log of all middleware activity |

---

## 🏗️ Architecture

```
User Prompt
     │
     ▼
┌─────────────────────────────────┐
│         NexusAI Middleware       │
│                                  │
│  Rate Limiter → Cache Check     │
│       │              │           │
│  Cache Miss      Cache Hit ──→  │
│       │                          │
│  Router (Strategy)               │
│       │                          │
│  ┌────▼────────────────────┐    │
│  │  Fallback Chain          │    │
│  │  Model 1 → Model 2 → …  │    │
│  └──────────────────────────┘   │
│       │                          │
│  Token Counter + Cost Tracker   │
│  Prompt Logger                   │
└─────────────────────────────────┘
     │
     ▼
  Response + Metadata
```

---

*Built with Streamlit + Groq · Phase 6 Projects*
