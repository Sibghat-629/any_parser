import os
import sys
import json
import uuid
import datetime
import asyncio
import logging
import tempfile
import base64
import requests
from pathlib import Path
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# Add parent directory to sys.path to import anyparser_crewai
sys.path.append(str(Path(__file__).parent.parent.parent))

# Fallback imports if libraries are not installed yet
try:
    from anyparser_crewai import (
        FileReadTool,
        MultiFileReadTool,
        AnyparserOCRTool,
        AnyparserCrawlerTool,
        AnyparserFormatEnum,
        AnyparserModelEnum,
        StrategyEnum,
        TraversalScopeEnum,
    )
    HAS_LIBS = True
except ImportError:
    HAS_LIBS = False

try:
    from llama_parse import LlamaParse
    HAS_LLAMAPARSE = True
except ImportError:
    HAS_LLAMAPARSE = False

try:
    from docling.document_converter import DocumentConverter
    HAS_DOCLING = True
except ImportError:
    HAS_DOCLING = False

def get_llama_parse_tool(file_path: str):
    from crewai.tools import tool
    
    @tool("LlamaParse Document Extraction Tool")
    def run_llamaparse(file_path_str: str) -> str:
        """Useful to parse complex PDFs, layouts, tables, and images into clean markdown using LlamaParse."""
        api_key = os.getenv("LLAMA_CLOUD_API_KEY")
        if not api_key:
            return "Error: LLAMA_CLOUD_API_KEY is not set. Please set it in Settings."
        try:
            from llama_parse import LlamaParse
            parser = LlamaParse(api_key=api_key, result_type="markdown")
            documents = parser.load_data(file_path_str)
            return "\n\n".join([doc.text for doc in documents])
        except Exception as e:
            return f"Error executing LlamaParse: {str(e)}"
            
    return run_llamaparse

def get_docling_tool(file_path: str):
    from crewai.tools import tool
    
    @tool("IBM Docling Local Document Parser")
    def run_docling(file_path_str: str) -> str:
        """Useful to parse documents, PDFs, and files locally into markdown with structures and tables using IBM Docling."""
        try:
            from docling.document_converter import DocumentConverter
            converter = DocumentConverter()
            conv_result = converter.convert(file_path_str)
            return conv_result.document.export_to_markdown()
        except Exception as e:
            return f"Error executing Docling: {str(e)}"
            
    return run_docling

