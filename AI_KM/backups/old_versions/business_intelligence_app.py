#!/usr/bin/env python3
"""
Enhanced Business Intelligence Document Intelligence App
Provides deep insights and analytics from business documents
"""
import os
import sys
import json
import asyncio
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from collections import defaultdict, Counter

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# FastAPI imports
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

# Initialize FastAPI app
app = FastAPI(
    title="Business Intelligence Document Analyzer",
    description="AI-powered business intelligence from your documents",
    version="2.0.0"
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
    analysis_type: Optional[str] = "standard"  # standard, insights, trends, summary

class InsightResponse(BaseModel):
    response: str
    insights: List[Dict[str, Any]] = []
    trends: List[Dict[str, Any]] = []
    metrics: Dict[str, Any] = {}
    sources: List[Dict[str, Any]] = []
    confidence: float = 0.8
    analysis_type: str = "standard"

class BusinessIntelligenceEngine:
    """Enhanced BI engine for extracting insights from business documents"""
    
    def __init__(self):
        self.knowledge_base = self.load_knowledge_base()
        self.document_analytics = self.analyze_document_portfolio()
        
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
    
    def analyze_document_portfolio(self) -> Dict[str, Any]:
        """Analyze the entire document portfolio for insights"""
        docs = self.knowledge_base.get("documents", [])
        
        analytics = {
            "total_documents": len(docs),
            "document_types": Counter(),
            "size_distribution": {},
            "key_topics": Counter(),
            "business_areas": Counter(),
            "document_purposes": Counter(),
            "timeline_keywords": [],
            "file_sizes": []
        }
        
        for doc in docs:
            # Document types
            file_type = doc.get("file_type", "unknown")
            analytics["document_types"][file_type] += 1
            
            # File sizes
            file_size = doc.get("metadata", {}).get("file_size", 0)
            analytics["file_sizes"].append(file_size)
            
            # Extract topics from titles and content
            title = doc.get("title", "").lower()
            content = doc.get("content", "").lower()
            
            # Business areas detection
            if any(word in title for word in ["mwaa", "aws", "airflow"]):
                analytics["business_areas"]["Cloud Infrastructure"] += 1
            if any(word in title for word in ["cost", "savings", "commercial", "lob"]):
                analytics["business_areas"]["Financial Management"] += 1
            if any(word in title for word in ["ops", "operations", "excellence"]):
                analytics["business_areas"]["Operations"] += 1
            if any(word in title for word in ["infrastructure", "tracker", "issues"]):
                analytics["business_areas"]["Infrastructure"] += 1
            if any(word in title for word in ["upgrade", "emr", "dag"]):
                analytics["business_areas"]["Technology Upgrades"] += 1
            if any(word in title for word in ["optimization", "roadmap"]):
                analytics["business_areas"]["Strategic Planning"] += 1
            
            # Document purposes
            if "upgrade" in title:
                analytics["document_purposes"]["Planning"] += 1
            if "tracker" in title or "issues" in title:
                analytics["document_purposes"]["Monitoring"] += 1
            if "cost" in title or "savings" in title:
                analytics["document_purposes"]["Financial Analysis"] += 1
            if "roadmap" in title:
                analytics["document_purposes"]["Strategic Planning"] += 1
            if "optimization" in title:
                analytics["document_purposes"]["Process Improvement"] += 1
            
            # Extract year mentions for timeline
            years = re.findall(r'20[0-9]{2}', title + " " + content)
            for year in years:
                if year not in analytics["timeline_keywords"]:
                    analytics["timeline_keywords"].append(year)
        
        # Calculate size distribution
        if analytics["file_sizes"]:
            analytics["size_distribution"] = {
                "total_size": sum(analytics["file_sizes"]),
                "average_size": sum(analytics["file_sizes"]) / len(analytics["file_sizes"]),
                "largest_file": max(analytics["file_sizes"]),
                "smallest_file": min(analytics["file_sizes"])
            }
        
        return analytics
    
    def generate_business_insights(self, query: str) -> Dict[str, Any]:
        """Generate comprehensive business insights"""
        query_lower = query.lower()
        insights = []
        trends = []
        metrics = {}
        
        # Portfolio overview insights
        if any(word in query_lower for word in ["overview", "summary", "portfolio", "what do you have"]):
            insights.extend([
                {
                    "type": "portfolio_overview",
                    "title": "Document Portfolio Analysis",
                    "description": f"Your knowledge base contains {self.document_analytics['total_documents']} business documents spanning multiple operational areas.",
                    "impact": "high",
                    "actionable": True
                },
                {
                    "type": "business_coverage",
                    "title": "Business Area Coverage", 
                    "description": f"Documents cover {len(self.document_analytics['business_areas'])} key business areas: {', '.join(self.document_analytics['business_areas'].keys())}",
                    "impact": "medium",
                    "actionable": True
                }
            ])
            
            metrics.update({
                "total_documents": self.document_analytics["total_documents"],
                "business_areas_count": len(self.document_analytics["business_areas"]),
                "total_data_size": f"{self.document_analytics['size_distribution'].get('total_size', 0):,} bytes"
            })
        
        # Cost and financial insights
        if any(word in query_lower for word in ["cost", "savings", "financial", "commercial", "lob"]):
            insights.extend([
                {
                    "type": "financial_focus",
                    "title": "Financial Management Priority",
                    "description": "Multiple documents focus on cost optimization and commercial savings, indicating strong financial management priority.",
                    "impact": "high",
                    "actionable": True,
                    "recommendation": "Consider centralizing cost optimization initiatives across all identified areas."
                },
                {
                    "type": "cost_tracking",
                    "title": "Cost Distribution Analysis",
                    "description": "LOB Monthly Cost Distribution document suggests active cost monitoring across business lines.",
                    "impact": "medium",
                    "actionable": True
                }
            ])
        
        # Infrastructure and technical insights
        if any(word in query_lower for word in ["infrastructure", "mwaa", "upgrade", "technical", "aws"]):
            insights.extend([
                {
                    "type": "infrastructure_modernization",
                    "title": "Infrastructure Modernization in Progress",
                    "description": "Multiple upgrade projects (MWAA, EMR) indicate active infrastructure modernization efforts.",
                    "impact": "high",
                    "actionable": True,
                    "recommendation": "Ensure upgrade projects are coordinated to minimize disruption and maximize synergies."
                },
                {
                    "type": "cloud_migration",
                    "title": "Cloud-First Strategy",
                    "description": "Focus on AWS services (MWAA, EMR) suggests cloud-first infrastructure strategy.",
                    "impact": "high",
                    "actionable": True
                }
            ])
        
        # Operations insights
        if any(word in query_lower for word in ["operations", "ops", "excellence", "optimization"]):
            insights.extend([
                {
                    "type": "operational_excellence",
                    "title": "Operational Excellence Initiative",
                    "description": "Dedicated ops excellence roadmap indicates systematic approach to operational improvements.",
                    "impact": "high",
                    "actionable": True,
                    "recommendation": "Track progress against roadmap milestones and measure improvement metrics."
                },
                {
                    "type": "process_optimization",
                    "title": "Continuous Improvement Focus",
                    "description": "Optimization tracker suggests ongoing focus on process improvements.",
                    "impact": "medium",
                    "actionable": True
                }
            ])
        
        # Timeline and trend analysis
        if self.document_analytics["timeline_keywords"]:
            trends.append({
                "type": "timeline_analysis",
                "title": "Planning Horizon",
                "description": f"Documents reference planning periods: {', '.join(sorted(self.document_analytics['timeline_keywords']))}",
                "direction": "forward-looking",
                "confidence": "high"
            })
        
        return {
            "insights": insights,
            "trends": trends,
            "metrics": metrics
        }
    
    def search_with_intelligence(self, query: str, analysis_type: str = "standard") -> Tuple[List[Dict], Dict]:
        """Enhanced search with business intelligence"""
        # Standard document search
        search_results = self.search_documents(query)
        
        # Generate insights based on query and results
        if analysis_type in ["insights", "trends", "summary"]:
            intelligence = self.generate_business_insights(query)
        else:
            intelligence = {"insights": [], "trends": [], "metrics": {}}
        
        return search_results, intelligence
    
    def search_documents(self, query: str) -> List[Dict[str, Any]]:
        """Enhanced document search with business context"""
        if not self.knowledge_base.get("documents"):
            return []
        
        query_lower = query.lower()
        results = []
        
        # Business intelligence keywords mapping with DAG-specific handling
        bi_keywords = {
            "dags": ["dag", "dags", "emr", "upgrade", "airflow", "workflow"],
            "cost": ["cost", "savings", "commercial", "financial", "lob", "distribution"],
            "infrastructure": ["mwaa", "aws", "infrastructure", "issues", "tracker", "upgrade"],
            "operations": ["ops", "operations", "excellence", "optimization", "roadmap"],
            "planning": ["plan", "roadmap", "upgrade", "2025", "tracker"],
            "monitoring": ["tracker", "issues", "monitoring", "distribution"]
        }
        
        for doc in self.knowledge_base["documents"]:
            content = doc.get("content", "").lower()
            title = doc.get("title", "").lower()
            
            score = 0
            matched_categories = []
            
            # Enhanced scoring with business context
            query_words = [word for word in query_lower.split() if len(word) > 2]
            
            # Special handling for specific question types
            if any(word in query_lower for word in ["dag", "dags"]) and "dag" in title:
                score += 30  # High boost for DAG documents when asking about DAGs
            
            if any(word in query_lower for word in ["how many", "count", "number", "pending"]):
                if doc.get("file_type") == ".xlsx":  # Excel files likely contain counts
                    score += 20
                if any(word in title for word in ["tracker", "list", "inventory"]):
                    score += 15
            
            for word in query_words:
                # Direct matches with improved weighting
                if word in content:
                    score += min(content.count(word) * 3, 15)  # Cap per word to avoid spam
                if word in title:
                    score += title.count(word) * 8  # Higher title weight
                
                # Business intelligence category matches
                for category, keywords in bi_keywords.items():
                    if word in keywords or any(keyword in word for keyword in keywords):
                        if category not in matched_categories:
                            matched_categories.append(category)
                        for keyword in keywords:
                            if keyword in content:
                                score += 2
                            if keyword in title:
                                score += 5
            
            # Business context boost
            if any(cat in matched_categories for cat in ["dags", "cost", "infrastructure", "operations"]):
                score += 8
            
            if score > 0:
                # Determine business relevance with improved thresholds
                business_relevance = "high" if score > 25 else "medium" if score > 10 else "low"
                
                results.append({
                    "document": doc,
                    "score": score,
                    "title": doc.get("title", "Unknown"),
                    "source": doc.get("source", ""),
                    "content_preview": content[:300] + "..." if len(content) > 300 else content,
                    "business_relevance": business_relevance,
                    "matched_categories": matched_categories,
                    "file_type": doc.get("file_type", "unknown"),
                    "file_size": doc.get("metadata", {}).get("file_size", 0)
                })
        
        # Sort by score and return top results
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:5]
    
    def generate_enhanced_response(self, query: str, search_results: List[Dict], intelligence: Dict, analysis_type: str = "standard") -> str:
        """Generate enhanced response with business intelligence"""
        if not search_results and not intelligence.get("insights"):
            return "I couldn't find specific information about that in your business documents. Could you try a different query or ask for a portfolio overview?"
        
        response_parts = []
        query_lower = query.lower()
        
        # Direct Answer First - address the specific question
        if search_results:
            # Try to provide a direct answer to specific questions
            direct_answer = self.generate_direct_answer(query_lower, search_results)
            if direct_answer:
                response_parts.append(f"## 🎯 **Direct Answer**")
                response_parts.append(direct_answer)
                response_parts.append("")
        
        # Document Search Results - More prominent and user-friendly
        if search_results:
            response_parts.append("## 📋 **Relevant Documents**")
            
            for i, result in enumerate(search_results[:3], 1):
                title = result["title"]
                file_type = result["file_type"]
                file_size_mb = result["file_size"] / 1024 / 1024 if result["file_size"] > 0 else 0
                relevance = result["business_relevance"]
                
                # More user-friendly icons and formatting
                relevance_icon = "🎯 HIGH" if relevance == "high" else "📌 MED" if relevance == "medium" else "📍 LOW"
                file_icon = "📊" if file_type == ".xlsx" else "📄" if file_type == ".docx" else "🎞️" if file_type == ".pptx" else "📄"
                
                response_parts.append(f"**{i}. {file_icon} {title}**")
                response_parts.append(f"   • **Relevance**: {relevance_icon}")
                response_parts.append(f"   • **Type**: {file_type} file ({file_size_mb:.1f} MB)" if file_size_mb > 0 else f"   • **Type**: {file_type} file")
                
                # Show content preview only if relevant
                if relevance in ["high", "medium"]:
                    preview = result["content_preview"][:200] + "..." if len(result["content_preview"]) > 200 else result["content_preview"]
                    response_parts.append(f"   • **Content**: {preview}")
                
                response_parts.append("")
        
        # Business Intelligence - Only show if truly relevant
        if intelligence.get("insights") and analysis_type in ["insights", "trends"]:
            response_parts.append("## � **Business Insights**")
            for insight in intelligence["insights"][:2]:
                if insight.get("recommendation"):
                    response_parts.append(f"• **{insight['title']}**: {insight['description']}")
                    response_parts.append(f"  � *{insight['recommendation']}*")
                else:
                    response_parts.append(f"• **{insight['title']}**: {insight['description']}")
            response_parts.append("")
        
        # Key Metrics - Only if relevant
        if intelligence.get("metrics") and len(intelligence["metrics"]) > 0:
            response_parts.append("## 📊 **Key Metrics**")
            for metric, value in list(intelligence["metrics"].items())[:3]:
                response_parts.append(f"• **{metric.replace('_', ' ').title()}**: {value}")
            response_parts.append("")
        
        # Action Items - Based on query type
        action_items = self.generate_action_items(query_lower, search_results)
        if action_items:
            response_parts.append("## 🚀 **Next Steps**")
            for action in action_items:
                response_parts.append(f"• {action}")
        
        return "\\n".join(response_parts)
    
    def generate_direct_answer(self, query_lower: str, search_results: List[Dict]) -> str:
        """Generate direct answers to specific questions"""
        if not search_results:
            return None
        
        # DAG-related questions
        if any(word in query_lower for word in ["dag", "dags"]) and any(word in query_lower for word in ["how many", "count", "number", "pending", "upgrade"]):
            dag_docs = [r for r in search_results if "dag" in r["title"].lower() or "emr" in r["title"].lower()]
            if dag_docs:
                return f"I found information about DAGs in the **{dag_docs[0]['title']}** document. However, I need to access the actual Excel file content to give you the specific number of pending DAG upgrades. The document is {dag_docs[0]['file_size']:,} bytes and contains detailed upgrade information."
        
        # Cost-related questions
        if any(word in query_lower for word in ["cost", "savings", "spend", "budget"]):
            cost_docs = [r for r in search_results if any(word in r["title"].lower() for word in ["cost", "savings", "commercial", "lob"])]
            if cost_docs:
                return f"I found cost-related information in **{cost_docs[0]['title']}**. This appears to be a financial analysis document that likely contains the cost details you're looking for."
        
        # Infrastructure questions
        if any(word in query_lower for word in ["infrastructure", "issues", "problems", "outages"]):
            infra_docs = [r for r in search_results if "infrastructure" in r["title"].lower() or "issues" in r["title"].lower()]
            if infra_docs:
                return f"Based on your infrastructure query, the **{infra_docs[0]['title']}** document appears most relevant. This likely contains current infrastructure status and issue tracking information."
        
        # MWAA specific questions
        if "mwaa" in query_lower:
            mwaa_docs = [r for r in search_results if "mwaa" in r["title"].lower()]
            if mwaa_docs:
                return f"For MWAA-specific information, I found the **{mwaa_docs[0]['title']}** document which should contain the MWAA upgrade plan and timeline details you're looking for."
        
        # Default direct answer
        top_result = search_results[0]
        return f"Based on your question, the most relevant document is **{top_result['title']}**. This {top_result['file_type']} file likely contains the specific information you need."
    
    def generate_action_items(self, query_lower: str, search_results: List[Dict]) -> List[str]:
        """Generate actionable next steps based on query and results"""
        actions = []
        
        # If asking about specific numbers/counts
        if any(word in query_lower for word in ["how many", "count", "number", "pending"]):
            actions.append("📊 Access the Excel file to get exact counts and numbers")
            actions.append("🔍 Review the detailed data tables for specific metrics")
        
        # If asking about status/progress
        if any(word in query_lower for word in ["status", "progress", "update", "current"]):
            actions.append("📈 Check the latest update timestamps in the documents")
            actions.append("📅 Review progress against planned timelines")
        
        # If asking about planning/roadmap
        if any(word in query_lower for word in ["plan", "roadmap", "timeline", "schedule"]):
            actions.append("🗓️ Review the roadmap and timeline documents")
            actions.append("📋 Identify key milestones and dependencies")
        
        # Default action for document access
        if search_results and not actions:
            actions.append(f"📁 Open and review the {search_results[0]['title']} document for detailed information")
        
        return actions[:3]  # Limit to 3 actions

