#!/usr/bin/env python3
"""
Intelligent Document Analyzer
Actually reads file contents and provides meaningful insights
"""

import json
import os
import sys
from typing import Dict, List, Any, Optional
from pathlib import Path
import re

# Try to import document processing libraries
try:
    import openpyxl
    from openpyxl import load_workbook
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

try:
    from pptx import Presentation
    POWERPOINT_AVAILABLE = True
except ImportError:
    POWERPOINT_AVAILABLE = False

try:
    from docx import Document
    WORD_AVAILABLE = True
except ImportError:
    WORD_AVAILABLE = False

class IntelligentDocumentAnalyzer:
    def __init__(self):
        self.knowledge_base = self.load_knowledge_base()
        self.document_cache = {}  # Cache processed content
    
    def load_knowledge_base(self):
        """Load knowledge base"""
        kb_path = "knowledge_base/knowledge_base.json"
        if os.path.exists(kb_path):
            try:
                with open(kb_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"❌ Error loading knowledge base: {e}")
        return {"documents": []}
    
    def extract_excel_content(self, file_path: str) -> Dict[str, Any]:
        """Extract detailed content from Excel files"""
        if not EXCEL_AVAILABLE:
            return {"error": "Excel processing not available"}
        
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
        
        try:
            workbook = load_workbook(file_path, data_only=True)
            content = {
                "worksheets": [],
                "summary": {
                    "total_sheets": len(workbook.worksheets),
                    "sheet_names": [ws.title for ws in workbook.worksheets]
                }
            }
            
            for worksheet in workbook.worksheets:
                sheet_data = {
                    "name": worksheet.title,
                    "max_row": worksheet.max_row,
                    "max_column": worksheet.max_column,
                    "data": [],
                    "key_insights": []
                }
                
                # Extract data from non-empty cells
                for row in worksheet.iter_rows(values_only=True):
                    if any(cell for cell in row if cell is not None):
                        clean_row = [str(cell) if cell is not None else "" for cell in row]
                        sheet_data["data"].append(clean_row)
                
                # Analyze for specific patterns
                all_text = " ".join([" ".join(row) for row in sheet_data["data"]])
                sheet_data["key_insights"] = self.analyze_sheet_content(worksheet.title, all_text, sheet_data["data"])
                
                content["worksheets"].append(sheet_data)
            
            workbook.close()
            return content
            
        except Exception as e:
            return {"error": f"Failed to process Excel file: {str(e)}"}
    
    def analyze_sheet_content(self, sheet_name: str, text_content: str, data_rows: List[List]) -> List[str]:
        """Analyze sheet content for insights"""
        insights = []
        text_lower = text_content.lower()
        
        # DAG analysis
        if "dag" in text_lower or "emr" in text_lower or "upgrade" in text_lower:
            # Count potential DAGs
            dag_count = 0
            pending_count = 0
            
            for row in data_rows:
                row_text = " ".join(row).lower()
                if "dag" in row_text:
                    dag_count += 1
                if any(word in row_text for word in ["pending", "planned", "scheduled", "todo", "not started"]):
                    pending_count += 1
            
            if dag_count > 0:
                insights.append(f"Found {dag_count} DAG-related entries")
            if pending_count > 0:
                insights.append(f"Found {pending_count} items marked as pending/planned")
        
        # Cost analysis
        if any(word in text_lower for word in ["cost", "savings", "budget", "$", "price"]):
            cost_items = 0
            savings_items = 0
            
            for row in data_rows:
                row_text = " ".join(row).lower()
                if any(word in row_text for word in ["cost", "budget", "$"]):
                    cost_items += 1
                if "savings" in row_text:
                    savings_items += 1
            
            if cost_items > 0:
                insights.append(f"Found {cost_items} cost-related entries")
            if savings_items > 0:
                insights.append(f"Found {savings_items} savings opportunities")
        
        # Infrastructure analysis
        if "infrastructure" in text_lower:
            issue_count = 0
            for row in data_rows:
                row_text = " ".join(row).lower()
                if any(word in row_text for word in ["issue", "problem", "error", "down", "failed"]):
                    issue_count += 1
            
            if issue_count > 0:
                insights.append(f"Found {issue_count} infrastructure issues")
        
        return insights
    
    def get_intelligent_answer(self, query: str) -> str:
        """Provide intelligent answers by analyzing actual file content"""
        query_lower = query.lower()
        
        # Find relevant documents
        relevant_docs = []
        for doc in self.knowledge_base.get("documents", []):
            title = doc.get("title", "").lower()
            content = doc.get("content", "").lower()
            
            score = 0
            query_words = [word for word in query_lower.split() if len(word) > 2]
            
            for word in query_words:
                if word in title:
                    score += 10
                if word in content:
                    score += 5
            
            # Special matching for specific questions
            if "dag" in query_lower and "dag" in title:
                score += 30
            if any(word in query_lower for word in ["how many", "count", "number"]) and doc.get("file_type") == ".xlsx":
                score += 20
            
            if score > 10:
                relevant_docs.append((doc, score))
        
        relevant_docs.sort(key=lambda x: x[1], reverse=True)
        
        if not relevant_docs:
            return self.generate_no_results_response()
        
        # Analyze the top relevant document
        top_doc, _ = relevant_docs[0]
        file_path = top_doc.get("source", "")
        
        # Try to process the actual file
        if file_path and os.path.exists(file_path) and file_path.endswith('.xlsx'):
            content_analysis = self.extract_excel_content(file_path)
            return self.generate_intelligent_response(query, top_doc, content_analysis, relevant_docs)
        else:
            return self.generate_fallback_response(query, relevant_docs)
    
    def generate_intelligent_response(self, query: str, doc: Dict, analysis: Dict, all_docs: List) -> str:
        """Generate intelligent response based on actual file analysis"""
        if "error" in analysis:
            return self.generate_fallback_response(query, all_docs)
        
        response_parts = []
        query_lower = query.lower()
        doc_title = doc.get("title", "Unknown")
        
        # Analyze the content for specific answers
        insights = []
        for sheet in analysis.get("worksheets", []):
            insights.extend(sheet.get("key_insights", []))
        
        # Generate specific answers based on query type
        if any(word in query_lower for word in ["how many", "count", "number"]) and "dag" in query_lower:
            dag_insights = [insight for insight in insights if "dag" in insight.lower()]
            pending_insights = [insight for insight in insights if "pending" in insight.lower()]
            
            if dag_insights or pending_insights:
                response_parts.append("**🎯 Intelligent Analysis:**")
                
                if dag_insights:
                    response_parts.append(f"Based on my analysis of the **{doc_title}** spreadsheet:")
                    for insight in dag_insights:
                        response_parts.append(f"• {insight}")
                
                if pending_insights:
                    for insight in pending_insights:
                        response_parts.append(f"• {insight}")
                
                # Try to extract specific numbers
                total_sheets = analysis.get("summary", {}).get("total_sheets", 0)
                if total_sheets > 0:
                    response_parts.append(f"• Document contains {total_sheets} worksheet(s) with detailed DAG information")
                
                response_parts.append("")
            else:
                response_parts.append("**🎯 Analysis Result:**")
                response_parts.append(f"I analyzed the **{doc_title}** spreadsheet but couldn't find specific DAG count information in the readable cells. The file may contain:")
                response_parts.append("• Complex formulas or protected cells")
                response_parts.append("• Data in charts or pivot tables")
                response_parts.append("• Information that requires manual review")
                response_parts.append("")
        
        elif any(word in query_lower for word in ["cost", "savings"]):
            cost_insights = [insight for insight in insights if any(word in insight.lower() for word in ["cost", "savings"])]
            if cost_insights:
                response_parts.append("**💰 Cost Analysis:**")
                response_parts.append(f"From the **{doc_title}** document:")
                for insight in cost_insights:
                    response_parts.append(f"• {insight}")
                response_parts.append("")
        
        elif "infrastructure" in query_lower:
            infra_insights = [insight for insight in insights if "infrastructure" in insight.lower() or "issue" in insight.lower()]
            if infra_insights:
                response_parts.append("**🏗️ Infrastructure Analysis:**")
                response_parts.append(f"From the **{doc_title}** document:")
                for insight in infra_insights:
                    response_parts.append(f"• {insight}")
                response_parts.append("")
        
        # Add document info
        response_parts.append("**📊 Document Analysis:**")
        response_parts.append(f"• **File**: {doc_title}")
        response_parts.append(f"• **Type**: Excel spreadsheet")
        response_parts.append(f"• **Sheets**: {analysis.get('summary', {}).get('total_sheets', 'Unknown')}")
        sheet_names = analysis.get('summary', {}).get('sheet_names', [])
        if sheet_names:
            response_parts.append(f"• **Worksheets**: {', '.join(sheet_names[:3])}{'...' if len(sheet_names) > 3 else ''}")
        response_parts.append("")
        
        # Intelligent recommendation
        response_parts.append("**💡 Recommendation:**")
        if not insights:
            response_parts.append("The automated analysis couldn't extract specific numbers. Consider:")
            response_parts.append("• Opening the file to check for charts, pivot tables, or protected cells")
            response_parts.append("• Looking for data in formatted tables or summary sections")
        else:
            response_parts.append("Based on the analysis above, review the specific worksheets mentioned for detailed information.")
        
        return "\n".join(response_parts)
    
    def generate_fallback_response(self, query: str, relevant_docs: List) -> str:
        """Fallback when file analysis isn't possible"""
        response_parts = []
        
        if relevant_docs:
            doc, _ = relevant_docs[0]
            doc_title = doc.get("title", "Unknown")
            
            response_parts.append("**🔍 Smart Search Result:**")
            response_parts.append(f"Found the most relevant document: **{doc_title}**")
            response_parts.append("")
            response_parts.append("**⚠️ Analysis Limitation:**")
            response_parts.append("I couldn't perform deep content analysis because:")
            if not EXCEL_AVAILABLE:
                response_parts.append("• Excel processing libraries are not available")
            else:
                response_parts.append("• The source file is not accessible for analysis")
            response_parts.append("")
            response_parts.append("**💡 Intelligent Recommendation:**")
            
            if "dag" in query.lower() and "how many" in query.lower():
                response_parts.append("For DAG counts, look for:")
                response_parts.append("• Tables with DAG names or IDs")
                response_parts.append("• Status columns showing 'Pending', 'In Progress', 'Complete'")
                response_parts.append("• Summary sections or dashboard tabs")
            elif "cost" in query.lower():
                response_parts.append("For cost information, check:")
                response_parts.append("• Budget vs actual columns")
                response_parts.append("• Savings opportunity tables")
                response_parts.append("• Financial summary sheets")
        else:
            response_parts.append("No relevant documents found for your query.")
        
        return "\n".join(response_parts)
    
    def generate_no_results_response(self) -> str:
        """Response when no relevant documents found"""
        return """**❌ No Relevant Documents Found**

Your knowledge base doesn't contain documents matching this query.

**💡 Try asking about:**
• DAG upgrades or EMR systems
• Cost savings and commercial information
• Infrastructure issues and tracking
• Operations excellence and roadmaps"""

def main():
    """Test the intelligent analyzer"""
    print("🧠 Testing Intelligent Document Analyzer...")
    
    analyzer = IntelligentDocumentAnalyzer()
    doc_count = len(analyzer.knowledge_base.get("documents", []))
    print(f"📚 Loaded {doc_count} documents")
    
    test_queries = [
        "How many DAGs are pending to be upgraded?",
        "What are our cost savings opportunities?",
        "Show me infrastructure issues"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"🔍 Query: {query}")
        print("="*60)
        
        answer = analyzer.get_intelligent_answer(query)
        print(answer)
        print()

if __name__ == "__main__":
    main()