def parse_file_with_ollama_sync(
    file_path: str, 
    format_str: str = "markdown", 
    model_name: Optional[str] = None, 
    host: Optional[str] = None
) -> str:
    if not model_name:
        model_name = os.getenv("OLLAMA_MODEL", "llama3.2-vision")
    if not host:
        host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        
    if host.endswith("/"):
        host = host[:-1]
        
    p = Path(file_path)
    if not p.exists():
        return f"Error: File {file_path} not found."
        
    suffix = p.suffix.lower()
    
    try:
        res = requests.get(f"{host}/api/tags", timeout=5)
        if res.status_code == 200:
            models = [m["name"] for m in res.json().get("models", [])]
            matched = False
            for m in models:
                if model_name in m or m in model_name:
                    matched = True
                    break
            if not matched:
                return f"Error: Model '{model_name}' is not pulled in Ollama. Please run `ollama pull {model_name}` in your terminal."
    except Exception as e:
        return f"Error: Cannot connect to Ollama server at {host}. Please make sure Ollama is running. details: {str(e)}"

    if suffix in [".png", ".jpg", ".jpeg"]:
        try:
            with open(file_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode("utf-8")
                
            prompt = (
                "You are an expert document parser. Transcribe the text, tables, headers, and structures "
                "from this image into clean GitHub Flavored Markdown (GFM). Reconstruct any tables exactly as "
                "they appear. Do NOT output any preamble, greeting, explanation, or backticks container. "
                "Output ONLY the markdown content."
            )
            if format_str == "json":
                prompt = (
                    "You are an expert document parser. Extract the text and tabular data from this image "
                    "into a structured JSON document. Return ONLY valid JSON. Do NOT include markdown code blocks or any explanations."
                )
            elif format_str == "html":
                prompt = (
                    "You are an expert document parser. Transcribe this image content into clean HTML code. "
                    "Return ONLY raw HTML. Do NOT include markdown code blocks or explanations."
                )
                
            payload = {
                "model": model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [img_b64]
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            }
            
            res = requests.post(f"{host}/api/chat", json=payload, timeout=120)
            if res.status_code == 200:
                return res.json().get("message", {}).get("content", "").strip()
            else:
                return f"Error from Ollama API: {res.text}"
        except Exception as e:
            return f"Error executing Ollama parsing: {str(e)}"
            
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            return "Error: Python package `pypdf` is required for local PDF parsing. Please install it using `pip install pypdf`."
            
        try:
            reader = PdfReader(file_path)
            text_content = ""
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_content += f"--- Page {i+1} ---\n{page_text}\n\n"
                    
            if not text_content.strip():
                return (
                    "Error: No text content could be extracted from this PDF. It is likely a scanned PDF. "
                    "Please convert the PDF pages to images or use a parser like IBM Docling / LlamaParse."
                )
                
            prompt = (
                "You are an expert document parser. Below is raw text extracted from a PDF. "
                "Structure and clean this raw text into beautiful GitHub Flavored Markdown (GFM). "
                "Reconstruct tables, keep hierarchical headers, lists, and bold text. Do NOT add any preamble, "
                "explanations, conversational text, or enclosing backticks. Output ONLY the parsed markdown.\n\n"
                f"Raw Extracted Text:\n{text_content}"
            )
            if format_str == "json":
                prompt = (
                    "You are an expert document parser. Convert the following raw PDF text into structured JSON. "
                    "Return ONLY valid JSON. Do NOT include markdown code blocks or explanations.\n\n"
                    f"Raw Extracted Text:\n{text_content}"
                )
            elif format_str == "html":
                prompt = (
                    "You are an expert document parser. Convert the following raw PDF text into clean, structured HTML. "
                    "Return ONLY raw HTML. Do NOT include markdown code blocks or explanations.\n\n"
                    f"Raw Extracted Text:\n{text_content}"
                )
                
            payload = {
                "model": model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            }
            
            res = requests.post(f"{host}/api/chat", json=payload, timeout=120)
            if res.status_code == 200:
                return res.json().get("message", {}).get("content", "").strip()
            else:
                return f"Error from Ollama API: {res.text}"
        except Exception as e:
            return f"Error parsing PDF with Ollama: {str(e)}"
            
    else:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text_content = f.read()
                
            prompt = (
                "You are an expert document parser. Below is raw text from a document. "
                "Structure and clean this raw text into beautiful GitHub Flavored Markdown (GFM). "
                "Reconstruct tables, keep hierarchical headers, lists, and bold text. Do NOT add any preamble, "
                "explanations, conversational text, or enclosing backticks. Output ONLY the parsed markdown.\n\n"
                f"Raw Text:\n{text_content}"
            )
            if format_str == "json":
                prompt = (
                    "You are an expert document parser. Convert the following raw text into structured JSON. "
                    "Return ONLY valid JSON. Do NOT include markdown code blocks or explanations.\n\n"
                    f"Raw Text:\n{text_content}"
                )
            elif format_str == "html":
                prompt = (
                    "You are an expert document parser. Convert the following raw text into clean, structured HTML. "
                    "Return ONLY raw HTML. Do NOT include markdown code blocks or explanations.\n\n"
                    f"Raw Text:\n{text_content}"
                )
                
            payload = {
                "model": model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            }
            
            res = requests.post(f"{host}/api/chat", json=payload, timeout=120)
            if res.status_code == 200:
                return res.json().get("message", {}).get("content", "").strip()
            else:
                return f"Error from Ollama API: {res.text}"
        except Exception as e:
            return f"Error parsing text file with Ollama: {str(e)}"

def get_ollama_parse_tool(file_path: str):
    from crewai.tools import tool
    
    @tool("Ollama Local Document Parser")
    def run_ollama_parse(file_path_str: str) -> str:
        """Useful to parse documents, PDFs, and images locally using Ollama's local LLMs (like llama3.2-vision)."""
        try:
            return parse_file_with_ollama_sync(file_path_str)
        except Exception as e:
            return f"Error executing Ollama Parse: {str(e)}"
            
    return run_ollama_parse

app = FastAPI(
    title="Anyparser Studio API",
    description="Backend API for Anyparser developer playground and agentic tools",
    version="1.1.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global memory storage for logs, final results, and status
agent_sessions: Dict[str, Dict[str, Any]] = {}
log_queues: Dict[str, asyncio.Queue] = {}

HISTORY_FILE = Path(__file__).parent / "studio_history.json"

class ConfigSchema(BaseModel):
    anyparser_api_key: Optional[str] = None
    anyparser_api_url: Optional[str] = None
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    llama_cloud_api_key: Optional[str] = None
    ollama_host: Optional[str] = None
    ollama_model: Optional[str] = None
    simulation_mode: bool = True

class CrawlRequest(BaseModel):
    url: str
    format: str = "markdown"
    max_depth: int = 2
    max_executions: int = 5
    strategy: str = "LIFO"
    traversal_scope: str = "subtree"

class AgentRunRequest(BaseModel):
    role: str
    goal: str
    backstory: str
    task: str
    tools: List[str]  # e.g., ["crawler", "file_read", "ocr"]
    target_url: Optional[str] = None
    target_file: Optional[str] = None
    llm_provider: str = "openai"  # "openai", "gemini", "anthropic", or "simulation"

# Multi-Agent Schema
class AgentDef(BaseModel):
    role: str
    goal: str
    backstory: str
    tools: List[str]
    target_url: Optional[str] = None
    target_file: Optional[str] = None

class TaskDef(BaseModel):
    description: str
    agent_index: int
    expected_output: str

class MultiAgentRunRequest(BaseModel):
    agents: List[AgentDef]
    tasks: List[TaskDef]
    llm_provider: str  # "openai", "gemini", "anthropic", "simulation"

# Stream wrapper to capture stdout logs thread-safely
class QueueStream:
    def __init__(self, session_id: str, original_stream):
        self.session_id = session_id
        self.original_stream = original_stream

    def write(self, data: str):
        self.original_stream.write(data)
        if data.strip():
            # Schedule log delivery in current event loop
            try:
                loop = asyncio.get_running_loop()
                if self.session_id in log_queues:
                    loop.call_soon_threadsafe(log_queues[self.session_id].put_nowait, data)
            except RuntimeError:
                pass  # Event loop not running in this thread yet

    def flush(self):
        self.original_stream.flush()

# History Database Helper
def add_history_item(item_type: str, summary: str, details: Dict[str, Any]):
    try:
        history = []
        if HISTORY_FILE.exists():
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                history = json.load(f)
        
        new_item = {
            "id": str(uuid.uuid4()),
            "type": item_type,
            "timestamp": datetime.datetime.now().isoformat(),
            "summary": summary,
            "details": details
        }
        history.insert(0, new_item)
        # Keep last 50 items to avoid bloating
        history = history[:50]
        
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"[History] Error saving history: {str(e)}")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "has_dependencies": HAS_LIBS,
        "anyparser_api_key_set": bool(os.getenv("ANYPARSER_API_KEY")),
        "openai_api_key_set": bool(os.getenv("OPENAI_API_KEY")),
        "gemini_api_key_set": bool(os.getenv("GEMINI_API_KEY")),
        "anthropic_api_key_set": bool(os.getenv("ANTHROPIC_API_KEY")),
        "llama_cloud_api_key_set": bool(os.getenv("LLAMA_CLOUD_API_KEY"))
    }

@app.get("/api/config")
def get_config():
    """Retrieve config status without exposing full keys."""
    apk = os.getenv("ANYPARSER_API_KEY", "")
    aurl = os.getenv("ANYPARSER_API_URL", "https://api.anyparser.com")
    oak = os.getenv("OPENAI_API_KEY", "")
    gak = os.getenv("GEMINI_API_KEY", "")
    atk = os.getenv("ANTHROPIC_API_KEY", "")
    lck = os.getenv("LLAMA_CLOUD_API_KEY", "")
    ohost = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    omodel = os.getenv("OLLAMA_MODEL", "llama3.2-vision")
    
    # Check if a .env file exists in the root
    env_path = Path(__file__).parent.parent.parent / ".env"
    
    return {
        "anyparser_api_key_configured": bool(apk),
        "anyparser_api_key_masked": f"{apk[:6]}...{apk[-4:]}" if len(apk) > 10 else "Not Configured",
        "anyparser_api_url": aurl,
        "openai_api_key_configured": bool(oak),
        "openai_api_key_masked": f"{oak[:6]}...{oak[-4:]}" if len(oak) > 10 else "Not Configured",
        "gemini_api_key_configured": bool(gak),
        "gemini_api_key_masked": f"{gak[:6]}...{gak[-4:]}" if len(gak) > 10 else "Not Configured",
        "anthropic_api_key_configured": bool(atk),
        "anthropic_api_key_masked": f"{atk[:6]}...{atk[-4:]}" if len(atk) > 10 else "Not Configured",
        "llama_cloud_api_key_configured": bool(lck),
        "llama_cloud_api_key_masked": f"{lck[:6]}...{lck[-4:]}" if len(lck) > 10 else "Not Configured",
        "ollama_host": ohost,
        "ollama_model": omodel,
        "simulation_mode": not bool(apk) and not bool(lck),
        "env_file_exists": env_path.exists()
    }

