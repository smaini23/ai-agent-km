#!/usr/bin/env python3
"""
Test the improved response formatting directly
"""

import json
import os
from typing import Dict, List

def load_knowledge_base():
    """Load knowledge base"""
    kb_path = "knowledge_base/knowledge_base.json"
    if os.path.exists(kb_path):
        with open(kb_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"documents": []}

def search_documents(query: str, knowledge_base: Dict) -> List[Dict]:
    """Simple search"""
    query_lower = query.lower()
    results = []
    
    for doc in knowledge_base.get("documents", []):
        content = doc.get("content", "").lower()
        title = doc.get("title", "").lower()
        
        score = 0
        query_words = [word for word in query_lower.split() if len(word) > 2]
        
        for word in query_words:
            if word in title:
                score += 10
            score += content.count(word) * 2
        
        # Special handling
        if "dag" in query_lower and "dag" in title:
            score += 20
        
        if score > 0:
            results.append({
                "title": doc.get("title", "Unknown"),
                "file_type": doc.get("file_type", ""),
                "file_size": doc.get("metadata", {}).get("file_size", 0),
                "score": score,
                "document": doc
            })
    
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:3]

def generate_clean_response(query: str, results: List[Dict]) -> str:
    """Generate clean response"""
    if not results:
        return """**No documents found**

I couldn't find any documents matching your query. Try asking about:
• Cost savings or financial information
• Infrastructure issues or MWAA upgrades
• DAGs and upgrade plans
• Operations and roadmaps"""

    response_parts = []
    query_lower = query.lower()
    top_result = results[0]
    doc_title = top_result["title"]
    
    # Direct answer
    if any(word in query_lower for word in ["how many", "count", "number", "pending"]):
        response_parts.append(f"**💬 Answer:** I found relevant information in the **{doc_title}** document. To get the exact count you're looking for, you'll need to open this document as it likely contains the specific numbers in tables or lists.")
    elif any(word in query_lower for word in ["cost", "savings", "budget"]):
        response_parts.append(f"**💬 Answer:** Found cost-related information in **{doc_title}**. This document should contain the financial details you're looking for.")
    elif "infrastructure" in query_lower:
        response_parts.append(f"**💬 Answer:** Found infrastructure information in **{doc_title}**. This document likely contains current status and issue details.")
    else:
        response_parts.append(f"**💬 Answer:** Found relevant information in **{doc_title}**.")
    
    response_parts.append("")
    
    # Document list
    response_parts.append("**📂 Documents found:**")
    response_parts.append("")
    
    for i, result in enumerate(results, 1):
        doc = result["document"]
        title = result["title"]
        
        file_type = doc.get("file_type", "").replace(".", "").upper()
        file_size = doc.get("metadata", {}).get("file_size", 0)
        size_mb = file_size / (1024 * 1024) if file_size > 0 else 0
        
        # Icon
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
    
    # Next step
    response_parts.append("**🚀 Next step:**")
    response_parts.append(f"Open the **{doc_title}** document to find the specific details you need.")
    
    return "\n".join(response_parts)

def main():
    """Test the formatting"""
    print("🔍 Testing improved response formatting...")
    
    # Load knowledge base
    kb = load_knowledge_base()
    print(f"📚 Loaded {len(kb.get('documents', []))} documents")
    
    # Test queries
    test_queries = [
        "how many DAGs are pending to be upgraded",
        "cost savings opportunities",
        "infrastructure issues"
    ]
    
    for query in test_queries:
        print(f"\\n" + "="*50)
        print(f"🔍 Query: {query}")
        print("="*50)
        
        results = search_documents(query, kb)
        response = generate_clean_response(query, results)
        
        print(response)
        print()

if __name__ == "__main__":
    main()
