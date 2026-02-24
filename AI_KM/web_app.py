"""
Web UI Application for Document Intelligence Orchestrator
Provides an interactive chatbot interface for enterprise knowledge management
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import uuid

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from pydantic import BaseModel
import uvicorn

from orchestrator.main import DocumentIntelligenceOrchestrator
from orchestrator.config import OrchestratorConfig

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for API
class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    confidence: float
    citations: List[str]
    sources_used: List[str]
    notable_gaps: List[str]
    next_actions: List[str]
    intent_type: str
    processing_time: float
    message_id: str
    timestamp: datetime

class ConnectionManager:
    """Manages WebSocket connections for real-time chat"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")
    
    async def send_message(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(json.dumps(message))
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            await connection.send_text(json.dumps(message))

# Initialize FastAPI app
app = FastAPI(
    title="Document Intelligence Orchestrator - Chat Interface",
    description="Interactive chatbot for enterprise knowledge management",
    version="1.0.0"
)

# Initialize connection manager
manager = ConnectionManager()

# Initialize orchestrator
try:
    config = OrchestratorConfig(
        min_retrieval_candidates=6,
        top_passages=5,
        max_response_words=200,
        min_confidence_threshold=0.5
    )
    orchestrator = DocumentIntelligenceOrchestrator(config)
    logger.info("Document Intelligence Orchestrator initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize orchestrator: {e}")
    # Create a minimal fallback orchestrator
    from orchestrator.config import OrchestratorConfig as BaseConfig
    config = BaseConfig()
    orchestrator = DocumentIntelligenceOrchestrator(config)

# Create templates and static directories
templates_dir = Path("templates")
static_dir = Path("static")
templates_dir.mkdir(exist_ok=True)
static_dir.mkdir(exist_ok=True)

# Setup Jinja2 templates
templates = Jinja2Templates(directory=str(templates_dir))

# Mount static files
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Chat history storage (in production, use a proper database)
chat_sessions: Dict[str, List[Dict[str, Any]]] = {}

@app.get("/", response_class=HTMLResponse)
async def chat_interface(request: Request):
    """Serve the main chat interface"""
    return templates.TemplateResponse("chat.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(message: ChatMessage, background_tasks: BackgroundTasks):
    """Process chat message and return response"""
    
    try:
        # Generate unique message ID
        message_id = str(uuid.uuid4())
        session_id = message.session_id or str(uuid.uuid4())
        
        # Process query with orchestrator
        start_time = datetime.now()
        result = await orchestrator.process_query(message.message)
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Create response
        response = ChatResponse(
            response=result.answer or "I couldn't find sufficient information to answer your query.",
            confidence=result.confidence,
            citations=result.citations,
            sources_used=result.sources_used,
            notable_gaps=result.notable_gaps,
            next_actions=result.next_actions,
            intent_type=result.intent_type.value,
            processing_time=processing_time,
            message_id=message_id,
            timestamp=datetime.now()
        )
        
        # Store in chat history
        if session_id not in chat_sessions:
            chat_sessions[session_id] = []
        
        chat_sessions[session_id].extend([
            {
                "type": "user",
                "content": message.message,
                "timestamp": start_time,
                "message_id": message_id + "_user"
            },
            {
                "type": "assistant",
                "content": response.response,
                "confidence": response.confidence,
                "citations": response.citations,
                "sources_used": response.sources_used,
                "intent_type": response.intent_type,
                "timestamp": datetime.now(),
                "message_id": message_id
            }
        ])
        
        # Log the interaction
        background_tasks.add_task(log_interaction, message.message, response)
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing chat message: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.get("/api/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    history = chat_sessions.get(session_id, [])
    return {"session_id": session_id, "messages": history}

@app.delete("/api/chat/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session"""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    return {"message": "Chat history cleared"}

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(websocket, client_id)
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process the message
            try:
                result = await orchestrator.process_query(message_data["message"])
                
                response = {
                    "type": "response",
                    "message_id": str(uuid.uuid4()),
                    "response": result.answer or "I couldn't find sufficient information.",
                    "confidence": result.confidence,
                    "citations": result.citations,
                    "sources_used": result.sources_used,
                    "intent_type": result.intent_type.value,
                    "timestamp": datetime.now().isoformat()
                }
                
                # Send response back to client
                await manager.send_message(client_id, response)
                
            except Exception as e:
                error_response = {
                    "type": "error",
                    "message": f"Error processing query: {str(e)}",
                    "timestamp": datetime.now().isoformat()
                }
                await manager.send_message(client_id, error_response)
                
    except WebSocketDisconnect:
        manager.disconnect(client_id)

async def log_interaction(query: str, response: ChatResponse):
    """Log chat interaction for analytics"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "response_length": len(response.response),
        "confidence": response.confidence,
        "intent_type": response.intent_type,
        "processing_time": response.processing_time,
        "sources_count": len(response.sources_used)
    }
    
    # In production, store in proper analytics system
    logger.info(f"Chat interaction: {json.dumps(log_entry)}")

if __name__ == "__main__":
    uvicorn.run(
        "web_app:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