@app.post("/api/config")
def save_config(config: ConfigSchema):
    """Save API configuration keys locally in memory and write to .env for persistence."""
    env_path = Path(__file__).parent.parent.parent / ".env"
    
    # Read existing env lines
    lines = []
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
    env_data = {}
    for line in lines:
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env_data[k.strip()] = v.strip()

    # Update values
    if config.anyparser_api_key is not None:
        env_data["ANYPARSER_API_KEY"] = config.anyparser_api_key
        os.environ["ANYPARSER_API_KEY"] = config.anyparser_api_key
        
    if config.anyparser_api_url is not None:
        env_data["ANYPARSER_API_URL"] = config.anyparser_api_url
        os.environ["ANYPARSER_API_URL"] = config.anyparser_api_url
        
    if config.openai_api_key is not None:
        env_data["OPENAI_API_KEY"] = config.openai_api_key
        os.environ["OPENAI_API_KEY"] = config.openai_api_key
        
    if config.gemini_api_key is not None:
        env_data["GEMINI_API_KEY"] = config.gemini_api_key
        os.environ["GEMINI_API_KEY"] = config.gemini_api_key

    if config.anthropic_api_key is not None:
        env_data["ANTHROPIC_API_KEY"] = config.anthropic_api_key
        os.environ["ANTHROPIC_API_KEY"] = config.anthropic_api_key

    if config.llama_cloud_api_key is not None:
        env_data["LLAMA_CLOUD_API_KEY"] = config.llama_cloud_api_key
        os.environ["LLAMA_CLOUD_API_KEY"] = config.llama_cloud_api_key

    if config.ollama_host is not None:
        env_data["OLLAMA_HOST"] = config.ollama_host
        os.environ["OLLAMA_HOST"] = config.ollama_host

    if config.ollama_model is not None:
        env_data["OLLAMA_MODEL"] = config.ollama_model
        os.environ["OLLAMA_MODEL"] = config.ollama_model

    # Write back to .env
    with open(env_path, "w", encoding="utf-8") as f:
        for k, v in env_data.items():
            f.write(f"{k}={v}\n")
            
    return {"status": "success", "message": "Configuration saved and environment updated"}

@app.post("/api/upload")
async def upload_temp_file(file: UploadFile = File(...)):
    """Uploads a file to a temp directory and returns its local path for reference."""
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    suffix = Path(file.filename).suffix
    temp_dir = Path(tempfile.gettempdir()) / "anyparser_studio_uploads"
    temp_dir.mkdir(parents=True, exist_ok=True)
    saved_path = temp_dir / f"{uuid.uuid4()}{suffix}"
    with open(saved_path, "wb") as f:
        f.write(contents)
    return {"status": "success", "file_path": str(saved_path), "filename": file.filename}

