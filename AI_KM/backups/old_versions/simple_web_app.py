#!/usr/bin/env python3
"""
Simple working web app for the Document Intelligence Chatbot
"""
import os
import sys
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# FastAPI imports
try:
    from fastapi import FastAPI, Request, HTTPException
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.staticfiles import StaticFiles
    from fastapi.templating import Jinja2Templates
    from pydantic import BaseModel
except ImportError:
    print("❌ FastAPI not installed. Installing...")
    os.system("pip install fastapi uvicorn jinja2")
    from fastapi import FastAPI, Request, HTTPException
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.staticfiles import StaticFiles
    from fastapi.templating import Jinja2Templates
    from pydantic import BaseModel

# Initialize FastAPI app
app = FastAPI(
    title="Document Intelligence Chatbot",
    description="AI-powered document search and Q&A system",
    version="1.0.0"
)

# Mount static files
if (project_root / "static").exists():
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
if (project_root / "templates").exists():
    templates = Jinja2Templates(directory="templates")

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    confidence: float = 0.8
    sources: List[Dict[str, Any]] = []
    session_id: str
    timestamp: str

class SimpleDocumentSearch:
    """Simple document search using the knowledge base"""
    
    def __init__(self):
        self.knowledge_base = self.load_knowledge_base()
    
    def load_knowledge_base(self) -> Dict[str, Any]:
        """Load the knowledge base from JSON file"""
        kb_file = project_root / "knowledge_base" / "knowledge_base.json"
        
        if kb_file.exists():
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading knowledge base: {e}")
        
        return {"documents": [], "metadata": {}}
    
    def search_documents(self, query: str) -> List[Dict[str, Any]]:
        """Simple text-based search through documents"""
        if not self.knowledge_base.get("documents"):
            return []
        
        query_lower = query.lower()
        results = []
        
        for doc in self.knowledge_base["documents"]:
            # Simple keyword matching
            content = doc.get("content", "").lower()
            title = doc.get("title", "").lower()
            
            score = 0
            query_words = query_lower.split()
            
            for word in query_words:
                if word in content:
                    score += content.count(word) * 2
                if word in title:
                    score += title.count(word) * 3
            
            if score > 0:
                results.append({
                    "document": doc,
                    "score": score,
                    "title": doc.get("title", "Unknown"),
                    "source": doc.get("source", ""),
                    "content_preview": content[:300] + "..." if len(content) > 300 else content
                })
        
        # Sort by score and return top results
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:3]
    
    def generate_response(self, query: str, search_results: List[Dict]) -> str:
        """Generate a clean, user-friendly response"""
        if not search_results:
            return """**No documents found**

I couldn't find any documents matching your query. Try asking about:
• Cost savings or financial information
• Infrastructure issues or MWAA upgrades  
• DAGs and upgrade plans
• Operations and roadmaps"""

        # Generate clean response
        response_parts = []
        query_lower = query.lower()
        
        # Direct answer for specific questions
        top_result = search_results[0]
        doc_title = top_result["title"]
        
        if any(word in query_lower for word in ["how many", "count", "number", "pending"]):
            response_parts.append(f"**💬 Answer:** I found relevant information in the **{doc_title}** document. To get the exact count you're looking for, you'll need to open this document as it likely contains the specific numbers in tables or lists.")
        elif any(word in query_lower for word in ["cost", "savings", "budget"]):
            response_parts.append(f"**💬 Answer:** Found cost-related information in **{doc_title}**. This document should contain the financial details you're looking for.")
        elif "infrastructure" in query_lower:
            response_parts.append(f"**💬 Answer:** Found infrastructure information in **{doc_title}**. This document likely contains current status and issue details.")
        else:
            response_parts.append(f"**💬 Answer:** Found relevant information in **{doc_title}**.")
        
        response_parts.append("")
        
        # Clean document list
        response_parts.append("**📂 Documents found:**")
        response_parts.append("")
        
        for i, result in enumerate(search_results, 1):
            doc = result["document"]
            title = result["title"]
            
            # File type and size
            file_type = doc.get("file_type", "").replace(".", "").upper()
            file_size = doc.get("metadata", {}).get("file_size", 0)
            size_mb = file_size / (1024 * 1024) if file_size > 0 else 0
            
            # Simple icon
            if file_type in ["XLSX", "XLS"]:
                icon = "📊"
            elif file_type in ["DOCX", "DOC"]:
                icon = "📝"
            elif file_type in ["PPTX", "PPT"]:
                icon = "🎯"
            else:
                icon = "📄"
            
            response_parts.append(f"**{i}. {icon} {title}**")
            if size_mb > 0.1:
                response_parts.append(f"   {file_type} file ({size_mb:.1f}MB)")
            else:
                response_parts.append(f"   {file_type} file")
            response_parts.append("")
        
        # Simple next step
        response_parts.append("**🚀 Next step:**")
        response_parts.append(f"Open the **{doc_title}** document to find the specific details you need.")
        
        return "\\n".join(response_parts)

