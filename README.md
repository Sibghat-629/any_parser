# Anyparser CrewAI & Anyparser Studio

[anyparser.com](https://anyparser.com)

**Integrate Anyparser's powerful content extraction capabilities with CrewAI for enhanced AI workflows, and explore them visually with Anyparser Studio.** 

This package enables seamless document processing, high-accuracy OCR, web crawling, and agent orchestration. It now includes a completely local, zero-API-key parsing option powered by **Ollama** (`llama3.2-vision`).

---

## 🚀 Anyparser Studio Developer Sandbox

Anyparser Studio is a premium web dashboard for visually playing with parsing engines, testing crawler configurations, and orchestrating CrewAI agents in real-time.

### Features
1. **Interactive Document Playground**: Upload PDFs or images and extract text, structured JSON, or rendered HTML. Choose between:
   - **Local Ollama Parse** (Zero API keys, uses local Vision/Text LLMs like Llama 3.2 Vision)
   - **IBM Docling** (Local structure and layout preservation)
   - **LlamaParse** (Premium cloud-based multimodal parser)
   - **Anyparser VLM, LAM, OCR, Text** (Anyparser Cloud APIs)
2. **Interactive Web Crawler**: Define depth, traversal strategy (BFS/LIFO), scope, and download scraped markdown.
3. **CrewAI Agent Sandbox**: Orchestrate single or multi-agent crews with real-time log streaming via Server-Sent Events (SSE).
4. **Local Configurator**: Manage your API keys and local Ollama server parameters (`OLLAMA_HOST`, `OLLAMA_MODEL`) persistently in a local `.env` file.

### How to Launch the Studio
Run the launcher script from the root directory:
```bash
python start_studio.py
```
This launcher checks dependencies, automatically installs missing packages (like `pypdf`, `fastapi`, `uvicorn`), and boots up:
* **FastAPI Backend**: `http://127.0.0.1:8000`
* **Vite React Frontend**: `http://localhost:5173`

---

## 🦙 Local Ollama Parse (Zero API Key Alternative)

If you want to parse documents without relying on external cloud APIs or setting up API keys, you can leverage local Ollama models:

1. **Download & Start Ollama**: Download Ollama from [ollama.com](https://ollama.com) and start the local service.
2. **Pull the Vision Model**:
   ```bash
   ollama pull llama3.2-vision
   ```
3. **Configure in Studio**: In the **Settings** tab of the Studio dashboard:
   - Set **Ollama Host URL** (defaults to `http://localhost:11434`)
   - Set **Ollama Model Name** (defaults to `llama3.2-vision`)
   - Click **Save Credentials**.
4. **Parse Documents**: In the Document Playground tab, choose **Ollama Parse (Local Vision/Text LLM)** as your extraction engine and run.

---

## 📦 Installation & Setup

```bash
pip install anyparser-crewai
```

### Environment Variables
Before running agent scripts, configure your keys:
```bash
export ANYPARSER_API_KEY="your-api-key"
export ANYPARSER_API_URL="https://api.anyparser.com"
```
Or use the Studio Settings tab to write them to your local `.env` automatically.

---

## 🛠️ Script Examples

The `examples` directory contains scripts showcasing features:
```bash
python examples/01_single_file_markdown.py
python examples/02_single_file_json.py
python examples/03_multiple_files_markdown.py
python examples/04_multiple_files_json.py
python examples/05_directory_read.py
python examples/06_ocr_markdown.py
python examples/07_ocr_json.py
python examples/08_web_crawler.py
python examples/09_web_crawler_json.py
```

## 📄 License
Apache-2.0