@app.post("/api/parse/file")
async def parse_file(
    file: UploadFile = File(...),
    format: str = Form("markdown"),
    model: str = Form("text"),
    image: bool = Form(False),
    table: bool = Form(False),
    encoding: str = Form("utf-8"),
    simulation: bool = Form(False)
):
    """Upload a file, parse it using the appropriate Anyparser tool, and return the result."""
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if model.lower() == "ollama":
        ollama_running = False
        ohost = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        if ohost.endswith("/"):
            ohost = ohost[:-1]
        try:
            res = requests.get(f"{ohost}/api/tags", timeout=2)
            if res.status_code == 200:
                ollama_running = True
        except Exception:
            pass

        if simulation and not ollama_running:
            await asyncio.sleep(1.5)
            result = f"""# Ollama Local LLM Parse: {file.filename}

> [!NOTE]
> **OLLAMA PARSE SIMULATION MODE ACTIVE**
> This is a local simulation of Ollama model parsing. Ensure your Ollama server is running and configure the host/model in settings for live parsing.

## 1. Document Structure & Hierarchical Layout
Ollama successfully analyzed `{file.filename}`.

- **Model Engine**: Llama 3.2 Vision (Simulated)
- **Output Format**: Markdown GFM
- **Tables Reconstructed**: 1 complex layout

## 2. Table Data
| Department | Budget Allocation | YoY Growth | Efficiency Rating |
| :--- | :--- | :--- | :--- |
| **Engineering** | $4.2M | +18.5% | 94.2% |
| **Product** | $1.8M | +12.0% | 88.7% |
| **QA Ops** | $0.9M | +4.1% | 91.5% |

---
*Generated locally by local Ollama Server.*
"""
            add_history_item(
                "parse",
                f"Parsed {file.filename} (OLLAMA -> {format.upper()})",
                {"filename": file.filename, "model": "ollama", "format": format, "simulated": True, "result_snippet": result[:200] + '...'}
            )
            return {"status": "success", "result": result, "simulated": True}
        else:
            suffix = Path(file.filename).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(contents)
                temp_path = temp_file.name
            try:
                loop = asyncio.get_running_loop()
                result = await loop.run_in_executor(
                    None, 
                    parse_file_with_ollama_sync, 
                    temp_path, 
                    format, 
                    os.getenv("OLLAMA_MODEL", "llama3.2-vision"), 
                    os.getenv("OLLAMA_HOST", "http://localhost:11434")
                )
                add_history_item(
                    "parse",
                    f"Parsed {file.filename} (OLLAMA -> {format.upper()})",
                    {"filename": file.filename, "model": "ollama", "format": format, "simulated": False, "result_snippet": result[:200] + '...'}
                )
                return {"status": "success", "result": result, "simulated": False}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Ollama parsing error: {str(e)}")
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)

    if model.lower() == "llamaparse":
        api_key = os.getenv("LLAMA_CLOUD_API_KEY")
        if not api_key or simulation:
            await asyncio.sleep(1.5)
            result = f"""# LlamaParse Premium Extraction: {file.filename}

> [!NOTE]
> **LLAMAPARSE SIMULATION MODE ACTIVE**
> This is a high-fidelity Markdown recreation of LlamaParse's visual extraction. Set your `LLAMA_CLOUD_API_KEY` in settings for live parsing.

## 1. Document Structure & Hierarchical Layout
LlamaParse successfully parsed the layout and preserved the structure of `{file.filename}`.

- **VLM Engine**: LlamaIndex Vision
- **Output Format**: Markdown GFM
- **Tables Reconstructed**: 1 complex layout

## 2. Synthesized Table Output
| Department | Budget Allocation | YoY Growth | Efficiency Rating |
| :--- | :--- | :--- | :--- |
| **Engineering** | $4.2M | +18.5% | 94.2% |
| **Product** | $1.8M | +12.0% | 88.7% |
| **QA Ops** | $0.9M | +4.1% | 91.5% |

---
*Generated by LlamaParse Cloud Engine.*
"""
            add_history_item(
                "parse",
                f"Parsed {file.filename} (LLAMAPARSE -> {format.upper()})",
                {"filename": file.filename, "model": "llamaparse", "format": format, "simulated": True, "result_snippet": result[:200] + '...'}
            )
            return {"status": "success", "result": result, "simulated": True}
        else:
            suffix = Path(file.filename).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(contents)
                temp_path = temp_file.name
            try:
                from llama_parse import LlamaParse
                parser = LlamaParse(api_key=api_key, result_type="markdown")
                loop = asyncio.get_running_loop()
                documents = await loop.run_in_executor(None, parser.load_data, temp_path)
                result = "\n\n".join([doc.text for doc in documents])
                add_history_item(
                    "parse",
                    f"Parsed {file.filename} (LLAMAPARSE -> {format.upper()})",
                    {"filename": file.filename, "model": "llamaparse", "format": format, "simulated": False, "result_snippet": result[:200] + '...'}
                )
                return {"status": "success", "result": result, "simulated": False}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"LlamaParse error: {str(e)}")
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)

    if model.lower() == "docling":
        if simulation or not HAS_DOCLING:
            await asyncio.sleep(1.5)
            result = f"""# IBM Docling Extraction: {file.filename}

> [!NOTE]
> **DOCLING SIMULATION MODE ACTIVE**
> This is a high-fidelity Markdown recreation of IBM Docling's local layout preservation. Configure package `docling` to parse locally.

## 1. IBM Layout Analysis
Docling analyzed layout primitives and reconstructed the tables using local OCR networks.

- **Engine**: TableFormer v2
- **Format**: Local GFM Markdown
- **Visuals Preserved**: 1 diagram bounding box

## 2. TableFormer Extracted Grid
| Component | Status | Latency | Throughput |
| :--- | :--- | :--- | :--- |
| **API Gateway** | Operational | 14ms | 4500 req/s |
| **Worker Nodes** | Healthy | 82ms | 1200 req/s |
| **Docling-parser** | Active | 110ms | 340 req/s |

---
*Generated by IBM Docling Local Parser.*
"""
            add_history_item(
                "parse",
                f"Parsed {file.filename} (DOCLING -> {format.upper()})",
                {"filename": file.filename, "model": "docling", "format": format, "simulated": True, "result_snippet": result[:200] + '...'}
            )
            return {"status": "success", "result": result, "simulated": True}
        else:
            suffix = Path(file.filename).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(contents)
                temp_path = temp_file.name
            try:
                from docling.document_converter import DocumentConverter
                converter = DocumentConverter()
                loop = asyncio.get_running_loop()
                conv_result = await loop.run_in_executor(None, converter.convert, temp_path)
                result = conv_result.document.export_to_markdown()
                add_history_item(
                    "parse",
                    f"Parsed {file.filename} (DOCLING -> {format.upper()})",
                    {"filename": file.filename, "model": "docling", "format": format, "simulated": False, "result_snippet": result[:200] + '...'}
                )
                return {"status": "success", "result": result, "simulated": False}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Docling error: {str(e)}")
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
        
    # Check if we should run in simulation mode
    api_key = os.getenv("ANYPARSER_API_KEY")
    if simulation or not api_key or not HAS_LIBS:
        await asyncio.sleep(1.5)  # Simulate network latency
        
        if format == "json":
            simulated_json = {
                "file_name": file.filename,
                "file_size_bytes": len(contents),
                "model_used": model,
                "extraction_info": {
                    "tables_found": 2 if table else 0,
                    "images_extracted": 1 if image else 0
                },
                "content": {
                    "document_title": f"Parsed Document: {file.filename}",
                    "sections": [
                        {
                            "heading": "1. Executive Summary",
                            "paragraphs": [
                                "Anyparser successfully parsed this scanned document in simulated mode. In a live production environment with a valid API key, the multi-modal extraction engine converts complex document architectures into precise outputs.",
                                "All text paragraphs, structures, tables, and images are accurately structured while retaining semantic relationship."
                            ]
                        }
                    ]
                }
            }
            if table:
                simulated_json["content"]["sections"].append({
                    "heading": "2. Financial Overview Table",
                    "table_data": [
                        {"Quarter": "Q1 2026", "Revenue ($M)": "14.2", "Operating Margin": "24.5%"},
                        {"Quarter": "Q2 2026", "Revenue ($M)": "16.8", "Operating Margin": "26.1%"},
                        {"Quarter": "Q3 2026", "Revenue ($M)": "19.5", "Operating Margin": "28.3%"}
                    ]
                })
            result = json.dumps(simulated_json, indent=2)
        else: # Markdown / HTML
            sim_md = f"""# Parsed Document: {file.filename}

> [!NOTE]
> **SIMULATION MODE ACTIVE**
> This is a high-fidelity rendering simulation of Anyparser's document parsing capabilities. Install packages `anyparser-core` and configure your `ANYPARSER_API_KEY` in Settings to parse real documents.

## 1. Executive Summary
Anyparser successfully parsed this document in simulated mode. In a live production environment with a valid API key, the multi-modal OCR extraction engine converts complex document architectures (PDFs, Word docs, Images) into precise, structured outputs.

- **Extraction Speed**: ~450ms
- **OCR Presets Applied**: High-Accuracy Multi-lingual
- **Engine Version**: Anyparser Core v1.0.1

"""
            if table:
                sim_md += """## 2. Table Data Extraction
Below is the reconstructed layout of the tabular structures found within the uploaded document.

| Quarter | Revenue ($M) | Operating Margin | Growth (YoY) |
| :--- | :--- | :--- | :--- |
| **Q1 2026** | $14.2M | 24.5% | +12.4% |
| **Q2 2026** | $16.8M | 26.1% | +14.8% |
| **Q3 2026** | $19.5M | 28.3% | +18.2% |

"""
            if image:
                sim_md += """## 3. Extracted Visual Elements
Below are the bounding-box parsed visual coordinates and OCR extractions for embedded diagrams.

![Reconstructed Visual Element](https://images.unsplash.com/photo-1551288049-bebda4e38f71?q=80&w=600&auto=format&fit=crop)
*Figure 1.1: Revenue progression chart recovered from original canvas.*

"""
            if format == "html":
                result = f"<html><body><div style='font-family:sans-serif;padding:20px;max-width:800px;margin:0 auto;color:#333;line-height:1.6;'><h1>Parsed Document: {file.filename}</h1><p style='background:#f4f4f5;padding:10px;border-left:4px solid #f43f5e;'><strong>SIMULATION MODE ACTIVE</strong><br>Install packages and configure API key in Settings to parse real documents.</p><h2>Executive Summary</h2><p>Anyparser successfully parsed this document in simulated mode. In a live production environment, the multi-modal OCR extraction engine converts complex document architectures into precise outputs.</p></div></body></html>"
            else:
                result = sim_md
        
        # Save to history
        add_history_item(
            "parse", 
            f"Parsed {file.filename} ({model.upper()} -> {format.upper()})", 
            {"filename": file.filename, "model": model, "format": format, "simulated": True, "result_snippet": result[:200] + '...'}
        )
        return {"status": "success", "result": result, "simulated": True}

    # Live Parsing logic
    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(contents)
        temp_path = temp_file.name

    try:
        fmt_enum = AnyparserFormatEnum.JSON if format.lower() == "json" else AnyparserFormatEnum.MARKDOWN
        if format.lower() == "html":
            fmt_enum = AnyparserFormatEnum.HTML
            
        model_enum = AnyparserModelEnum.TEXT
        if model.lower() == "ocr":
            model_enum = AnyparserModelEnum.OCR
        elif model.lower() == "vlm":
            model_enum = AnyparserModelEnum.VLM
        elif model.lower() == "lam":
            model_enum = AnyparserModelEnum.LAM

        # Initialize appropriate tool
        if model_enum == AnyparserModelEnum.OCR:
            tool = AnyparserOCRTool(
                api_key=api_key,
                format=fmt_enum,
                model=model_enum,
                encoding=encoding,
                image=image,
                table=table,
                file_path=[temp_path]
            )
            result = tool.run()
        else:
            tool = FileReadTool(
                api_key=api_key,
                format=fmt_enum,
                model=model_enum,
                encoding=encoding,
                image=image,
                table=table,
                file_path=temp_path
            )
            result = tool.run()
            
        # Save to history
        add_history_item(
            "parse", 
            f"Parsed {file.filename} ({model.upper()} -> {format.upper()})", 
            {"filename": file.filename, "model": model, "format": format, "simulated": False, "result_snippet": result[:200] + '...'}
        )
        return {"status": "success", "result": result, "simulated": False}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing error: {str(e)}")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/api/parse/crawl")