# Initialize document search
doc_search = SimpleDocumentSearch()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main chat interface"""
    if not (project_root / "templates" / "chat.html").exists():
        return HTMLResponse(
            content=create_simple_html(),
            status_code=200
        )
    
    return templates.TemplateResponse("chat.html", {"request": request})

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(chat_request: ChatRequest):
    """Handle chat requests"""
    try:
        query = chat_request.message.strip()
        
        if not query:
            raise HTTPException(status_code=400, detail="Empty message")
        
        # Search documents
        search_results = doc_search.search_documents(query)
        
        # Generate response
        response_text = doc_search.generate_response(query, search_results)
        
        # Prepare sources
        sources = []
        for result in search_results:
            sources.append({
                "title": result["title"],
                "source": result["source"],
                "score": result["score"]
            })
        
        return ChatResponse(
            response=response_text,
            confidence=0.8 if search_results else 0.3,
            sources=sources,
            session_id=chat_request.session_id or "simple_session",
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        print(f"Chat error: {e}")
        return ChatResponse(
            response=f"I encountered an error while processing your request: {str(e)}. Please try again.",
            confidence=0.0,
            sources=[],
            session_id=chat_request.session_id or "error_session",
            timestamp=datetime.now().isoformat()
        )

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    kb_loaded = bool(doc_search.knowledge_base.get("documents"))
    doc_count = len(doc_search.knowledge_base.get("documents", []))
    
    return {
        "status": "healthy",
        "knowledge_base_loaded": kb_loaded,
        "document_count": doc_count,
        "timestamp": datetime.now().isoformat()
    }

def create_simple_html() -> str:
    """Create a simple HTML interface if templates don't exist"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Document Intelligence Chatbot</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
            .chat-container { border: 1px solid #ddd; height: 400px; overflow-y: auto; padding: 10px; margin: 10px 0; }
            .input-container { display: flex; gap: 10px; }
            input[type="text"] { flex: 1; padding: 10px; border: 1px solid #ddd; }
            button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
            button:hover { background: #0056b3; }
            .message { margin: 10px 0; padding: 10px; }
            .user { background: #e3f2fd; text-align: right; }
            .bot { background: #f5f5f5; }
        </style>
    </head>
    <body>
        <h1>🤖 Document Intelligence Chatbot</h1>
        <p>Ask questions about your documents!</p>
        
        <div class="chat-container" id="chat-container"></div>
        
        <div class="input-container">
            <input type="text" id="message-input" placeholder="Ask about your documents..." onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">Send</button>
        </div>
        
        <script>
            async function sendMessage() {
                const input = document.getElementById('message-input');
                const message = input.value.trim();
                if (!message) return;
                
                addMessage(message, 'user');
                input.value = '';
                
                try {
                    const response = await fetch('/api/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: message })
                    });
                    
                    const data = await response.json();
                    addMessage(data.response, 'bot');
                } catch (error) {
                    addMessage('Error: Could not get response', 'bot');
                }
            }
            
            function addMessage(text, sender) {
                const container = document.getElementById('chat-container');
                const div = document.createElement('div');
                div.className = `message ${sender}`;
                div.innerHTML = text.replace(/\\n/g, '<br>');
                container.appendChild(div);
                container.scrollTop = container.scrollHeight;
            }
            
            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
            
            // Initial message
            addMessage('Hello! I can help you search your document knowledge base. What would you like to know?', 'bot');
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Simple Document Intelligence Chatbot...")
    print("📚 Knowledge Base Status:")
    
    kb_count = len(doc_search.knowledge_base.get("documents", []))
    print(f"   Documents loaded: {kb_count}")
    
    if kb_count > 0:
        print("✅ Ready to answer questions about your documents!")
    else:
        print("⚠️  No documents found. Run training first: python working_train.py Z:/knowledgebase/")
    
    print("🌐 Starting web server on http://127.0.0.1:8082")
    
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8082, 
        log_level="info"
    )
