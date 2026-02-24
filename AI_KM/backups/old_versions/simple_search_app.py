#!/usr/bin/env python3
"""
Simple Clean Document Search
User-friendly responses without complex dependencies
"""

import json
import os
from typing import Dict, List
import http.server
import socketserver
from urllib.parse import parse_qs, urlparse
import threading
import webbrowser

class SimpleDocumentSearch:
    def __init__(self):
        """Initialize with knowledge base"""
        self.knowledge_base = {}
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """Load the knowledge base"""
        kb_path = "knowledge_base/knowledge_base.json"
        if os.path.exists(kb_path):
            try:
                with open(kb_path, 'r', encoding='utf-8') as f:
                    self.knowledge_base = json.load(f)
                print(f"✅ Loaded {len(self.knowledge_base.get('documents', []))} documents")
            except Exception as e:
                print(f"❌ Error loading knowledge base: {e}")
                self.knowledge_base = {"documents": []}
        else:
            print("❌ Knowledge base not found")
            self.knowledge_base = {"documents": []}
    
    def search_and_respond(self, query: str) -> str:
        """Search and return clean, user-friendly response"""
        if not query or not query.strip():
            return "Please enter a search query."
        
        query = query.strip().lower()
        results = []
        
        # Simple search through documents
        for doc in self.knowledge_base.get("documents", []):
            title = doc.get("title", "").lower()
            content = doc.get("content", "").lower()
            
            score = 0
            query_words = [word for word in query.split() if len(word) > 2]
            
            for word in query_words:
                if word in title:
                    score += 10
                score += content.count(word) * 2
            
            # Special handling for common queries
            if "dag" in query and "dag" in title:
                score += 20
            if any(word in query for word in ["cost", "savings"]) and any(word in title for word in ["cost", "commercial", "lob"]):
                score += 20
            
            if score > 0:
                results.append({
                    "title": doc.get("title", "Unknown"),
                    "file_type": doc.get("file_type", "").replace(".", "").upper(),
                    "file_size": doc.get("metadata", {}).get("file_size", 0),
                    "score": score
                })
        
        # Sort and format response
        results.sort(key=lambda x: x["score"], reverse=True)
        results = results[:3]
        
        if not results:
            return """❌ **No documents found**

Try asking about:
• Cost savings or financial information
• Infrastructure issues or MWAA upgrades
• DAGs and upgrade plans
• Operations and roadmaps"""
        
        # Generate clean response
        response_lines = ["**📋 Found these documents:**", ""]
        
        for i, doc in enumerate(results, 1):
            file_type = doc["file_type"]
            size_mb = doc["file_size"] / (1024 * 1024) if doc["file_size"] > 0 else 0
            
            # Simple icons
            if file_type in ["XLSX", "XLS"]:
                icon = "📊"
            elif file_type in ["DOCX", "DOC"]:
                icon = "📝"
            elif file_type in ["PPTX", "PPT"]:
                icon = "🎯"
            else:
                icon = "📄"
            
            response_lines.append(f"**{i}. {icon} {doc['title']}**")
            if size_mb > 0.1:
                response_lines.append(f"   {file_type} file ({size_mb:.1f}MB)")
            else:
                response_lines.append(f"   {file_type} file")
            response_lines.append("")
        
        # Add recommendation
        top_doc = results[0]["title"]
        response_lines.extend([
            "**💡 Next step:**",
            f"Open the **{top_doc}** document to find the specific information you need."
        ])
        
        return "\\n".join(response_lines)

class SimpleHTTPHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, search_engine=None, **kwargs):
        self.search_engine = search_engine
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """<!DOCTYPE html>
<html>
<head>
    <title>Document Search</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .container { background: #f9f9f9; padding: 30px; border-radius: 10px; }
        h1 { color: #333; text-align: center; margin-bottom: 30px; }
        .search-box { margin-bottom: 20px; }
        input[type="text"] { width: 70%; padding: 12px; font-size: 16px; border: 1px solid #ddd; border-radius: 5px; }
        button { padding: 12px 20px; font-size: 16px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .examples { background: white; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
        .example { padding: 8px; margin: 5px 0; background: #e9ecef; border-radius: 3px; cursor: pointer; }
        .example:hover { background: #dee2e6; }
        #results { background: white; padding: 20px; border-radius: 5px; min-height: 100px; white-space: pre-wrap; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Business Document Search</h1>
        
        <div class="search-box">
            <input type="text" id="query" placeholder="Ask about your documents..." />
            <button onclick="search()">Search</button>
        </div>
        
        <div class="examples">
            <strong>Try these examples:</strong>
            <div class="example" onclick="setQuery('How many DAGs are pending to be upgraded?')">How many DAGs are pending to be upgraded?</div>
            <div class="example" onclick="setQuery('What are our cost savings opportunities?')">What are our cost savings opportunities?</div>
            <div class="example" onclick="setQuery('Show me infrastructure issues')">Show me infrastructure issues</div>
        </div>
        
        <div id="results">Enter a query above to search your documents</div>
    </div>

    <script>
        function setQuery(text) {
            document.getElementById('query').value = text;
            search();
        }
        
        function search() {
            const query = document.getElementById('query').value;
            const results = document.getElementById('results');
            
            if (!query.trim()) {
                results.innerHTML = 'Please enter a search query';
                return;
            }
            
            results.innerHTML = '🔍 Searching...';
            
            fetch('/search', {
                method: 'POST',
                headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                body: 'query=' + encodeURIComponent(query)
            })
            .then(response => response.text())
            .then(data => {
                results.innerHTML = data;
            })
            .catch(() => {
                results.innerHTML = 'Error occurred while searching';
            });
        }
        
        document.getElementById('query').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') search();
        });
    </script>
</body>
</html>"""
            
            self.wfile.write(html.encode())
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/search':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            query = parse_qs(post_data).get('query', [''])[0]
            
            result = self.search_engine.search_and_respond(query)
            
            self.send_response(200)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(result.encode('utf-8'))
        else:
            self.send_error(404)

def main():
    print("🚀 Starting Simple Document Search...")
    
    # Initialize search engine
    search_engine = SimpleDocumentSearch()
    
    # Create handler with search engine
    def handler(*args, **kwargs):
        SimpleHTTPHandler(*args, search_engine=search_engine, **kwargs)
    
    # Start server
    PORT = 8085
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
        print(f"🌐 Server running at http://127.0.0.1:{PORT}")
        print("💡 Open the URL above to use the document search interface")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\\n🛑 Server stopped")

if __name__ == "__main__":
    main()