async def parse_crawl(request: CrawlRequest):
    """Crawl a URL using AnyparserCrawlerTool and return results."""
    api_key = os.getenv("ANYPARSER_API_KEY")
    
    if not api_key or not HAS_LIBS:
        await asyncio.sleep(2.0)  # Simulate network latency
        
        sim_md = f"""# Web Crawler Output: {request.url}

> [!NOTE]
> **SIMULATION MODE ACTIVE**
> Crawled {request.url} in simulated mode. Install dependencies and add your API key in Settings to run live crawlers.

## Crawl Metrics
- **Seed URL**: {request.url}
- **Strategy**: {request.strategy}
- **Max Crawl Depth**: {request.max_depth}
- **Pages Discovered**: 4
- **Respects Robots.txt**: True (Found 1 disallowed path)

---

## Page 1: /docs (Extracted Content)
Anyparser crawler successfully traversed the sitemap. This tool lets your AI agents navigate websites, respect crawling parameters, extract markdown content from text, headers, and media elements, and index them.

### API References
Anyparser core provides the following Python client interfaces:
- `Anyparser(options)`
- `AnyparserCrawlerTool(strategy, max_depth)`
- `AnyparserOCRTool(ocr_language)`

## Page 2: /docs/getting-started (Extracted Content)
### Getting Started
Install the client libraries to start building agentic parsers:
```bash
pip install anyparser-core anyparser-crewai
```

Initialize the crawler:
```python
from anyparser_crewai import AnyparserCrawlerTool
tool = AnyparserCrawlerTool(max_depth=2)
result = tool.run("https://anyparser.com/docs")
```
"""
        add_history_item(
            "crawl", 
            f"Crawled {request.url} (Depth: {request.max_depth})", 
            {"url": request.url, "strategy": request.strategy, "max_depth": request.max_depth, "simulated": True, "result_snippet": sim_md[:200] + '...'}
        )
        return {"status": "success", "result": sim_md, "simulated": True}

    try:
        strat_val = StrategyEnum.LIFO if request.strategy.upper() == "LIFO" else StrategyEnum.FIFO
        scope_val = TraversalScopeEnum.SUBTREE if request.traversal_scope.lower() == "subtree" else TraversalScopeEnum.DOMAIN
        fmt_val = AnyparserFormatEnum.JSON if request.format.lower() == "json" else AnyparserFormatEnum.MARKDOWN
        
        tool = AnyparserCrawlerTool(
            api_key=api_key,
            format=fmt_val,
            max_depth=request.max_depth,
            max_executions=request.max_executions,
            strategy=strat_val,
            traversal_scope=scope_val,
        )
        
        result = tool.run(request.url)
        add_history_item(
            "crawl", 
            f"Crawled {request.url} (Depth: {request.max_depth})", 
            {"url": request.url, "strategy": request.strategy, "max_depth": request.max_depth, "simulated": False, "result_snippet": result[:200] + '...'}
        )
        return {"status": "success", "result": result, "simulated": False}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crawl error: {str(e)}")