# Initialize BI engine
bi_engine = BusinessIntelligenceEngine()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the enhanced BI interface"""
    return HTMLResponse(
        content=create_bi_interface(),
        status_code=200
    )

@app.post("/api/chat", response_model=InsightResponse)
async def enhanced_chat_endpoint(chat_request: ChatRequest):
    """Enhanced chat with business intelligence"""
    try:
        query = chat_request.message.strip()
        analysis_type = chat_request.analysis_type or "standard"
        
        if not query:
            raise HTTPException(status_code=400, detail="Empty message")
        
        # Search with intelligence
        search_results, intelligence = bi_engine.search_with_intelligence(query, analysis_type)
        
        # Generate enhanced response
        response_text = bi_engine.generate_enhanced_response(query, search_results, intelligence, analysis_type)
        
        # Prepare sources
        sources = []
        for result in search_results:
            sources.append({
                "title": result["title"],
                "source": result["source"],
                "score": result["score"],
                "business_relevance": result["business_relevance"],
                "categories": result["matched_categories"],
                "file_type": result["file_type"],
                "file_size": result["file_size"]
            })
        
        return InsightResponse(
            response=response_text,
            insights=intelligence.get("insights", []),
            trends=intelligence.get("trends", []),
            metrics=intelligence.get("metrics", {}),
            sources=sources,
            confidence=0.9 if search_results and intelligence.get("insights") else 0.7 if search_results else 0.4,
            analysis_type=analysis_type
        )
        
    except Exception as e:
        print(f"Chat error: {e}")
        return InsightResponse(
            response=f"I encountered an error while processing your request: {str(e)}. Please try again.",
            confidence=0.0,
            analysis_type="error"
        )

@app.get("/api/analytics")
async def get_analytics():
    """Get document portfolio analytics"""
    return {
        "portfolio_analytics": bi_engine.document_analytics,
        "insights": bi_engine.generate_business_insights("portfolio overview"),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/health")
async def health_check():
    """Enhanced health check with analytics"""
    kb_loaded = bool(bi_engine.knowledge_base.get("documents"))
    doc_count = len(bi_engine.knowledge_base.get("documents", []))
    
    return {
        "status": "healthy",
        "knowledge_base_loaded": kb_loaded,
        "document_count": doc_count,
        "business_areas": len(bi_engine.document_analytics["business_areas"]),
        "analytics_ready": True,
        "timestamp": datetime.now().isoformat()
    }

def create_bi_interface() -> str:
    """Create enhanced BI interface"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Business Intelligence Document Analyzer</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f8f9fa; }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
            .header h1 { margin: 0; font-size: 2rem; }
            .header p { margin: 5px 0 0 0; opacity: 0.9; }
            .main-container { display: flex; gap: 20px; }
            .chat-section { flex: 2; }
            .analytics-section { flex: 1; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .chat-container { background: white; border-radius: 10px; height: 500px; overflow-y: auto; padding: 15px; margin: 10px 0; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .input-container { display: flex; gap: 10px; margin-top: 10px; }
            .input-wrapper { flex: 1; display: flex; gap: 10px; }
            input[type="text"] { flex: 1; padding: 12px; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 16px; }
            input[type="text"]:focus { border-color: #667eea; outline: none; }
            select { padding: 12px; border: 2px solid #e0e0e0; border-radius: 8px; background: white; }
            button { padding: 12px 24px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; }
            button:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.2); }
            .message { margin: 15px 0; padding: 15px; border-radius: 10px; }
            .user { background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); margin-left: 50px; }
            .bot { background: linear-gradient(135deg, #f5f5f5 0%, #eeeeee 100%); margin-right: 50px; }
            .insight-badge { display: inline-block; background: #4caf50; color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem; margin: 2px; }
            .trend-badge { display: inline-block; background: #ff9800; color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem; margin: 2px; }
            .metric { background: #e8f5e8; padding: 10px; border-radius: 5px; margin: 5px 0; }
            .quick-queries { margin: 10px 0; }
            .quick-query { display: inline-block; background: #f0f0f0; padding: 8px 12px; margin: 4px; border-radius: 20px; cursor: pointer; font-size: 0.9rem; }
            .quick-query:hover { background: #e0e0e0; }
            .analytics-card { background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 10px 0; }
            .analytics-title { font-weight: bold; color: #333; margin-bottom: 10px; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🧠 Business Intelligence Document Analyzer</h1>
            <p>AI-powered insights from your business documents</p>
        </div>
        
        <div class="main-container">
            <div class="chat-section">
                <div class="chat-container" id="chat-container"></div>
                
                <div class="quick-queries">
                    <strong>💡 Quick Insights:</strong><br>
                    <span class="quick-query" onclick="sendQuickQuery('Give me a business portfolio overview')">📊 Portfolio Overview</span>
                    <span class="quick-query" onclick="sendQuickQuery('What cost optimization insights do you have?')">💰 Cost Insights</span>
                    <span class="quick-query" onclick="sendQuickQuery('Show me infrastructure modernization trends')">🏗️ Infrastructure</span>
                    <span class="quick-query" onclick="sendQuickQuery('What operational excellence initiatives exist?')">⚡ Operations</span>
                </div>
                
                <div class="input-container">
                    <div class="input-wrapper">
                        <input type="text" id="message-input" placeholder="Ask for business insights..." onkeypress="handleKeyPress(event)">
                        <select id="analysis-type">
                            <option value="insights">🔍 Deep Insights</option>
                            <option value="standard">📋 Standard</option>
                            <option value="trends">📈 Trends</option>
                            <option value="summary">📊 Summary</option>
                        </select>
                    </div>
                    <button onclick="sendMessage()">Analyze</button>
                </div>
            </div>
            
            <div class="analytics-section">
                <h3>📊 Live Analytics</h3>
                <div id="analytics-dashboard">Loading analytics...</div>
            </div>
        </div>
        
        <script>
            async function sendMessage() {
                const input = document.getElementById('message-input');
                const analysisType = document.getElementById('analysis-type').value;
                const message = input.value.trim();
                if (!message) return;
                
                addMessage(message, 'user');
                input.value = '';
                
                try {
                    const response = await fetch('/api/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ 
                            message: message, 
                            analysis_type: analysisType 
                        })
                    });
                    
                    const data = await response.json();
                    
                    let responseHtml = data.response.replace(/\\n/g, '<br>');
                    
                    // Add insights badges
                    if (data.insights && data.insights.length > 0) {
                        responseHtml += '<br><br>';
                        data.insights.forEach(insight => {
                            responseHtml += `<span class="insight-badge">💡 ${insight.title}</span> `;
                        });
                    }
                    
                    // Add trends badges
                    if (data.trends && data.trends.length > 0) {
                        responseHtml += '<br>';
                        data.trends.forEach(trend => {
                            responseHtml += `<span class="trend-badge">📈 ${trend.title}</span> `;
                        });
                    }
                    
                    addMessage(responseHtml, 'bot');
                } catch (error) {
                    addMessage('Error: Could not get response', 'bot');
                }
            }
            
            function sendQuickQuery(query) {
                document.getElementById('message-input').value = query;
                sendMessage();
            }
            
            function addMessage(text, sender) {
                const container = document.getElementById('chat-container');
                const div = document.createElement('div');
                div.className = `message ${sender}`;
                div.innerHTML = text;
                container.appendChild(div);
                container.scrollTop = container.scrollHeight;
            }
            
            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
            
            async function loadAnalytics() {
                try {
                    const response = await fetch('/api/analytics');
                    const data = await response.json();
                    
                    const dashboard = document.getElementById('analytics-dashboard');
                    dashboard.innerHTML = `
                        <div class="analytics-card">
                            <div class="analytics-title">📈 Portfolio Metrics</div>
                            <div><strong>${data.portfolio_analytics.total_documents}</strong> total documents</div>
                            <div><strong>${Object.keys(data.portfolio_analytics.business_areas).length}</strong> business areas</div>
                        </div>
                        <div class="analytics-card">
                            <div class="analytics-title">🏢 Business Areas</div>
                            ${Object.entries(data.portfolio_analytics.business_areas).map(([area, count]) => 
                                `<div>${area}: <strong>${count}</strong></div>`
                            ).join('')}
                        </div>
                        <div class="analytics-card">
                            <div class="analytics-title">📋 Document Types</div>
                            ${Object.entries(data.portfolio_analytics.document_types).map(([type, count]) => 
                                `<div>${type}: <strong>${count}</strong></div>`
                            ).join('')}
                        </div>
                    `;
                } catch (error) {
                    document.getElementById('analytics-dashboard').innerHTML = 'Analytics unavailable';
                }
            }
            
            // Initialize
            addMessage('🚀 Welcome to your Business Intelligence Document Analyzer!<br><br>I can provide deep insights about your business documents including:<br>• Portfolio analysis and trends<br>• Cost optimization opportunities<br>• Infrastructure modernization insights<br>• Operational excellence recommendations<br><br>Try asking for a "business portfolio overview" or click a quick insight button!', 'bot');
            loadAnalytics();
            
            // Refresh analytics every 30 seconds
            setInterval(loadAnalytics, 30000);
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Enhanced Business Intelligence Document Analyzer...")
    print("📊 Advanced Analytics Features:")
    print("   • Deep business insights generation")
    print("   • Portfolio analysis and trends")
    print("   • Multi-dimensional document scoring")
    print("   • Business category intelligence")
    print("   • Strategic recommendations")
    
    print("\\n📚 Knowledge Base Status:")
    doc_count = len(bi_engine.knowledge_base.get("documents", []))
    print(f"   Documents loaded: {doc_count}")
    
    if doc_count > 0:
        print("   Business areas detected:")
        for area, count in bi_engine.document_analytics["business_areas"].items():
            print(f"     • {area}: {count} document(s)")
        print("\\n✅ Ready to generate business intelligence!")
    else:
        print("⚠️  No documents found. Run training first.")
    
    print("\\n🌐 Starting enhanced BI server on http://127.0.0.1:8083")
    
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8083, 
        log_level="info"
    )
