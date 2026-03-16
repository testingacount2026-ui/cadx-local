# CadX Local ⚡

**Unlimited local AI CAD powered by CadQuery + Ollama**

Generate, visualise, and export 3D CAD models from plain English prompts — entirely on your own machine. No API keys, no usage limits, no cloud.

## Features
- 🤖 AI prompt → CadQuery code → 3D model
- 💻 Runs 100% locally via Ollama
- 🔧 Edit generated code directly in browser
- 📦 Export STL and STEP files
- 📊 Model properties (volume, surface area, bounding box)
- 📝 Tweak existing models with natural language
- 🗂️ History of all generated models

## Requirements
- Python 3.10+
- [Ollama](https://ollama.com) installed and running
- A pulled model e.g. `ollama pull qwen2.5-coder:14b`

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/testingacount2026-ui/cadx-local
cd cadx-local

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Pull an Ollama model
ollama pull qwen2.5-coder:14b

# 5. Run
python app.py
```

Open **http://localhost:5050** in your browser.

## Recommended Models

| Model | RAM needed | Quality |
|-------|-----------|--------|
| `qwen2.5-coder:3b` | 4GB | ★★☆☆☆ |
| `qwen2.5-coder:14b` | 10GB | ★★★★☆ |
| `qwen2.5-coder:32b` | 20GB | ★★★★★ |
| `deepseek-coder-v2:16b` | 12GB | ★★★★★ |

## Usage Tips
- Be specific with dimensions (always use mm)
- For complex models, use the **{ } Code** tab to run code directly
- Use the **Tweak** field to modify existing models
- Check PowerShell output for full error traces

## License
MIT