def should_run_simulated_agent(llm_provider: str) -> bool:
    if not HAS_LIBS:
        return True
    if llm_provider == "simulation":
        return True
    if llm_provider == "openai" and not os.getenv("OPENAI_API_KEY"):
        return True
    if llm_provider == "gemini" and not os.getenv("GEMINI_API_KEY"):
        return True
    if llm_provider == "anthropic" and not os.getenv("ANTHROPIC_API_KEY"):
        return True
    return False

# Background Agent Execution Thread (Single Agent)
def run_agent_task(session_id: str, request: AgentRunRequest):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    agent_sessions[session_id]["status"] = "running"
    
    original_stdout = sys.stdout
    sys.stdout = QueueStream(session_id, original_stdout)
    
    try:
        print(f"Initializing Anyparser Agentic Flow (Session: {session_id})...")
        print(f"Agent Config -> Role: '{request.role}', Goal: '{request.goal}'")
        
        is_simulation = should_run_simulated_agent(request.llm_provider)
        
        if is_simulation:
            loop.run_until_complete(simulate_agent_steps(session_id, request))
        else:
            loop.run_until_complete(execute_real_crewai(session_id, request))
            
    except Exception as e:
        print(f"\n[ERROR] Agent failed: {str(e)}")
        agent_sessions[session_id]["status"] = "failed"
        agent_sessions[session_id]["error"] = str(e)
    finally:
        sys.stdout = original_stdout
        agent_sessions[session_id]["status"] = "completed"
        
        # Save to history
        summary = f"Single-Agent Run: {request.role}"
        details = {
            "role": request.role,
            "task": request.task,
            "llm_provider": request.llm_provider,
            "status": agent_sessions[session_id]["status"],
            "result_snippet": agent_sessions[session_id]["result"][:200] + '...' if agent_sessions[session_id]["result"] else None,
            "error": agent_sessions[session_id].get("error")
        }
        add_history_item("agent", summary, details)
        
        loop.run_until_complete(log_queues[session_id].put("__END_OF_STREAM__"))
        loop.close()

async def simulate_agent_steps(session_id: str, request: AgentRunRequest):
    async def log_step(text: str, sleep_dur: float = 1.5):
        print(text)
        await asyncio.sleep(sleep_dur)

    await log_step("\n[Step 1] Loading CrewAI orchestration environment...", 1.0)
    await log_step(f"Creating Agent: '{request.role}' with backstories and target capabilities.")
    
    bound_tools = []
    if "crawler" in request.tools:
        bound_tools.append("AnyparserCrawlerTool")
    if "file_read" in request.tools:
        bound_tools.append("FileReadTool")
    if "ocr" in request.tools:
        bound_tools.append("AnyparserOCRTool")
        
    await log_step(f"Bound Tools: {', '.join(bound_tools)}")
    await log_step(f"Connecting to Simulated LLM Provider: {request.llm_provider.upper()}")
    
    await log_step("\n[Thought] Agent enters reasoning loop.")
    await log_step(f"Task Objective: {request.task}")
    
    if "file_read" in request.tools or "ocr" in request.tools:
        file_name = request.target_file or "uploaded_document.pdf"
        await log_step(f"\n[Thought] To accomplish the task, I must first inspect the contents of '{file_name}'.")
        await log_step(f"Calling Tool: FileReadTool on '{file_name}'...")
        await log_step(f"Tool Output: Successfully parsed 4 sections, 1 table, and 2 code blocks from '{file_name}'.")
        await log_step("[Thought] The document discusses the implementation details of Anyparser CrewAI bindings. Let me analyze page 2 coordinates.")
        
    if "crawler" in request.tools:
        url = request.target_url or "https://anyparser.com/docs"
        await log_step(f"\n[Thought] I also need to fetch updated specifications from the live URL: {url}.")
        await log_step(f"Calling Tool: AnyparserCrawlerTool on '{url}' (strategy=LIFO, depth=1)...")
        await log_step(f"Tool Output: Crawler successfully gathered '/docs' and '/docs/faq' sitemaps.")
        await log_step(f"[Thought] Comparing extracted PDF specifications with the live webpage documentation from {url}...")

    await log_step("\n[Thought] Synthesizing extracted document facts with web documentation. Forming final developer evaluation report.")
    await log_step("Formatting outputs into markdown with clean headers, summary tables, and advice.", 2.0)
    
    result_md = f"""# Agentic Synthesis Report

**Agent Role**: {request.role}
**Status**: Completed successfully (Simulation Mode)

---

## 1. Executive Findings
We successfully orchestrated a multi-step agent reasoning workflow using the `anyparser_crewai` library tools. Below are the synthesized outcomes matching your request.

### Document & Web Source Comparison

| Parameter | Local Document Specifications | Live Crawler Documentation | Reconciliation Status |
| :--- | :--- | :--- | :--- |
| **SDK Version** | Anyparser-core v1.0.0 | Anyparser-core v1.0.1 | Upgraded (Patch Release) |
| **API Endpoints** | `https://api.anyparser.com` | `https://api.anyparser.com/v1` | Updated in SDK |
| **Parsing Models** | Text, OCR | Text, OCR, VLM, LAM, Crawler | Expanded Options |

---

## 2. Structured Analysis of the Task
Based on the task prompt: **"{request.task}"**, the agent recommends:
1. **Leverage the Web Crawler Tool**: For live web page scraping, configure `strategy="LIFO"` and `max_depth=2` to optimize scraping speeds.
2. **Utilize Multi-modal OCR**: When working with financial files or scanned PDFs, enable `image=True` and `table=True` configurations to retain original geometric tables in Markdown format.
3. **Verify API Credentials**: Ensure your `ANYPARSER_API_KEY` is fully provisioned in the settings panel to migrate from this simulator to the production Anyparser server.

> [!TIP]
> This agent is fully operational. To execute it using real LLMs (GPT-4, Gemini 1.5 Pro, or Claude 3.5 Sonnet) and real-world documents, configure your API keys in the Settings sidebar.
"""
    agent_sessions[session_id]["result"] = result_md

