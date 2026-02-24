#!/usr/bin/env python3
"""
Clean Business Intelligence Application
User-friendly document search with readable responses
"""

import json
import os
from typing import Dict, List, Any, Tuple
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from datetime import datetime
import re

class CleanDocumentAnalyzer:
    def __init__(self, knowledge_base_path: str = "knowledge_base/knowledge_base.json"):
        """Initialize with knowledge base"""
        self.knowledge_base_path = knowledge_base_path
        self.knowledge_base = {}
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """Load the knowledge base from JSON file"""
        if os.path.exists(self.knowledge_base_path):
            try:
                with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                    self.knowledge_base = json.load(f)
                print(f"✅ Loaded {len(self.knowledge_base.get('documents', []))} documents")
            except Exception as e:
                print(f"❌ Error loading knowledge base: {e}")
                self.knowledge_base = {"documents": []}
        else:
            print("❌ Knowledge base not found")
            self.knowledge_base = {"documents": []}
    
    def search_documents(self, query: str) -> List[Dict]:
        """Simple, effective document search"""
        if not self.knowledge_base.get("documents"):
            return []
        
        query_lower = query.lower().strip()
        results = []
        
        for doc in self.knowledge_base["documents"]:
            title = doc.get("title", "").lower()
            content = doc.get("content", "").lower()
            
            # Calculate simple relevance score
            score = 0
            query_words = [word for word in query_lower.split() if len(word) > 2]
            
            for word in query_words:
                # Title matches are most important
                if word in title:
                    score += 10
                # Content matches
                score += content.count(word) * 2
            
            # Special boosts for specific query types
            if any(word in query_lower for word in ["dag", "dags"]) and "dag" in title:
                score += 15
            if any(word in query_lower for word in ["cost", "savings"]) and any(word in title for word in ["cost", "commercial", "lob"]):
                score += 15
            if "infrastructure" in query_lower and "infrastructure" in title:
                score += 15
            
            if score > 0:
                results.append({
                    "title": doc.get("title", "Unknown"),
                    "file_type": doc.get("file_type", "unknown"),
                    "file_size": doc.get("metadata", {}).get("file_size", 0),
                    "score": score,
                    "content_preview": content[:150] + "..." if len(content) > 150 else content
                })
        
        # Sort by score and return top 3
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:3]
    
    def generate_clean_response(self, query: str, results: List[Dict]) -> str:
        """Generate clean, user-friendly response"""
        if not results:
            return """**No documents found**

I couldn't find any documents matching your query. Try asking about:
• Cost savings or financial information
• Infrastructure issues or MWAA upgrades  
• DAGs and upgrade plans
• Operations and roadmaps"""

        response_lines = []
        
        # Simple answer first
        top_doc = results[0]
        response_lines.append("**📋 Found relevant documents:**")
        response_lines.append("")
        
        for i, doc in enumerate(results, 1):
            # Clean file type
            file_type = doc["file_type"].replace(".", "").upper() if doc["file_type"] else "FILE"
            
            # File size in MB
            size_mb = doc["file_size"] / (1024 * 1024) if doc["file_size"] > 0 else 0
            size_text = f" • {size_mb:.1f}MB" if size_mb > 0.1 else ""
            
            # Simple icon based on file type
            if file_type in ["XLSX", "XLS"]:
                icon = "📊"
            elif file_type in ["DOCX", "DOC"]:
                icon = "📝"
            elif file_type in ["PPTX", "PPT"]:
                icon = "🎯"
            else:
                icon = "📄"
            
            response_lines.append(f"**{i}. {icon} {doc['title']}**")
            response_lines.append(f"   {file_type} file{size_text}")
            response_lines.append("")
        
        # Simple recommendation
        response_lines.append("**💡 Recommendation:**")
        
        query_lower = query.lower()
        if any(word in query_lower for word in ["how many", "count", "number"]):
            response_lines.append(f"Open the **{top_doc['title']}** spreadsheet to find the specific numbers you need.")
        elif any(word in query_lower for word in ["cost", "savings", "budget"]):
            response_lines.append(f"Review the **{top_doc['title']}** document for cost details and savings opportunities.")
        elif "infrastructure" in query_lower:
            response_lines.append(f"Check the **{top_doc['title']}** document for current infrastructure status and issues.")
        else:
            response_lines.append(f"The **{top_doc['title']}** document should have the information you're looking for.")
        
        return "\\n".join(response_lines)

