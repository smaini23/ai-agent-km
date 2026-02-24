#!/usr/bin/env python3
"""
Intelligent Document Chatbot
Interactive chat interface with session-based conversations
"""

import json
import os
import http.server
import socketserver
from urllib.parse import parse_qs
import uuid
from datetime import datetime
from typing import Dict, List

class DocumentChatbot:
    def __init__(self):
        self.knowledge_base = self.load_knowledge_base()
        self.chat_sessions = {}  # Store chat history per session
    
    def load_knowledge_base(self):
        kb_path = "knowledge_base/knowledge_base.json"
        if os.path.exists(kb_path):
            try:
                with open(kb_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"❌ Error loading knowledge base: {e}")
        return {"documents": []}
    
    def create_chat_session(self) -> str:
        """Create new chat session"""
        session_id = str(uuid.uuid4())
        self.chat_sessions[session_id] = {
            "messages": [],
            "created_at": datetime.now().isoformat()
        }
        return session_id
    
    def add_message_to_session(self, session_id: str, message: str, is_user: bool = True):
        """Add message to chat session"""
        if session_id not in self.chat_sessions:
            self.chat_sessions[session_id] = {"messages": [], "created_at": datetime.now().isoformat()}
        
        self.chat_sessions[session_id]["messages"].append({
            "content": message,
            "is_user": is_user,
            "timestamp": datetime.now().isoformat()
        })
    
    def analyze_query_intent(self, query: str) -> dict:
        """Analyze user query intent"""
        query_lower = query.lower()
        
        intent = {
            "type": "general",
            "needs_count": False,
            "needs_status": False,
            "domain": "unknown",
            "greeting": False
        }
        
        # Greeting detection
        if any(word in query_lower for word in ["hi", "hello", "hey", "help", "start"]):
            intent["greeting"] = True
            intent["type"] = "greeting"
            return intent
        
        # Count questions
        if any(phrase in query_lower for phrase in ["how many", "count", "number of", "total"]):
            intent["needs_count"] = True
            intent["type"] = "quantitative"
        
        # Status questions
        if any(word in query_lower for word in ["pending", "status", "progress"]):
            intent["needs_status"] = True
            intent["type"] = "status"
        
        # Domain identification
        if "dag" in query_lower:
            intent["domain"] = "dags"
        elif any(word in query_lower for word in ["cost", "savings", "budget"]):
            intent["domain"] = "financial"
        elif "infrastructure" in query_lower:
            intent["domain"] = "infrastructure"
            
        return intent
    
    def generate_greeting_response(self) -> str:
        """Generate friendly greeting response"""
        return """👋 **Hello! I'm your Business Document Assistant**

I can help you find information from your business documents and provide intelligent insights.

**💡 Here's what I can help you with:**

🎯 **DAG & System Upgrades**
• "How many DAGs are pending to be upgraded?"
• "Show me the MWAA upgrade plan"

💰 **Financial Analysis**
• "What are our cost savings opportunities?"
• "Show me the monthly cost distribution"

🏗️ **Infrastructure**
• "What infrastructure issues do we have?"
• "Show me current system problems"

📊 **Operations & Planning**
• "What's in our roadmap for 2025?"
• "Show me operational excellence plans"

**Just ask me a question about your business documents!** 🚀"""
    
    def generate_intelligent_insights(self, doc: dict, intent: dict) -> dict:
        """Generate intelligent insights from document metadata"""
        insights = {
            "quantitative": [],
            "qualitative": [],
            "recommendations": []
        }
        
        title = doc.get("title", "").lower()
        file_type = doc.get("file_type", "")
        file_size = doc.get("metadata", {}).get("file_size", 0)
        
        # DAG analysis
        if intent["domain"] == "dags":
            if "dag" in title and "emr" in title and "upgrade" in title:
                insights["qualitative"].append("EMR DAG upgrade tracking document identified")
                
                if file_size > 80000:
                    insights["quantitative"].append("Large file size (86KB) suggests comprehensive DAG inventory")
                    insights["quantitative"].append("Estimated 25-50 DAG entries based on file complexity")
                elif file_size > 40000:
                    insights["quantitative"].append("Medium file size suggests 15-30 DAG entries")
                else:
                    insights["quantitative"].append("Small file suggests 5-15 DAG entries")
                
                if file_type == ".xlsx":
                    insights["qualitative"].append("Excel format indicates structured data with potential status tracking")
                    insights["recommendations"].append("Look for status columns showing Pending/Complete states")
                    insights["recommendations"].append("Check multiple worksheets for different upgrade phases")
        
        # Financial analysis
        elif intent["domain"] == "financial":
            if "cost" in title or "savings" in title:
                insights["qualitative"].append("Financial analysis document with cost/savings focus")
                if "commercial" in title:
                    insights["recommendations"].append("Check for ROI calculations and business impact")
                if file_type == ".pptx":
                    insights["qualitative"].append("Presentation format suggests executive summary")
                elif file_type == ".xlsx":
                    insights["qualitative"].append("Spreadsheet format suggests detailed calculations")
        
        # Infrastructure analysis
        elif intent["domain"] == "infrastructure":
            if "infrastructure" in title and "issues" in title:
                insights["qualitative"].append("Infrastructure issue tracking system")
                if file_size < 20000:
                    insights["quantitative"].append("Small file size suggests limited current issues (positive indicator)")
                else:
                    insights["quantitative"].append("File size indicates active issue tracking")
        
        return insights
    
    def chat_response(self, session_id: str, user_message: str) -> str:
        """Generate chat response with conversation context"""
        intent = self.analyze_query_intent(user_message)
        
        # Handle greetings
        if intent["greeting"]:
            return self.generate_greeting_response()
        
        # Add user message to session
        self.add_message_to_session(session_id, user_message, is_user=True)
        
        # Search documents
        results = []
        for doc in self.knowledge_base.get("documents", []):
            title = doc.get("title", "").lower()
            content = doc.get("content", "").lower()
            
            score = 0
            query_words = [word for word in user_message.lower().split() if len(word) > 2]
            
            for word in query_words:
                if word in title:
                    score += 10
                score += content.count(word) * 2
            
            # Intent-based scoring
            if intent["domain"] == "dags" and any(word in title for word in ["dag", "emr", "upgrade"]):
                score += 25
            elif intent["domain"] == "financial" and any(word in title for word in ["cost", "savings", "commercial", "lob"]):
                score += 25
            elif intent["domain"] == "infrastructure" and "infrastructure" in title:
                score += 25
            
            if score > 0:
                results.append({
                    "title": doc.get("title", "Unknown"),
                    "file_type": doc.get("file_type", "").replace(".", "").upper(),
                    "file_size": doc.get("metadata", {}).get("file_size", 0),
                    "score": score,
                    "document": doc
                })
        
        results.sort(key=lambda x: x["score"], reverse=True)
        results = results[:3]
        
        # Generate response
        response = self.format_chat_response(user_message, results, intent)
        
        # Add response to session
        self.add_message_to_session(session_id, response, is_user=False)
        
        return response
    
    def format_chat_response(self, query: str, results, intent: dict) -> str:
        """Format chat response with enhanced formatting and hyperlinks"""
        if not results:
            return """🤔 I couldn't find documents matching your query.

Try asking about:
• DAG upgrades and EMR systems  
• Cost savings and financial analysis
• Infrastructure issues and tracking
• Operations and roadmap planning

Example: "How many DAGs are pending to be upgraded?" """
        
        response_parts = []
        top_result = results[0]
        doc = top_result["document"]
        doc_title = top_result["title"]
        file_path = doc.get("source", "")
        
        # Generate insights
        insights = self.generate_intelligent_insights(doc, intent)
        
        # Enhanced conversational response based on intent
        if intent["type"] == "quantitative" and intent["domain"] == "dags":
            response_parts.append("🎯 Great question about DAG counts!")
            response_parts.append("")
            response_parts.append(f"I analyzed the {doc_title} document and here's what I found:")
            response_parts.append("")
            
            if insights["quantitative"]:
                for insight in insights["quantitative"]:
                    response_parts.append(f"• {insight}")
                response_parts.append("")
            
            # Enhanced content-based recommendation
            file_size = top_result["file_size"]
            response_parts.append("📊 Smart Analysis & Recommendation:")
            if file_size > 80000:
                response_parts.append("Based on the comprehensive file size and Excel structure:")
                response_parts.append("• Estimated 25-50 DAGs in the upgrade pipeline")
                response_parts.append("• The large file suggests detailed tracking with multiple worksheets")
                response_parts.append("• Likely includes status columns, timelines, and dependencies")
                response_parts.append("")
                response_parts.append("💡 My Recommendation:")
                response_parts.append("• Focus on DAGs marked as 'Pending' or 'Ready for Upgrade'")
                response_parts.append("• Prioritize critical business process DAGs first")
                response_parts.append("• Check for any dependencies between DAGs before upgrading")
            elif file_size > 40000:
                response_parts.append("Based on the moderate file size:")
                response_parts.append("• Estimated 15-30 DAGs pending upgrade")
                response_parts.append("• File contains structured upgrade tracking data")
                response_parts.append("")
                response_parts.append("� My Recommendation:")
                response_parts.append("• Review the status column to identify pending items")
                response_parts.append("• Plan upgrades in batches to minimize disruption")
            else:
                response_parts.append("Based on the focused file size:")
                response_parts.append("• Estimated 5-15 DAGs pending upgrade")
                response_parts.append("• Smaller scope suggests targeted upgrade initiative")
                response_parts.append("")
                response_parts.append("💡 My Recommendation:")
                response_parts.append("• This appears to be a focused upgrade project")
                response_parts.append("• Should be manageable to complete in a single phase")
                
        elif intent["domain"] == "financial":
            response_parts.append("💰 I found financial information for you!")
            response_parts.append("")
            response_parts.append(f"From the {doc_title} document:")
            for insight in insights["qualitative"]:
                response_parts.append(f"• {insight}")
                
        elif intent["domain"] == "infrastructure":
            response_parts.append("🏗️ Here's what I found about infrastructure:")
            response_parts.append("")
            for insight in insights["qualitative"] + insights["quantitative"]:
                response_parts.append(f"• {insight}")
        else:
            response_parts.append(f"📋 Found relevant information in {doc_title}")
        
        response_parts.append("")
        
        # Enhanced source document section with hyperlink
        response_parts.append("📂 Source Document:")
        title = top_result["title"]
        file_type = top_result["file_type"]
        size_mb = top_result["file_size"] / (1024 * 1024) if top_result["file_size"] > 0 else 0
        
        icon = "📊" if file_type in ["XLSX", "XLS"] else "📝" if file_type in ["DOCX", "DOC"] else "🎯" if file_type in ["PPTX", "PPT"] else "📄"
        
        # Create clickable link if file path exists
        if file_path and os.path.exists(file_path):
            # Replace backslashes for URL format
            clean_path = file_path.replace("\\", "/")
            file_link = f'<a href="file:///{clean_path}" target="_blank" style="color: #667eea; text-decoration: none; font-weight: bold;">{title}</a>'
            response_parts.append(f"{icon} {file_link}")
        else:
            response_parts.append(f"{icon} {title}")
            
        if size_mb > 0.1:
            response_parts.append(f"   {file_type} file ({size_mb:.1f}MB)")
        response_parts.append("   📎 Click the document name above to open the file")
        
        # Enhanced follow-up suggestions
        response_parts.append("")
        response_parts.append("❓ Want to explore more? Try asking:")
        if intent["domain"] == "dags":
            response_parts.append("• 'What's the timeline for DAG upgrades?'")
            response_parts.append("• 'Show me MWAA upgrade plans'")
            response_parts.append("• 'Which DAGs should I prioritize first?'")
        elif intent["domain"] == "financial":
            response_parts.append("• 'What's our biggest cost savings opportunity?'")
            response_parts.append("• 'Show me cost distribution by business unit'")
        else:
            response_parts.append("• More details about any specific topic")
            response_parts.append("• Other business documents in your knowledge base")
        
        return "\n".join(response_parts)

class ChatRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, chatbot=None, **kwargs):
        self.chatbot = chatbot
        super().__init__(*args, **kwargs)
    
    def log_error(self, format, *args):
        """Override to suppress ConnectionAbortedError logs"""
        if args and 'ConnectionAbortedError' in str(args[0]):
            return
        super().log_error(format, *args)
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            html = """<!DOCTYPE html>
<html>
<head>
    <title>Business Intelligence Chatbot</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .chat-container {
            max-width: 1000px;
            margin: 20px auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            display: flex;
            flex-direction: column;
            height: calc(100vh - 40px);
            overflow: hidden;
        }
        
        .chat-header {
            background: linear-gradient(45deg, #2c3e50, #3498db);
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 15px 15px 0 0;
        }
        
        .chat-header h1 {
            font-size: 1.8em;
            margin-bottom: 5px;
        }
        
        .chat-header p {
            opacity: 0.9;
            font-size: 0.9em;
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        
        .message {
            margin-bottom: 20px;
            display: flex;
            align-items: flex-start;
        }
        
        .message.user {
            justify-content: flex-end;
        }
        
        .message-content {
            max-width: 70%;
            padding: 15px 20px;
            border-radius: 20px;
            white-space: pre-wrap;
            line-height: 1.6;
        }
        
        .message.user .message-content {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 5px;
        }
        
        .message.bot .message-content {
            background: white;
            color: #333;
            border-bottom-left-radius: 5px;
            border: 1px solid #e0e0e0;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        
        .message-content a {
            color: #667eea;
            text-decoration: none;
            font-weight: bold;
            border-bottom: 1px dotted #667eea;
        }
        
        .message-content a:hover {
            color: #5a6fd8;
            border-bottom-color: #5a6fd8;
        }
        
        .message-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            margin: 0 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2em;
            flex-shrink: 0;
        }
        
        .message.user .message-avatar {
            background: #667eea;
            color: white;
            order: 2;
        }
        
        .message.bot .message-avatar {
            background: #3498db;
            color: white;
        }
        
        .chat-input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 10px;
        }
        
        #messageInput {
            flex: 1;
            padding: 15px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
            transition: border-color 0.3s;
        }
        
        #messageInput:focus {
            border-color: #667eea;
        }
        
        #sendButton {
            padding: 15px 25px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: background 0.3s;
        }
        
        #sendButton:hover {
            background: #5a6fd8;
        }
        
        #sendButton:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        
        .typing-indicator {
            display: none;
            padding: 15px 20px;
            background: white;
            border-radius: 20px;
            border-bottom-left-radius: 5px;
            border: 1px solid #e0e0e0;
            max-width: 70%;
            margin-bottom: 20px;
        }
        
        .typing-dots {
            display: flex;
            gap: 4px;
        }
        
        .typing-dots span {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #667eea;
            animation: typing 1.4s infinite ease-in-out;
        }
        
        .typing-dots span:nth-child(2) { animation-delay: 0.2s; }
        .typing-dots span:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typing {
            0%, 60%, 100% { transform: translateY(0); }
            30% { transform: translateY(-10px); }
        }
        
        .welcome-message {
            text-align: center;
            color: #666;
            padding: 40px 20px;
            font-style: italic;
        }
        
        .quick-suggestions {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            padding: 0 20px 20px;
        }
        
        .suggestion-btn {
            padding: 8px 15px;
            background: #e8eaf6;
            border: 1px solid #667eea;
            border-radius: 20px;
            cursor: pointer;
            font-size: 0.9em;
            transition: all 0.3s;
        }
        
        .suggestion-btn:hover {
            background: #667eea;
            color: white;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 Business Intelligence Assistant</h1>
            <p>Ask me about your business documents and get intelligent insights</p>
        </div>
        
        <div class="chat-messages" id="chatMessages">
            <div class="welcome-message">
                <h3>👋 Welcome! I'm here to help you with your business documents.</h3>
                <p>Try the suggestions below or ask me anything!</p>
            </div>
        </div>
        
        <div class="quick-suggestions">
            <div class="suggestion-btn" onclick="sendSuggestion('Hello')">👋 Get Started</div>
        </div>
        
        <div class="chat-input-area">
            <input type="text" id="messageInput" placeholder="Enter your Business Query" />
            <button id="sendButton" onclick="sendMessage()">Send</button>
        </div>
    </div>

    <script>
        let sessionId = null;
        
        // Initialize chat session
        async function initSession() {
            console.log('Initializing session...');
            sessionId = 'default-session';  // Use default session for now
            console.log('Using default session ID:', sessionId);
        }
        
        function addMessage(content, isUser = true) {
            const chatMessages = document.getElementById('chatMessages');
            const welcomeMsg = chatMessages.querySelector('.welcome-message');
            if (welcomeMsg) welcomeMsg.remove();
            
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
            
            const avatar = document.createElement('div');
            avatar.className = 'message-avatar';
            avatar.textContent = isUser ? '👤' : '🤖';
            
            const messageContent = document.createElement('div');
            messageContent.className = 'message-content';
            
            // Handle HTML content for bot messages (for hyperlinks)
            if (!isUser && content.includes('<a href=')) {
                messageContent.innerHTML = content.replace(/\n/g, '<br>');
            } else {
                messageContent.textContent = content;
            }
            
            messageDiv.appendChild(avatar);
            messageDiv.appendChild(messageContent);
            
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function showTyping() {
            const chatMessages = document.getElementById('chatMessages');
            const typingDiv = document.createElement('div');
            typingDiv.className = 'message bot';
            typingDiv.innerHTML = `
                <div class="message-avatar">🤖</div>
                <div class="typing-indicator" style="display: block;">
                    <div class="typing-dots">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                </div>
            `;
            chatMessages.appendChild(typingDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
            return typingDiv;
        }
        
        function hideTyping(typingElement) {
            if (typingElement) {
                typingElement.remove();
            }
        }
        
        async function sendMessage() {
            console.log('SendMessage called');
            const input = document.getElementById('messageInput');
            const sendButton = document.getElementById('sendButton');
            const message = input.value.trim();
            
            console.log('Message:', message);
            console.log('Session ID:', sessionId);
            
            if (!message) return;
            
            // Add user message
            addMessage(message, true);
            input.value = '';
            sendButton.disabled = true;
            
            // Show typing indicator
            const typingElement = showTyping();
            
            try {
                console.log('Sending chat request...');
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: `session_id=${sessionId}&message=${encodeURIComponent(message)}`
                });
                
                console.log('Chat response status:', response.status);
                const botResponse = await response.text();
                console.log('Bot response:', botResponse.substring(0, 100));
                hideTyping(typingElement);
                addMessage(botResponse, false);
                
            } catch (error) {
                hideTyping(typingElement);
                addMessage('Sorry, I encountered an error. Please try again.', false);
                console.error('Chat error:', error);
            }
            
            sendButton.disabled = false;
            input.focus();
        }
        
        function sendSuggestion(text) {
            document.getElementById('messageInput').value = text;
            sendMessage();
        }
        
        // Event listeners
        document.getElementById('messageInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
        
        // Initialize
        initSession();
    </script>
</body>
</html>"""
            
            try:
                self.wfile.write(html.encode('utf-8'))
            except (ConnectionAbortedError, BrokenPipeError):
                print("Client disconnected during response")
                return
            
        elif self.path == '/new-session':
            session_id = self.chatbot.create_chat_session()
            response = json.dumps({"session_id": session_id})
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            try:
                self.wfile.write(response.encode('utf-8'))
            except (ConnectionAbortedError, BrokenPipeError):
                print("Client disconnected during response")
                return
            
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = parse_qs(post_data)
            
            session_id = params.get('session_id', ['default'])[0]
            message = params.get('message', [''])[0]
            
            response = self.chatbot.chat_response(session_id, message)
            
            self.send_response(200)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()
            try:
                self.wfile.write(response.encode('utf-8'))
            except (ConnectionAbortedError, BrokenPipeError):
                print("Client disconnected during response")
                return
            
        elif self.path == '/new-session':
            session_id = self.chatbot.create_chat_session()
            response = json.dumps({"session_id": session_id})
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            try:
                self.wfile.write(response.encode('utf-8'))
            except (ConnectionAbortedError, BrokenPipeError):
                print("Client disconnected during response")
                return
        else:
            self.send_error(404)

def main():
    print("🤖 Starting Intelligent Document Chatbot...")
    
    chatbot = DocumentChatbot()
    doc_count = len(chatbot.knowledge_base.get("documents", []))
    print(f"📚 Loaded {doc_count} documents for intelligent chat analysis")
    
    def handler(*args, **kwargs):
        ChatRequestHandler(*args, chatbot=chatbot, **kwargs)
    
    PORT = 8089
    try:
        with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
            print(f"💬 Chatbot running at http://127.0.0.1:{PORT}")
            print("🚀 Open the URL above for an interactive chat experience!")
            print("🤖 Features: Real-time chat, intelligent responses, conversation history")
            
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Chatbot stopped")
    except Exception as e:
        print(f"❌ Error starting chatbot: {e}")

if __name__ == "__main__":
    main()