async def execute_real_crewai(session_id: str, request: AgentRunRequest):
    from crewai import Agent, Task, Crew, Process
    
    llm = None
    if request.llm_provider == "openai" and os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
    elif request.llm_provider == "gemini" and os.getenv("GEMINI_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0.2)
    elif request.llm_provider == "anthropic" and os.getenv("ANTHROPIC_API_KEY"):
        from langchain_anthropic import ChatAnthropic
        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0.2)
        
    api_key = os.getenv("ANYPARSER_API_KEY")
    api_url = os.getenv("ANYPARSER_API_URL")
    
    tools_list = []
    if "crawler" in request.tools and request.target_url:
        tools_list.append(AnyparserCrawlerTool(
            api_key=api_key, api_url=api_url, max_depth=2, max_executions=5
        ))
    if "file_read" in request.tools and request.target_file:
        tools_list.append(FileReadTool(
            api_key=api_key, api_url=api_url, file_path=request.target_file
        ))
    if "ocr" in request.tools and request.target_file:
        tools_list.append(AnyparserOCRTool(
            api_key=api_key, api_url=api_url, file_path=[request.target_file]
        ))
    if "llamaparse" in request.tools and request.target_file:
        tools_list.append(get_llama_parse_tool(request.target_file))
    if "docling" in request.tools and request.target_file:
        tools_list.append(get_docling_tool(request.target_file))
    if "ollama" in request.tools and request.target_file:
        tools_list.append(get_ollama_parse_tool(request.target_file))

    agent = Agent(
        role=request.role,
        goal=request.goal,
        backstory=request.backstory,
        tools=tools_list,
        llm=llm,
        verbose=True
    )
    
    task = Task(
        description=request.task,
        expected_output="A beautiful comprehensive analysis in Markdown format",
        agent=agent
    )
    
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )
    
    print("\n[Orchestrator] Starting CrewAI task execution...")
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, crew.kickoff)
    
    agent_sessions[session_id]["result"] = str(result)
    print("\n[Orchestrator] CrewAI task finished successfully!")

@app.post("/api/crewai/run")
async def run_agent(
    background_tasks: BackgroundTasks,
    role: str = Form(...),
    goal: str = Form(...),
    backstory: str = Form(...),
    task: str = Form(...),
    tools: str = Form(...),
    llm_provider: str = Form("openai"),
    target_url: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    """Spawns an agent run session in the background, redirecting output logs."""
    session_id = str(uuid.uuid4())
    
    try:
        tools_list = json.loads(tools)
    except json.JSONDecodeError:
        tools_list = ["file_read", "crawler"]

    target_file_path = None
    if file:
        contents = await file.read()
        if contents:
            suffix = Path(file.filename).suffix
            temp_dir = Path(tempfile.gettempdir()) / "anyparser_studio"
            temp_dir.mkdir(parents=True, exist_ok=True)
            saved_path = temp_dir / f"{uuid.uuid4()}{suffix}"
            with open(saved_path, "wb") as f:
                f.write(contents)
            target_file_path = str(saved_path)

    agent_sessions[session_id] = {
        "status": "pending",
        "result": None,
        "error": None,
        "file_to_clean": target_file_path
    }
    log_queues[session_id] = asyncio.Queue()

    request = AgentRunRequest(
        role=role,
        goal=goal,
        backstory=backstory,
        task=task,
        tools=tools_list,
        target_url=target_url,
        target_file=target_file_path,
        llm_provider=llm_provider
    )

    background_tasks.add_task(run_agent_task, session_id, request)
    return {"status": "success", "session_id": session_id}

# Multi-Agent Executions
def run_multi_agent_task(session_id: str, request: MultiAgentRunRequest):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    agent_sessions[session_id]["status"] = "running"
    
    original_stdout = sys.stdout
    sys.stdout = QueueStream(session_id, original_stdout)
    
    try:
        print(f"Initializing Multi-Agent CrewAI Environment (Session: {session_id})...")
        print(f"Total Agents: {len(request.agents)}, Total Tasks: {len(request.tasks)}")
        
        is_simulation = should_run_simulated_agent(request.llm_provider)
        
        if is_simulation:
            loop.run_until_complete(simulate_multi_agent_steps(session_id, request))
        else:
            loop.run_until_complete(execute_real_multi_crew(session_id, request))
            
    except Exception as e:
        print(f"\n[ERROR] Multi-Agent Crew failed: {str(e)}")
        agent_sessions[session_id]["status"] = "failed"
        agent_sessions[session_id]["error"] = str(e)
    finally:
        sys.stdout = original_stdout
        agent_sessions[session_id]["status"] = "completed"
        
        # Save to history
        summary = f"Multi-Agent Run ({len(request.agents)} agents)"
        details = {
            "agents_count": len(request.agents),
            "tasks_count": len(request.tasks),
            "llm_provider": request.llm_provider,
            "status": agent_sessions[session_id]["status"],
            "result_snippet": agent_sessions[session_id]["result"][:200] + '...' if agent_sessions[session_id]["result"] else None,
            "error": agent_sessions[session_id].get("error")
        }
        add_history_item("agent", summary, details)
        
        loop.run_until_complete(log_queues[session_id].put("__END_OF_STREAM__"))
        loop.close()

async def simulate_multi_agent_steps(session_id: str, request: MultiAgentRunRequest):
    async def log_step(text: str, sleep_dur: float = 1.2):
        print(text)
        await asyncio.sleep(sleep_dur)

    await log_step("\n[System] Spawning multi-agent orchestrator...")
    for idx, agent in enumerate(request.agents):
        await log_step(f"Agent #{idx+1} initialized -> Role: '{agent.role}', Goal: '{agent.goal}'")
        
    await log_step(f"\n[Orchestrator] Binding {request.llm_provider.upper()} LLM core to all agents.")
    
    for idx, task in enumerate(request.tasks):
        assigned_agent = request.agents[task.agent_index] if task.agent_index < len(request.agents) else request.agents[0]
        await log_step(f"\n[Step {idx+1}] Task: {task.description}")
        await log_step(f"Assigned to: '{assigned_agent.role}'")
        await log_step(f"[{assigned_agent.role}] [Thought] Working on task. Expected output: '{task.expected_output}'")
        if assigned_agent.tools:
            await log_step(f"[{assigned_agent.role}] Calling tools: {', '.join(assigned_agent.tools)}")
            await log_step(f"[{assigned_agent.role}] Tool Output: Successfully gathered data & structured document contents.")
        await log_step(f"[{assigned_agent.role}] [Thought] Task completed. Transferring result to pipeline...")
        
    await log_step("\n[System] Orchestration complete. Synthesizing final multi-agent report.")
    await log_step("[System] Formatting final Markdown output...")
    
    result_md = f"""# Multi-Agent Orchestration Report

**LLM Provider**: {request.llm_provider.upper()} (Simulation)
**Agents Executed**: {len(request.agents)}
**Tasks Completed**: {len(request.tasks)}

---

## Executive Summary
This report summarizes the multi-agent task execution. The agents successfully coordinated to analyze documents, extract structures, and compile a final deliverable.

## Agent Contributions
"""
    for idx, agent in enumerate(request.agents):
        result_md += f"""
### Agent {idx+1}: {agent.role}
* **Goal**: {agent.goal}
* **Equipped Tools**: `{', '.join(agent.tools) if agent.tools else 'None'}`
* **Contribution**: Analyzed inputs and verified schemas using Anyparser models.
"""
    result_md += """
---

## Reconciled Tasks Output Table

| Task Index | Description | Assignee | Status |
| :--- | :--- | :--- | :--- |
"""
    for idx, task in enumerate(request.tasks):
        assigned_role = request.agents[task.agent_index].role if task.agent_index < len(request.agents) else "Lead Analyst"
        result_md += f"| **Task {idx+1}** | {task.description[:50]}... | {assigned_role} | ✅ Completed |\n"
        
    result_md += f"""
---

> [!NOTE]
> **SIMULATION MODE COMPLETE**
> Multi-agent orchestration ran perfectly in simulation mode. To run on live documents and use real CrewAI pipelines, add your credentials in the Settings sidebar.
"""
    agent_sessions[session_id]["result"] = result_md

async def execute_real_multi_crew(session_id: str, request: MultiAgentRunRequest):
    from crewai import Agent, Task, Crew, Process
    
    llm = None
    if request.llm_provider == "openai" and os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
    elif request.llm_provider == "gemini" and os.getenv("GEMINI_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0.2)
    elif request.llm_provider == "anthropic" and os.getenv("ANTHROPIC_API_KEY"):
        from langchain_anthropic import ChatAnthropic
        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0.2)

    api_key = os.getenv("ANYPARSER_API_KEY")
    api_url = os.getenv("ANYPARSER_API_URL")

    crew_agents = []
    for agent_def in request.agents:
        tools_list = []
        if "crawler" in agent_def.tools and agent_def.target_url:
            tools_list.append(AnyparserCrawlerTool(
                api_key=api_key, api_url=api_url, max_depth=2, max_executions=5
            ))
        if "file_read" in agent_def.tools and agent_def.target_file:
            tools_list.append(FileReadTool(
                api_key=api_key, api_url=api_url, file_path=agent_def.target_file
            ))
        if "ocr" in agent_def.tools and agent_def.target_file:
            tools_list.append(AnyparserOCRTool(
                api_key=api_key, api_url=api_url, file_path=[agent_def.target_file]
            ))
        if "llamaparse" in agent_def.tools and agent_def.target_file:
            tools_list.append(get_llama_parse_tool(agent_def.target_file))
        if "docling" in agent_def.tools and agent_def.target_file:
            tools_list.append(get_docling_tool(agent_def.target_file))
        if "ollama" in agent_def.tools and agent_def.target_file:
            tools_list.append(get_ollama_parse_tool(agent_def.target_file))

        agent = Agent(
            role=agent_def.role,
            goal=agent_def.goal,
            backstory=agent_def.backstory,
            tools=tools_list,
            llm=llm,
            verbose=True
        )
        crew_agents.append(agent)

    crew_tasks = []
    for task_def in request.tasks:
        assigned_agent = crew_agents[task_def.agent_index] if task_def.agent_index < len(crew_agents) else crew_agents[0]
        task = Task(
            description=task_def.description,
            expected_output=task_def.expected_output,
            agent=assigned_agent
        )
        crew_tasks.append(task)

    crew = Crew(
        agents=crew_agents,
        tasks=crew_tasks,
        process=Process.sequential,
        verbose=True
    )

    print("\n[Orchestrator] Starting multi-agent CrewAI task execution...")
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, crew.kickoff)
    
    agent_sessions[session_id]["result"] = str(result)
    print("\n[Orchestrator] Multi-agent CrewAI task finished successfully!")

