# 🗣️ Aditi Avatar — 3D AI Talking Avatar

> **Real-time 3D avatar with voice-to-voice conversation and AI lip sync**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Three.js](https://img.shields.io/badge/Three.js-r160-black?logo=threedotjs)
![WebRTC](https://img.shields.io/badge/WebRTC-Enabled-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Pre--Release-orange)

---

> [!WARNING]
> ## ⚠️ PARTIAL SHOWCASE — CLASSIFIED PROJECT
>
> This repository contains **only a portion** of the full codebase. The trained lip-sync model, voice encoder weights, proprietary 3D avatar assets, and production inference server are **not included** in this release and are classified internal assets.
> The full commercial product has **not yet launched**. This repository demonstrates project architecture and research scope only.
> **Do not attempt to reproduce, modify, or redistribute any part of this system.**

---

## 📌 Overview

**Aditi Avatar** is a real-time 3D AI avatar system with fully synchronized lip movements, head pose animation, and voice-to-voice conversation capabilities. Built on a custom rendering pipeline combining Python audio/ML backends with a Three.js WebGL frontend.

### Core Capabilities

- 🎙️ **Voice-to-Voice** — Wake word detection → STT → LLM → TTS pipeline, end-to-end latency < 800ms
- 👄 **AI Lip Sync** — Custom phoneme-to-viseme mapping with a transformer-based timing model
- 🧍 **3D Body Animation** — Full upper body rig with procedural idle animations and gesture synthesis
- 🌐 **WebRTC Streaming** — Sub-100ms avatar video stream to browser clients
- 🧠 **LLM Integration** — Connects to [AditiLLM](https://github.com/yourusername/AditiLLM) for emotionally-aware responses

---

## 🗂️ Project Structure

```
aditi-avatar/
├── backend/
│   ├── avatar/
│   │   ├── model_loader.py       # 3D model & rig loader
│   │   └── lip_sync.py           # Phoneme → viseme → blend shape engine
│   ├── voice/
│   │   ├── tts_engine.py         # Text-to-Speech synthesis interface
│   │   └── stt_engine.py         # Speech-to-Text with wake word detection
│   ├── server/
│   │   ├── ws_server.py          # WebSocket server (voice & animation data)
│   │   └── rtc_bridge.py         # WebRTC media relay
│   └── llm_bridge.py             # AditiLLM conversation integration
├── frontend/
│   ├── src/
│   │   ├── renderer/
│   │   │   ├── AvatarRenderer.js     # Three.js scene & render loop
│   │   │   └── AnimationController.js # Blend shape & bone animation
│   │   ├── audio/
│   │   │   └── AudioCapture.js       # Browser mic capture
│   │   └── ws/
│   │       └── SocketClient.js       # WebSocket message bus
│   ├── public/
│   │   └── index.html
│   └── package.json
├── configs/
│   └── avatar_config.yaml
├── requirements.txt
└── .gitignore
```

---

## ⚙️ Installation

### Backend (Python)

```bash
git clone https://github.com/yourusername/aditi-avatar.git
cd aditi-avatar

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### Frontend (Node.js)

```bash
cd frontend
npm install
npm run dev
```

---

## 🚀 Quick Start

### 1. Start the Backend Server

```bash
python -m backend.server.ws_server --host 0.0.0.0 --port 8765 --config configs/avatar_config.yaml
```

### 2. Open the Frontend

Navigate to `http://localhost:5173` in a WebRTC-capable browser (Chrome/Edge recommended).

### 3. Python API

```python
from backend.avatar.lip_sync import LipSyncEngine
from backend.voice.tts_engine import TTSEngine

tts = TTSEngine.from_config("configs/avatar_config.yaml")
lip_sync = LipSyncEngine.from_config("configs/avatar_config.yaml")

audio, duration = tts.synthesize("Hello, I am Aditi. How can I help you today?")
animation_frames = lip_sync.generate_frames(audio, duration)

print(f"Generated {len(animation_frames)} animation frames at 60fps")
```

---

## 🔬 Architecture

```
Browser Client
    │
    ├─── Audio Capture (WebRTC) ──→ WebSocket ──→ STT Engine (Whisper)
    │                                                    │
    │                                              AditiLLM Bridge
    │                                                    │
    │                                             TTS Engine (VITS2)
    │                                                    │
    │                                           Lip Sync Engine
    │                                                    │
    └─── Three.js Renderer ←── WebSocket ←── Animation Frame Stream
```

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| End-to-end voice latency | < 800ms |
| Lip sync frame rate | 60 FPS |
| Avatar render resolution | 1080p |
| TTS naturalness (MOS) | 4.2 / 5.0 |
| WebRTC stream latency | ~80ms |

---

## 🔧 Configuration

```yaml
avatar:
  model_path: "assets/aditi_rig.glb"   # not included in public release
  render_resolution: [1920, 1080]
  fps: 60

voice:
  stt_model: "openai/whisper-large-v3"
  tts_model: "aditi-tts-v2"             # proprietary
  wake_word: "hey aditi"

llm:
  model: "AditiLLM-50M"
  endpoint: "http://localhost:9000/v1/chat"
  temperature: 0.7
```

---

## 📄 License

MIT License — see [LICENSE](./LICENSE) for details.

---

*Part of the **Aditi AI Suite** — Advanced AI tools currently in pre-commercial development.*