# Initialize the analyzer
analyzer = CleanDocumentAnalyzer()

# FastAPI app
app = FastAPI(title="Clean Business Intelligence", version="1.0.0")

@app.get("/", response_class=HTMLResponse)
async def home():
    """Simple, clean web interface"""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Business Intelligence Search</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            overflow: hidden;
        }
        .header {
            background: #2c3e50;
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            font-size: 2.2em;
            margin-bottom: 10px;
        }
        .header p {
            opacity: 0.8;
            font-size: 1.1em;
        }
        .search-section {
            padding: 40px;
        }
        .search-box {
            display: flex;
            gap: 10px;
            margin-bottom: 30px;
        }
        #query {
            flex: 1;
            padding: 15px;
            font-size: 16px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            outline: none;
            transition: border-color 0.3s;
        }
        #query:focus {
            border-color: #667eea;
        }
        #searchBtn {
            padding: 15px 25px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: background 0.3s;
        }
        #searchBtn:hover {
            background: #5a6fd8;
        }
        .examples {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
        }
        .examples h3 {
            margin-bottom: 15px;
            color: #2c3e50;
        }
        .example-query {
            background: white;
            padding: 10px 15px;
            margin: 8px 0;
            border-radius: 6px;
            cursor: pointer;
            transition: background 0.2s;
            border-left: 4px solid #667eea;
        }
        .example-query:hover {
            background: #e8eaf6;
        }
        #results {
            margin-top: 30px;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 8px;
            min-height: 100px;
            white-space: pre-wrap;
            line-height: 1.6;
        }
        .loading {
            text-align: center;
            color: #666;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Business Intelligence Search</h1>
            <p>Find information in your business documents</p>
        </div>
        
        <div class="search-section">
            <div class="search-box">
                <input type="text" id="query" placeholder="Ask about your documents..." />
                <button id="searchBtn" onclick="search()">Search</button>
            </div>
            
            <div class="examples">
                <h3>💡 Try asking:</h3>
                <div class="example-query" onclick="setQuery(this)">How many DAGs are pending to be upgraded?</div>
                <div class="example-query" onclick="setQuery(this)">What are our cost savings opportunities?</div>
                <div class="example-query" onclick="setQuery(this)">Show me infrastructure issues</div>
                <div class="example-query" onclick="setQuery(this)">What's in the MWAA upgrade plan?</div>
            </div>
            
            <div id="results">
                <div class="loading">Enter a query above to search your business documents</div>
            </div>
        </div>
    </div>

    <script>
        function setQuery(element) {
            document.getElementById('query').value = element.textContent;
            search();
        }
        
        async function search() {
            const query = document.getElementById('query').value.trim();
            const resultsDiv = document.getElementById('results');
            
            if (!query) {
                resultsDiv.innerHTML = '<div class="loading">Please enter a search query</div>';
                return;
            }
            
            resultsDiv.innerHTML = '<div class="loading">🔍 Searching...</div>';
            
            try {
                const response = await fetch('/search', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });
                
                const data = await response.json();
                resultsDiv.innerHTML = data.response || 'No results found';
            } catch (error) {
                resultsDiv.innerHTML = '❌ Error occurred while searching';
                console.error('Search error:', error);
            }
        }
        
        // Enter key support
        document.getElementById('query').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                search();
            }
        });
    </script>
</body>
</html>
    """

@app.post("/search")
async def search_endpoint(request: dict):
    """Search endpoint with clean responses"""
    try:
        query = request.get("query", "").strip()
        if not query:
            return {"response": "Please enter a search query."}
        
        # Search documents
        results = analyzer.search_documents(query)
        
        # Generate clean response
        response = analyzer.generate_clean_response(query, results)
        
        return {"response": response}
    
    except Exception as e:
        print(f"Search error: {e}")
        return {"response": "Sorry, an error occurred while searching. Please try again."}

@app.get("/api/status")
async def status():
    """API status endpoint"""
    doc_count = len(analyzer.knowledge_base.get("documents", []))
    return {
        "status": "running",
        "documents_loaded": doc_count,
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    print("🚀 Starting Clean Business Intelligence App...")
    print(f"📚 Loaded {len(analyzer.knowledge_base.get('documents', []))} documents")
    print("🌐 Open http://127.0.0.1:8084 to use the search interface")
    
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8084, 
        log_level="warning"
    )