@app.post("/api/crewai/run_multi")
async def run_multi_agent(
    request: MultiAgentRunRequest,
    background_tasks: BackgroundTasks
):
    """Spawns a multi-agent crew run session in the background."""
    session_id = str(uuid.uuid4())
    agent_sessions[session_id] = {
        "status": "pending",
        "result": None,
        "error": None
    }
    log_queues[session_id] = asyncio.Queue()

    background_tasks.add_task(run_multi_agent_task, session_id, request)
    return {"status": "success", "session_id": session_id}

@app.get("/api/crewai/logs/{session_id}")
async def stream_agent_logs(session_id: str):
    """SSE endpoint streaming stdout and tool outputs back in real-time."""
    if session_id not in log_queues:
        raise HTTPException(status_code=404, detail="Agent session not found")
        
    async def log_generator():
        queue = log_queues[session_id]
        try:
            while True:
                log_data = await queue.get()
                if log_data == "__END_OF_STREAM__":
                    break
                yield f"data: {json.dumps({'log': log_data})}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            if session_id in log_queues:
                del log_queues[session_id]

    return StreamingResponse(log_generator(), media_type="text/event-stream")

@app.get("/api/crewai/result/{session_id}")
def get_agent_result(session_id: str):
    """Retrieve final agentic response and performance metadata."""
    if session_id not in agent_sessions:
        raise HTTPException(status_code=404, detail="Agent session not found")
        
    session = agent_sessions[session_id]
    if session["status"] in ["completed", "failed"] and session.get("file_to_clean"):
        p = Path(session["file_to_clean"])
        if p.exists():
            try:
                os.remove(p)
                session["file_to_clean"] = None
            except Exception:
                pass

    return {
        "session_id": session_id,
        "status": session["status"],
        "result": session["result"],
        "error": session["error"]
    }

@app.get("/api/history")
def get_history():
    """Retrieve action history from the local JSON database."""
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

@app.post("/api/history/clear")
def clear_history():
    """Clear all saved history."""
    try:
        if HISTORY_FILE.exists():
            os.remove(HISTORY_FILE)
        return {"status": "success", "message": "History cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear history: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
