"""
Enterprise-Grade Document Intelligence Chatbot
Production-ready UI/UX with WCAG AA compliance, Responsible AI, and Privacy by Design

Platform: Web (responsive)
Standards: WCAG AA, Responsible AI, Privacy by Design
Brand: Enterprise Medical/Pharmaceutical
"""

import http.server
import socketserver
import json
import uuid
import os
from urllib.parse import parse_qs, urlparse
from pathlib import Path
from scripts.utilities.image_extractor import DocumentImageExtractor
from scripts.utilities.simple_extractor import SimpleDocumentExtractor
from intelligent_query_analyzer import IntelligentQueryAnalyzer

class EnterpriseIntelligenceChatbot:
    def __init__(self):
        # Load knowledge base
        kb_path = os.path.join("knowledge_base", "knowledge_base.json")
        try:
            with open(kb_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
                print(f"[DOCS] Loaded {len(self.knowledge_base.get('documents', []))} documents")
        except FileNotFoundError:
            print("[ERROR] Knowledge base not found!")
            self.knowledge_base = {"documents": []}
        
        self.sessions = {}
        self.extractor = SimpleDocumentExtractor()
        self.image_extractor = DocumentImageExtractor()
        self.query_analyzer = IntelligentQueryAnalyzer()
    
    def create_session(self):
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "history": [],
            "preferences": {
                "theme": "light",
                "store_history": True,
                "accessibility_mode": False
            },
            "feedback": []
        }
        return session_id
    
    def get_intelligent_response(self, session_id, message):
        """Generate intelligent response with metadata for UI - SAME AS SIMPLE_CHATBOT.PY"""
        if not message.strip():
            return {
                "response": "Please enter a query to search the knowledge base.",
                "confidence": 0.0,
                "sources": [],
                "grounding": [],
                "metadata": {
                    "model": "Rule-based Intelligent Analyzer",
                    "processing_time_ms": 0
                }
            }
        
        import time
        start_time = time.time()
        
        # Find relevant documents using SAME logic as simple_chatbot.py
        documents = self.knowledge_base.get("documents", [])
        relevant_docs = []
        
        message_lower = message.lower()
        
        # Smart document matching based on intent and keywords (SAME AS ORIGINAL)
        for doc in documents:
            title = doc.get("title", "").lower()
            description = doc.get("description", "").lower()
            content = doc.get("content", "").lower()
            
            if not description and content:
                description = content
            
            score = 0
            
            # HIGH PRIORITY: Check for batch numbers and product codes in title/content
            # Extract potential batch numbers from query (format: numbers with dashes)
            import re
            batch_numbers = re.findall(r'\d{6,}[-]?\d*', message_lower)
            for batch_num in batch_numbers:
                batch_clean = batch_num.replace('-', '')
                # Check title and content for batch number (with or without dashes)
                if batch_clean in title.replace('-', '') or batch_clean in content.replace('-', ''):
                    score += 50  # VERY HIGH score for batch number match
                    print(f"   [MATCH] Batch number {batch_num} found in {doc.get('title', 'Unknown')}")
            
            # Intent-based scoring (SAME AS ORIGINAL)
            if any(kw in message_lower for kw in ["yescart", "yescarta", "physician", "medical", "therapy"]):
                if "efrm" in title or "qp" in title or "physician" in title or "yescarta" in title:
                    score += 15
                # Also check content
                if "efrm" in content or "qp" in content or "physician" in content or "yescarta" in content:
                    score += 10
            
            # Keyword-based scoring (SAME AS ORIGINAL - check title, description, content)
            message_words = message_lower.split()
            for word in message_words:
                if len(word) > 3:
                    if word in title:
                        score += 10
                    elif word in description:
                        score += 5
                    elif word in content:
                        score += 2
                    
                    # Special boost for medical/pharmaceutical terms
                    if word in ["yescart", "yescarta", "physician", "medical", "efrm", "qp", "therapy", "pharmaceutical", "certificate", "conformance"]:
                        score += 5
            
            # Add to relevant docs if scored (use score > 0 like simple_chatbot)
            if score > 0:
                doc_copy = doc.copy()
                doc_copy['similarity_score'] = score
                doc_copy['file_path'] = doc.get('source', '')
                relevant_docs.append(doc_copy)
        
        # Sort by score (SAME AS ORIGINAL)
        relevant_docs.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
        
        # Apply threshold filtering (SAME AS simple_chatbot)
        min_score_threshold = 5
        if any(term in message_lower for term in ["yescart", "yescarta", "efrm", "physician", "certificate", "conformance"]):
            min_score_threshold = 10  # Higher threshold for specific queries
        
        # Filter by minimum score
        high_relevance_docs = [doc for doc in relevant_docs if doc.get('similarity_score', 0) >= min_score_threshold]
        
        # Use filtered docs or fallback
        if high_relevance_docs:
            relevant_docs = high_relevance_docs[:3]
        elif relevant_docs:
            relevant_docs = relevant_docs[:1]
        else:
            relevant_docs = documents[:3]

        
        print(f"[STATS] Found {len(relevant_docs)} relevant documents for: {message}")
        for doc in relevant_docs[:3]:
            print(f"   [DOC] {doc.get('title', 'Unknown')} (score: {doc.get('similarity_score', 0)})")
        
        # Check if medical/pharmaceutical query
        is_medical = any(kw in message_lower for kw in 
            ['yescart', 'yescarta', 'physician', 'medical', 'therapy', 'batch', 
             'lot', 'item', 'certificate', 'conformance', 'environmental', 
             'monitoring', 'report', 'cqa', 'on-hand', 'status'])
        
        if is_medical and relevant_docs:
            response_data = self._format_medical_response(relevant_docs, message)
        else:
            response_data = self._format_general_response(relevant_docs, message)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # Add metadata
        response_data["metadata"] = {
            "model": "Rule-based Intelligent Analyzer v2.0",
            "processing_time_ms": processing_time,
            "document_count": len(documents),
            "matched_documents": len(relevant_docs),
            "query_type": "medical" if is_medical else "general"
        }
        
        # Store in session history
        if session_id in self.sessions:
            self.sessions[session_id]["history"].append({
                "query": message,
                "response": response_data,
                "timestamp": time.time()
            })
        
        return response_data
    
    def _is_medical_query(self, query):
        """Detect medical/pharmaceutical queries"""
        medical_keywords = ['yescart', 'yescarta', 'physician', 'medical', 'therapy', 
                           'batch', 'lot', 'item', 'certificate', 'conformance', 
                           'environmental', 'monitoring', 'report', 'cqa']
        return any(kw in query.lower() for kw in medical_keywords)
    
    def _find_relevant_documents(self, documents, query):
        """Find relevant documents with intelligent scoring"""
        query_lower = query.lower()
        scored_docs = []
        
        # Extract entities and keywords using intelligent analyzer
        query_analysis = self.query_analyzer.analyze_query(query)
        
        # Get all search keywords including entities
        all_keywords = []
        for entity_list in query_analysis.get('entities', {}).values():
            all_keywords.extend(entity_list)
        all_keywords.extend(query_analysis.get('search_keywords', []))
        
        # Remove duplicates and convert to lowercase
        unique_keywords = list(set([kw.lower() for kw in all_keywords if kw]))
        
        for doc in documents:
            score = 0
            title = doc.get("title", "").lower()
            
            # Score based on entity matches (higher priority)
            for entity_list in query_analysis.get('entities', {}).values():
                for entity in entity_list:
                    if entity.lower() in title:
                        score += 15  # Entities get higher score
            
            # Score based on keyword matches
            for keyword in unique_keywords:
                if len(keyword) > 3 and keyword in title:
                    score += 7
            
            # Score based on query words
            query_words = query_lower.split()
            for word in query_words:
                if len(word) > 3 and word in title:
                    score += 3
            
            # Intent-based scoring
            intent = query_analysis.get('intent', '')
            if intent in ['summary_query', 'detail_query'] and 'report' in title:
                score += 10
            if intent == 'status_query' and any(kw in title for kw in ['status', 'inventory', 'on-hand']):
                score += 10
            
            if score > 0:
                scored_docs.append((doc, score))
        
        # Sort by score and return top 3
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        
        # Debug output
        if scored_docs:
            print(f"[SEARCH] Top matched documents:")
            for doc, doc_score in scored_docs[:3]:
                print(f"   [DOC] {doc.get('title', 'Unknown')} (score: {doc_score})")
        
        return [doc for doc, score in scored_docs[:3]]
    
    def _format_medical_response(self, documents, query):
        """Format medical/pharmaceutical response - SAME LOGIC AS simple_chatbot.py"""
        if not documents:
            return {
                "response": "I couldn't find specific information about that in the knowledge base.",
                "confidence": 0.0,
                "sources": [],
                "grounding": []
            }
        
        # Analyze query using intelligent query analyzer (SAME AS ORIGINAL)
        query_analysis = self.query_analyzer.analyze_query(query)
        intent = query_analysis.get('intent', 'general_query')
        entities_dict = query_analysis.get('entities', {})
        keywords = query_analysis.get('search_keywords', [])
        
        # Extract all entity values from the dict
        entity_values = []
        for entity_list in entities_dict.values():
            entity_values.extend(entity_list)
        
        print(f"\n[QUERY] Query Analysis:")
        print(f"   Intent: {intent}")
        print(f"   Entities: {entities_dict}")
        print(f"   Entity Values: {entity_values}")
        print(f"   Keywords: {keywords}")
        
        # Extract content from documents - CONDITIONAL EXTRACTION (SAME AS ORIGINAL)
        all_content = []
        all_keywords = list(set(entity_values + keywords))

        images = []
        sources = []
        
        for idx, doc in enumerate(documents[:3]):  # Process top 3 documents
            file_path = doc.get('file_path', doc.get('source', ''))
            doc_title = doc.get('title', 'Unknown Document')
            
            print(f"\n[DOC] Processing: {doc_title}")
            print(f"   Path: {file_path}")
            
            if not file_path:
                print(f"   [ERROR] No file path specified for document")
                continue
                
            if not os.path.exists(file_path):
                print(f"   [ERROR] File does not exist at path: {file_path}")
                print(f"   [ERROR] Please ensure the file is accessible or update knowledge_base.json with correct paths")
                continue
            
            # CONDITIONAL EXTRACTION BASED ON INTENT (KEY LOGIC FROM SIMPLE_CHATBOT)
            if intent in ['summary_query', 'detail_query']:
                print(f"   [SEARCH] Extracting FULL document for {intent}")
                # Extract FULL document content for summary/detail queries
                full_extraction = self.extractor.extract_pdf_content(file_path)
                if full_extraction and full_extraction.get('full_text'):
                    combined_content = full_extraction['full_text']
                    print(f"   [OK] Extracted {len(combined_content)} characters (FULL document)")
                    all_content.append(combined_content)
                    
                    # Add source information
                    sources.append({
                        "title": doc_title,
                        "file": os.path.basename(file_path),
                        "relevance": doc.get('similarity_score', 0)
                    })
            else:
                print(f"   [SEARCH] Extracting KEYWORD-based content for {intent}")
                # Extract keyword-based content for status/quantity queries
                extracted_result = self.extractor.extract_and_search(
                    file_path, 
                    all_keywords[:10]  # Use top 10 keywords
                )
                
                if extracted_result and extracted_result.get('matches'):
                    matches = extracted_result['matches'][:10]  # Top 10 matches
                    context_parts = []
                    for match in matches:
                        context = match.get('context', '')
                        if context:
                            context_parts.append(context)
                    
                    if context_parts:
                        combined_content = '\n'.join(context_parts)
                        print(f"   [OK] Extracted {len(combined_content)} characters ({len(context_parts)} matches)")
                        all_content.append(combined_content)
                        
                        # Add source information
                        sources.append({
                            "title": doc_title,
                            "file": os.path.basename(file_path),
                            "relevance": doc.get('similarity_score', 0)
                        })
        
        # Combine all extracted content
        combined_content = '\n\n'.join(all_content)
        
        if not combined_content:
            error_msg = "I found relevant documents but couldn't extract specific information."
            if sources:
                error_msg += f"<br><br><strong>Issue:</strong> The document files are not accessible at their stored locations."
                error_msg += f"<br><strong>Found {len(sources)} matching documents:</strong><ul>"
                for source in sources[:3]:
                    error_msg += f"<li>{source['title']}</li>"
                error_msg += "</ul>"
                error_msg += "<br><strong>Action Required:</strong> Please ensure the knowledge base files are accessible or update the file paths in <code>knowledge_base/knowledge_base.json</code>."
            
            return {
                "response": error_msg,
                "confidence": 0.3,
                "sources": sources,
                "grounding": []
            }
        
        print(f"\n[STATS] Total content extracted: {len(combined_content)} characters from {len(sources)} documents")
        
        # Extract insights using query analyzer (SAME AS ORIGINAL)
        insights = self.query_analyzer.extract_insights_from_content(
            combined_content, 
            query_analysis
        )
        
        print(f"[INSIGHT] Insights extracted: {len(insights.get('key_findings', []))} findings")
        
        # Extract relevant images (SAME AS ORIGINAL)
        visual_keywords = query_analysis.get('visual_keywords', [])
        images_data = []
        if visual_keywords:
            print(f"[IMAGE] Extracting images with keywords: {visual_keywords}")
            images_data = self._extract_relevant_images(
                documents[:2],  # Top 2 documents
                keywords=visual_keywords
            )
            print(f"   Found {len(images_data)} relevant images")
        
        # Convert image dictionaries to base64 strings for query_analyzer
        # query_analyzer.format_html_response() expects List[str], not List[dict]
        images_base64 = []
        if images_data:
            for img in images_data:
                if isinstance(img, dict):
                    # Extract base64 string from dictionary
                    base64_str = img.get('base64', '')
                    if base64_str:
                        images_base64.append(base64_str)
                        print(f"[IMAGE] Added image to response (page {img.get('page', 'unknown')}, source: {img.get('source', 'unknown')})")
                elif isinstance(img, str):
                    # Already a base64 string
                    images_base64.append(img)
            print(f"[IMAGE] Total images prepared for display: {len(images_base64)}")
        
        # Format HTML response using query analyzer (SAME AS ORIGINAL)
        html_response = self.query_analyzer.format_html_response(
            insights,
            query_analysis,
            images_base64  # Pass base64 strings, not dictionaries
        )
        
        # Calculate confidence based on content quality
        confidence = min(0.95, 0.5 + (len(insights.get('key_findings', [])) * 0.1))
        
        # Build grounding information
        grounding = []
        for finding in insights.get('key_findings', [])[:5]:
            grounding.append({
                "text": finding,
                "source": sources[0]["title"] if sources else "Knowledge Base"
            })
        
        return {
            "response": html_response,
            "confidence": confidence,
            "sources": sources,
            "grounding": grounding
        }
    
    def _extract_relevant_images(self, documents, keywords=None):
        """Extract relevant images from documents - SAME AS simple_chatbot.py"""
        images = []
        keywords = keywords or []
        
        print(f"[IMAGE] Starting image extraction with keywords: {keywords}")
        
        for doc in documents:
            file_path = doc.get('file_path', doc.get('source', ''))
            doc_title = doc.get('title', 'Unknown')
            
            if not file_path:
                print(f"[IMAGE] Skipping {doc_title}: No file path")
                continue
                
            if not os.path.exists(file_path):
                print(f"[IMAGE] Skipping {doc_title}: File not found at {file_path}")
                continue
            
            if not file_path.lower().endswith('.pdf'):
                print(f"[IMAGE] Skipping {doc_title}: Not a PDF file")
                continue
            
            print(f"[IMAGE] Attempting extraction from: {doc_title}")
            
            # Extract images using keyword-aware section extraction (SAME AS simple_chatbot.py)
            try:
                image_result = self.image_extractor.extract_pdf_section_images(
                    file_path, 
                    keywords, 
                    max_sections=3
                )
                
                if image_result and isinstance(image_result, dict):
                    print(f"[IMAGE] Result keys: {list(image_result.keys())}")
                    
                    if image_result.get('success') and 'sections' in image_result:
                        sections = image_result['sections']
                        print(f"[IMAGE] Found {len(sections)} sections with images")
                        
                        for i, section in enumerate(sections[:3]):  # Top 3 sections per document
                            if isinstance(section, dict):
                                # Check for both 'image' and 'image_base64' keys (SAME AS simple_chatbot.py)
                                image_data = section.get('image') or section.get('image_base64')
                                
                                if image_data:
                                    print(f"[IMAGE] Section {i}: Found image data (length: {len(image_data)})")
                                    images.append({
                                        'base64': image_data,
                                        'page': section.get('page', 0),
                                        'source': os.path.basename(file_path),
                                        'keywords_found': section.get('keywords_found', []),
                                        'text_preview': section.get('text_preview', '')[:100]
                                    })
                                else:
                                    print(f"[IMAGE] Section {i}: No image data found")
                    else:
                        print(f"[IMAGE] No sections in result or extraction failed")
                else:
                    print(f"[IMAGE] Invalid result format or None")
                    
            except Exception as e:
                print(f"[ERROR] Error extracting images from {file_path}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"[IMAGE] Total images extracted: {len(images)}")
        return images
    
    def _format_general_response(self, documents, query):

        """Format general query response"""
        if not documents:
            return {
                "response": "<p>No relevant documents found for your query.</p>",
                "confidence": 0.0,
                "sources": [],
                "grounding": []
            }
        
        response_html = "<div class='general-response'>"
        response_html += f"<p>Found {len(documents)} relevant document(s):</p>"
        response_html += "<ul>"
        
        sources = []
        for doc in documents:
            title = doc.get("title", "Unknown")
            path = doc.get("source", "")
            response_html += f"<li><strong>{title}</strong></li>"
            sources.append({
                "title": title,
                "path": path,
                "relevance": "Medium"
            })
        
        response_html += "</ul></div>"
        
        return {
            "response": response_html,
            "confidence": 0.6,
            "sources": sources,
            "grounding": []
        }
    
    def _build_medical_html_response(self, insights, images, doc):
        """Build HTML response for medical queries"""
        html = "<div class='medical-response'>"
        
        # Summary
        if insights.get('summary'):
            html += f"<div class='response-summary'>{insights['summary']}</div>"
        
        # Report Summary
        if insights.get('report_summary'):
            html += f"<div class='report-summary'>{insights['report_summary']}</div>"
        
        # Status (if applicable)
        if insights.get('status'):
            status_color = insights['status'].get('color', '#6c757d')
            status_value = insights['status'].get('value', 'UNKNOWN')
            html += f"<div class='status-badge' style='background-color: {status_color};'>"
            html += f"<strong>Status:</strong> {status_value}</div>"
        
        # Key Insights
        if insights.get('relevant_lines'):
            html += "<div class='key-insights'>"
            html += "<h4>Key Findings:</h4><ul>"
            for line in insights['relevant_lines'][:5]:
                html += f"<li>{line}</li>"
            html += "</ul></div>"
        
        # Images
        if images:
            html += "<div class='supporting-images'>"
            html += "<h4>Supporting Documentation:</h4>"
            for img in images:
                page = img.get('page', 0)
                img_data = img.get('image_base64', '')
                if img_data:
                    html += f"<div class='image-container'>"
                    html += f"<p class='image-caption'>Page {page}</p>"
                    html += f"<img src='data:image/png;base64,{img_data}' alt='Document page {page}' loading='lazy' />"
                    html += "</div>"
            html += "</div>"
        
        html += "</div>"
        return html


class EnterpriseChatbotHandler(http.server.SimpleHTTPRequestHandler):
    chatbot = EnterpriseIntelligenceChatbot()
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=None, **kwargs)
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            html = self.create_enterprise_ui()
            self.wfile.write(html.encode('utf-8'))
        else:
            self.send_error(404, "File not found")
    
    def do_POST(self):
        if self.path == '/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            message = data.get('message', '')
            session_id = data.get('session_id')
            
            if not session_id or session_id not in self.chatbot.sessions:
                session_id = self.chatbot.create_session()
            
            response_data = self.chatbot.get_intelligent_response(session_id, message)
            response_data['session_id'] = session_id
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        
        elif self.path == '/feedback':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            session_id = data.get('session_id')
            feedback = data.get('feedback')
            
            if session_id in self.chatbot.sessions:
                self.chatbot.sessions[session_id]['feedback'].append(feedback)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success"}).encode('utf-8'))
        
        else:
            self.send_error(404)
    
    def create_enterprise_ui(self):
        """Create enterprise-grade UI with WCAG AA compliance"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Enterprise Document Intelligence Chatbot - AI-powered gateway to organizational knowledge">
    <title>Document Intelligence Orchestrator</title>
    <style>
        /* ===== DESIGN TOKENS ===== */
        :root {
            /* Brand Colors - Pharmaceutical/Medical Theme */
            --color-primary: #0066cc;
            --color-primary-hover: #0052a3;
            --color-primary-focus: #004080;
            
            --color-secondary: #6c757d;
            --color-success: #28a745;
            --color-warning: #ffc107;
            --color-danger: #dc3545;
            --color-info: #17a2b8;
            
            /* Neutral Palette */
            --color-neutral-50: #f8f9fa;
            --color-neutral-100: #e9ecef;
            --color-neutral-200: #dee2e6;
            --color-neutral-300: #ced4da;
            --color-neutral-400: #adb5bd;
            --color-neutral-500: #6c757d;
            --color-neutral-600: #495057;
            --color-neutral-700: #343a40;
            --color-neutral-800: #212529;
            --color-neutral-900: #000000;
            
            /* Typography */
            --font-family-primary: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', sans-serif;
            --font-family-mono: 'Consolas', 'Monaco', 'Courier New', monospace;
            
            --font-size-xs: 0.75rem;
            --font-size-sm: 0.875rem;
            --font-size-base: 1rem;
            --font-size-lg: 1.125rem;
            --font-size-xl: 1.25rem;
            --font-size-2xl: 1.5rem;
            --font-size-3xl: 1.875rem;
            
            --font-weight-normal: 400;
            --font-weight-medium: 500;
            --font-weight-semibold: 600;
            --font-weight-bold: 700;
            
            --line-height-tight: 1.25;
            --line-height-normal: 1.5;
            --line-height-relaxed: 1.75;
            
            /* Spacing Scale (8px base) */
            --spacing-1: 0.25rem;
            --spacing-2: 0.5rem;
            --spacing-3: 0.75rem;
            --spacing-4: 1rem;
            --spacing-5: 1.25rem;
            --spacing-6: 1.5rem;
            --spacing-8: 2rem;
            --spacing-10: 2.5rem;
            --spacing-12: 3rem;
            
            /* Border Radius */
            --radius-sm: 0.25rem;
            --radius-md: 0.5rem;
            --radius-lg: 0.75rem;
            --radius-xl: 1rem;
            --radius-full: 9999px;
            
            /* Elevation (Shadows) */
            --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
            
            /* Focus Ring (WCAG AA) */
            --focus-ring: 0 0 0 3px rgba(0, 102, 204, 0.4);
            
            /* Transitions */
            --transition-fast: 150ms ease-in-out;
            --transition-base: 250ms ease-in-out;
            --transition-slow: 350ms ease-in-out;
        }
        
        /* Dark Theme */
        [data-theme="dark"] {
            --color-primary: #4dabf7;
            --color-neutral-50: #212529;
            --color-neutral-100: #343a40;
            --color-neutral-900: #f8f9fa;
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.4);
        }
        
        /* ===== RESET & BASE STYLES ===== */
        *, *::before, *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        
        html {
            font-size: 16px;
            scroll-behavior: smooth;
        }
        
        body {
            font-family: var(--font-family-primary);
            font-size: var(--font-size-base);
            line-height: var(--line-height-normal);
            color: var(--color-neutral-800);
            background-color: var(--color-neutral-50);
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }
        
        /* ===== SKIP LINK (A11Y) ===== */
        .skip-link {
            position: absolute;
            top: -40px;
            left: 0;
            background: var(--color-primary);
            color: white;
            padding: var(--spacing-2) var(--spacing-4);
            text-decoration: none;
            border-radius: var(--radius-md);
            z-index: 100;
        }
        
        .skip-link:focus {
            top: var(--spacing-2);
            outline: none;
            box-shadow: var(--focus-ring);
        }
        
        /* ===== LAYOUT ===== */
        .app-container {
            display: flex;
            flex-direction: column;
            height: 100vh;
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            box-shadow: var(--shadow-lg);
        }
        
        /* ===== HEADER ===== */
        .app-header {
            background: #c5203f;
            /* Gilead Red (Brand Page 58) */
            color: white;
            padding: 1.5rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 3px solid rgba(255,255,255,0.2);
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .app-header h1 {
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.02em;
        }
        
        .app-header .tagline {
            font-size: 0.875rem;
            opacity: 0.95;
            margin-top: 0.25rem;
            font-weight: 300;
        }
        
        .header-actions {
            display: flex;
            gap: var(--spacing-3);
            align-items: center;
        }
        
        /* ===== CONTROLS (WCAG AA Buttons) ===== */
        .btn {
            font-family: var(--font-family-primary);
            font-size: var(--font-size-sm);
            font-weight: var(--font-weight-medium);
            padding: var(--spacing-2) var(--spacing-4);
            border: none;
            border-radius: var(--radius-md);
            cursor: pointer;
            transition: all var(--transition-fast);
            display: inline-flex;
            align-items: center;
            gap: var(--spacing-2);
            text-decoration: none;
        }
        
        .btn:focus {
            outline: none;
            box-shadow: var(--focus-ring);
        }
        
        .btn-icon {
            background: rgba(255, 255, 255, 0.2);
            color: white;
            padding: var(--spacing-2);
            border-radius: var(--radius-md);
        }
        
        .btn-icon:hover {
            background: rgba(255, 255, 255, 0.3);
        }
        
        .btn-primary {
            background: var(--color-primary);
            color: white;
        }
        
        .btn-primary:hover:not(:disabled) {
            background: var(--color-primary-hover);
        }
        
        .btn-primary:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        /* ===== MAIN CONTENT AREA ===== */
        .chat-container {
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        /* ===== MESSAGES AREA ===== */
        .messages-area {
            flex: 1;
            overflow-y: auto;
            padding: var(--spacing-6);
            background: var(--color-neutral-50);
            scroll-behavior: smooth;
        }
        
        /* Empty State */
        .empty-state {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100%;
            text-align: center;
            padding: var(--spacing-8);
        }
        
        .empty-state-icon {
            font-size: 4rem;
            margin-bottom: var(--spacing-4);
            opacity: 0.3;
        }
        
        .empty-state h2 {
            font-size: var(--font-size-2xl);
            color: var(--color-neutral-700);
            margin-bottom: var(--spacing-3);
        }
        
        .empty-state p {
            color: var(--color-neutral-500);
            max-width: 500px;
            margin-bottom: var(--spacing-6);
        }
        
        .example-queries {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: var(--spacing-3);
            width: 100%;
            max-width: 800px;
        }
        
        .example-query {
            background: white;
            padding: 1rem;
            border-radius: 12px;
            border: 2px solid #e9ecef;
            cursor: pointer;
            transition: all 0.2s ease;
            text-align: left;
        }
        
        .example-query:hover {
            border-color: #C8102E;
            /* Gilead Red */
            box-shadow: 0 4px 12px rgba(200, 16, 46, 0.2);
            transform: translateY(-2px);
        }
        
        .example-query:focus {
            outline: none;
            box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.3);
        }
        
        .example-query strong {
            color: #C8102E;
            /* Gilead Red */
            display: block;
            margin-bottom: 0.5rem;
            font-size: 1rem;
        }
        
        /* ===== MESSAGE BUBBLES ===== */
        .message {
            margin-bottom: var(--spacing-6);
            animation: fadeIn var(--transition-base);
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .message-header {
            display: flex;
            align-items: center;
            gap: var(--spacing-2);
            margin-bottom: var(--spacing-2);
        }
        
        .message-avatar {
            width: 32px;
            height: 32px;
            border-radius: var(--radius-full);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: var(--font-weight-bold);
            font-size: var(--font-size-sm);
        }
        
        .message-avatar.user {
            background: #C8102E;
            /* Gilead Red */
            color: white;
            font-weight: 600;
        }
        
        .message-avatar.assistant {
            background: #e9ecef;
            color: #495057;
            font-weight: 600;
        }
        
        .message-meta {
            font-size: var(--font-size-xs);
            color: var(--color-neutral-500);
        }
        
        .message-bubble {
            background: white;
            padding: var(--spacing-4);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-sm);
            max-width: 100%;
        }
        
        .message.user .message-bubble {
            background: #C8102E;
            /* Gilead Red */
            color: white;
            margin-left: 44px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(200, 16, 46, 0.2);
        }
        
        /* ===== RESPONSE COMPONENTS ===== */
        .response-summary {
            font-size: var(--font-size-lg);
            font-weight: var(--font-weight-semibold);
            margin-bottom: var(--spacing-4);
            color: var(--color-neutral-800);
        }
        
        .report-summary {
            background: var(--color-neutral-50);
            padding: var(--spacing-4);
            border-radius: var(--radius-md);
            border-left: 4px solid var(--color-primary);
            margin: var(--spacing-4) 0;
        }
        
        .report-summary h4 {
            font-size: var(--font-size-base);
            font-weight: var(--font-weight-semibold);
            margin-bottom: var(--spacing-2);
        }
        
        .status-badge {
            display: inline-block;
            padding: var(--spacing-2) var(--spacing-4);
            border-radius: var(--radius-md);
            color: white;
            font-weight: var(--font-weight-semibold);
            margin: var(--spacing-3) 0;
        }
        
        .key-insights ul {
            list-style-position: inside;
            padding-left: 0;
        }
        
        .key-insights li {
            margin-bottom: var(--spacing-2);
            color: var(--color-neutral-700);
        }
        
        .supporting-images {
            margin-top: var(--spacing-4);
        }
        
        .image-container {
            margin: var(--spacing-3) 0;
        }
        
        .image-caption {
            font-size: var(--font-size-sm);
            color: var(--color-neutral-600);
            margin-bottom: var(--spacing-2);
            font-weight: var(--font-weight-medium);
        }
        
        .supporting-images img {
            max-width: 100%;
            height: auto;
            border-radius: var(--radius-md);
            box-shadow: var(--shadow-md);
            border: 1px solid var(--color-neutral-200);
        }
        
        /* ===== CONFIDENCE & GROUNDING UI (Responsible AI) ===== */
        .response-metadata {
            margin-top: var(--spacing-4);
            padding-top: var(--spacing-4);
            border-top: 1px solid var(--color-neutral-200);
        }
        
        .confidence-indicator {
            display: flex;
            align-items: center;
            gap: var(--spacing-3);
            margin-bottom: var(--spacing-3);
        }
        
        .confidence-bar {
            flex: 1;
            height: 8px;
            background: var(--color-neutral-200);
            border-radius: var(--radius-full);
            overflow: hidden;
        }
        
        .confidence-fill {
            height: 100%;
            background: var(--color-success);
            transition: width var(--transition-base);
        }
        
        .confidence-fill.medium {
            background: var(--color-warning);
        }
        
        .confidence-fill.low {
            background: var(--color-danger);
        }
        
        .sources-toggle {
            background: none;
            border: 2px solid #C8102E;
            /* Gilead Red */
            color: #C8102E;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.875rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        
        .sources-toggle:hover {
            background: #C8102E;
            /* Gilead Red */
            color: white;
            transform: translateY(-1px);
            box-shadow: 0 2px 8px rgba(200, 16, 46, 0.2);
        }
        
        .sources-drawer {
            background: var(--color-neutral-50);
            padding: var(--spacing-4);
            border-radius: var(--radius-md);
            margin-top: var(--spacing-3);
            border: 1px solid var(--color-neutral-200);
        }
        
        .sources-drawer h4 {
            font-size: var(--font-size-sm);
            font-weight: var(--font-weight-semibold);
            margin-bottom: var(--spacing-3);
            color: var(--color-neutral-700);
        }
        
        .source-item {
            padding: var(--spacing-3);
            background: white;
            border-radius: var(--radius-sm);
            margin-bottom: var(--spacing-2);
            border: 1px solid var(--color-neutral-200);
        }
        
        .source-item strong {
            color: var(--color-neutral-800);
        }
        
        .source-item small {
            color: var(--color-neutral-500);
            font-size: var(--font-size-xs);
        }
        
        /* ===== FEEDBACK UI (Responsible AI) ===== */
        .feedback-controls {
            display: flex;
            gap: var(--spacing-2);
            margin-top: var(--spacing-3);
        }
        
        .feedback-btn {
            background: none;
            border: 1px solid #dee2e6;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.875rem;
            color: #6c757d;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            gap: 0.25rem;
        }
        
        .feedback-btn:hover {
            border-color: #C8102E;
            /* Gilead Red */
            color: #C8102E;
            transform: translateY(-1px);
        }
        
        .feedback-btn.active {
            background: #C8102E;
            /* Gilead Red */
            color: white;
            border-color: #C8102E;
        }
        
        /* ===== TYPING INDICATOR ===== */
        .typing-indicator {
            display: flex;
            gap: var(--spacing-1);
            padding: var(--spacing-3);
        }
        
        .typing-dot {
            width: 8px;
            height: 8px;
            border-radius: var(--radius-full);
            background: var(--color-neutral-400);
            animation: typing 1.4s infinite;
        }
        
        .typing-dot:nth-child(2) { animation-delay: 0.2s; }
        .typing-dot:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typing {
            0%, 60%, 100% { transform: translateY(0); }
            30% { transform: translateY(-10px); }
        }
        
        /* ===== INPUT AREA ===== */
        .input-area {
            background: white;
            padding: var(--spacing-4) var(--spacing-6);
            border-top: 1px solid var(--color-neutral-200);
            box-shadow: var(--shadow-lg);
        }
        
        .input-container {
            display: flex;
            gap: var(--spacing-3);
            align-items: flex-end;
            max-width: 900px;
            margin: 0 auto;
        }
        
        .input-wrapper {
            flex: 1;
            position: relative;
        }
        
        .input-field {
            width: 100%;
            padding: 0.75rem 1rem;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            font-size: 1rem;
            font-family: var(--font-family-primary);
            resize: none;
            transition: all 0.2s ease;
            min-height: 52px;
            max-height: 150px;
            line-height: 1.5;
        }
        
        .input-field:focus {
            outline: none;
            border-color: #C8102E;
            /* Gilead Red */
            box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.1);
        }
        
        .input-field::placeholder {
            color: #adb5bd;
        }
        
        .send-button {
            padding: 0.75rem 2rem;
            background: #C8102E;
            /* Gilead Red */
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            height: 52px;
            min-width: 100px;
        }
        
        .send-button:hover:not(:disabled) {
            background: #a00d25;
            /* Darker Gilead Red */
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(200, 16, 46, 0.3);
        }
        
        .send-button:focus {
            outline: none;
            box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.3);
        }
        
        .send-button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .clear-button {
            padding: 0.75rem 1.5rem;
            background: #f8f9fa;
            color: #495057;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            height: 52px;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .clear-button:hover:not(:disabled) {
            background: #dc3545;
            color: white;
            border-color: #dc3545;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(220, 53, 69, 0.3);
        }
        
        .clear-button:focus {
            outline: none;
            box-shadow: 0 0 0 3px rgba(220, 53, 69, 0.3);
        }
        
        .clear-button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        /* ===== PRIVACY NOTICE (Privacy by Design) ===== */
        .privacy-notice {
            background: #f8f9fa;
            padding: 0.75rem 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            font-size: 0.875rem;
            color: #6c757d;
            display: flex;
            align-items: start;
            gap: 0.5rem;
            border-left: 3px solid #C8102E;
            /* Gilead Red */
        }
        
        .privacy-notice a {
            color: #C8102E;
            /* Gilead Red */
            text-decoration: none;
            font-weight: 500;
        }
        
        .privacy-notice a:hover {
            text-decoration: underline;
        }
        
        /* ===== ACCESSIBILITY: Reduced Motion ===== */
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }
        
        /* ===== RESPONSIVE: Mobile ===== */
        @media (max-width: 768px) {
            .app-header {
                padding: 1rem 1.5rem;
            }
            
            .app-header h1 {
                font-size: 1.25rem;
            }
            
            .messages-area {
                padding: 1rem;
            }
            
            .input-area {
                padding: 0.75rem 1rem;
            }
            
            .example-queries {
                grid-template-columns: 1fr;
            }
            
            .input-container {
                flex-wrap: wrap;
            }
            
            .input-wrapper {
                flex: 1 1 100%;
            }
            
            .send-button, .clear-button {
                flex: 1;
                min-width: 100px;
            }
        }
        
        /* ===== PRINT STYLES ===== */
        @media print {
            .app-header, .input-area, .feedback-controls, .header-actions {
                display: none;
            }
            
            .messages-area {
                overflow: visible;
            }
        }
    </style>
</head>
<body>
    <!-- Skip Link for Keyboard Navigation (WCAG AA) -->
    <a href="#main-content" class="skip-link">Skip to main content</a>
    
    <div class="app-container" role="application" aria-label="Document Intelligence Chatbot">
        <!-- Header -->
        <header class="app-header" role="banner">
            <div>
                <h1>Document Intelligence Orchestrator</h1>
                <p class="tagline">AI-powered gateway to organizational knowledge • Evidence-Based Insights</p>
            </div>
            <div class="header-actions">
                <button class="btn btn-icon" 
                        aria-label="Settings" 
                        title="Settings"
                        onclick="toggleSettings()">
                    ⚙️
                </button>
                <button class="btn btn-icon" 
                        aria-label="Help" 
                        title="Help & Documentation"
                        onclick="showHelp()">
                    ❓
                </button>
            </div>
        </header>
        
        <!-- Main Chat Container -->
        <main class="chat-container" id="main-content" role="main">
            <!-- Messages Area -->
            <div class="messages-area" 
                 id="messagesArea" 
                 role="log" 
                 aria-live="polite" 
                 aria-atomic="false"
                 aria-label="Conversation messages">
                <!-- Empty State -->
                <div class="empty-state" id="emptyState">
                    <div class="empty-state-icon" aria-hidden="true">📚</div>
                    <h2>Welcome to Document Intelligence</h2>
                    <p>Ask questions about your documents, reports, and organizational knowledge</p>
                    <div class="example-queries" role="list">
                        <button class="example-query" 
                                role="listitem" 
                                onclick="selectExample(this)"
                                aria-label="Example query: Certificate of Conformance">
                            <strong>📄 Certificate Query</strong>
                            <p style="margin-top: 0.5rem; font-size: 0.875rem; color: #6c757d;">
                                What is the CERTIFICATE of CONFORMANCE for Medicinal Product 767577216-01?
                            </p>
                        </button>
                        <button class="example-query" 
                                role="listitem" 
                                onclick="selectExample(this)"
                                aria-label="Example query: Status Check">
                            <strong>📊 Status Check</strong>
                            <p style="margin-top: 0.5rem; font-size: 0.875rem; color: #6c757d;">
                                What is the On-Hand status for Item Number KF001723-D2?
                            </p>
                        </button>
                        <button class="example-query" 
                                role="listitem" 
                                onclick="selectExample(this)"
                                aria-label="Example query: Report Summary">
                            <strong>📑 Report Summary</strong>
                            <p style="margin-top: 0.5rem; font-size: 0.875rem; color: #6c757d;">
                                Provide summary of Final Environmental Monitoring Report
                            </p>
                        </button>
                        <button class="example-query" 
                                role="listitem" 
                                onclick="selectExample(this)"
                                aria-label="Example query: CQA Information">
                            <strong>🔬 CQA Query</strong>
                            <p style="margin-top: 0.5rem; font-size: 0.875rem; color: #6c757d;">
                                Tell me about CQA for Yescarta
                            </p>
                        </button>
                    </div>
                </div>
            </div>
            
            <!-- Input Area -->
            <div class="input-area" role="region" aria-label="Message input">
                <!-- Privacy Notice (Privacy by Design) -->
                <div class="privacy-notice" role="status">
                    <span aria-hidden="true">🔒</span>
                    <p>
                        Your queries are processed locally and confidentially. 
                        <a href="#" onclick="showPrivacyPolicy(); return false;">Privacy Policy</a> | 
                        <a href="#" onclick="showDataUsage(); return false;">Data Usage</a>
                    </p>
                </div>
                
                <div class="input-container">
                    <div class="input-wrapper">
                        <label for="messageInput" class="sr-only">Enter your question</label>
                        <textarea id="messageInput" 
                                  class="input-field" 
                                  placeholder="Ask about documents, certifications, reports..."
                                  rows="1"
                                  aria-label="Message input"
                                  onkeydown="handleKeyPress(event)"
                                  oninput="autoResize(this)"></textarea>
                    </div>
                    <button id="clearButton" 
                            class="clear-button" 
                            onclick="clearChat()"
                            aria-label="Clear chat history"
                            title="Clear chat history">
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
                            <path d="M2.5 1a1 1 0 0 0-1 1v1a1 1 0 0 0 1 1H3v9a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2V4h.5a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1H10a1 1 0 0 0-1-1H7a1 1 0 0 0-1 1H2.5zm3 4a.5.5 0 0 1 .5.5v7a.5.5 0 0 1-1 0v-7a.5.5 0 0 1 .5-.5zM8 5a.5.5 0 0 1 .5.5v7a.5.5 0 0 1-1 0v-7A.5.5 0 0 1 8 5zm3 .5v7a.5.5 0 0 1-1 0v-7a.5.5 0 0 1 1 0z"/>
                        </svg>
                        Clear
                    </button>
                    <button id="sendButton" 
                            class="send-button btn-primary" 
                            onclick="sendMessage()"
                            aria-label="Send message">
                        Send
                    </button>
                </div>
            </div>
        </main>
    </div>
    
    <script>
        // ===== STATE MANAGEMENT =====
        let sessionId = null;
        let isProcessing = false;
        
        // ===== EXAMPLE QUERY SELECTION =====
        function selectExample(button) {
            const queryText = button.querySelector('p').textContent.trim();
            document.getElementById('messageInput').value = queryText;
            document.getElementById('messageInput').focus();
        }
        
        // ===== AUTO-RESIZE TEXTAREA =====
        function autoResize(textarea) {
            textarea.style.height = 'auto';
            textarea.style.height = Math.min(textarea.scrollHeight, 150) + 'px';
        }
        
        // ===== KEYBOARD HANDLER =====
        function handleKeyPress(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
            }
        }
        
        // ===== SEND MESSAGE =====
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (!message || isProcessing) return;
            
            // Hide empty state
            const emptyState = document.getElementById('emptyState');
            if (emptyState) {
                emptyState.style.display = 'none';
            }
            
            isProcessing = true;
            updateSendButton(true);
            
            // Add user message
            addMessage('user', message);
            input.value = '';
            input.style.height = 'auto';
            
            // Show typing indicator
            const typingId = addTypingIndicator();
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message, session_id: sessionId })
                });
                
                const data = await response.json();
                sessionId = data.session_id;
                
                // Remove typing indicator
                removeTypingIndicator(typingId);
                
                // Add assistant response
                addAssistantMessage(data);
                
            } catch (error) {
                removeTypingIndicator(typingId);
                addMessage('system', '⚠️ An error occurred. Please try again.', 'error');
            } finally {
                isProcessing = false;
                updateSendButton(false);
                input.focus();
            }
        }
        
        // ===== CLEAR CHAT =====
        function clearChat() {
            // Confirm before clearing
            const confirmClear = confirm('Are you sure you want to clear the chat history? This action cannot be undone.');
            
            if (!confirmClear) {
                return;
            }
            
            // Clear messages area
            const messagesArea = document.getElementById('messagesArea');
            messagesArea.innerHTML = '';
            
            // Show empty state again
            const emptyState = document.getElementById('emptyState');
            if (emptyState) {
                emptyState.style.display = 'flex';
            }
            
            // Reset session ID to start fresh
            sessionId = null;
            
            // Clear input field
            const input = document.getElementById('messageInput');
            input.value = '';
            input.style.height = 'auto';
            
            // Announce to screen readers
            const announcement = document.createElement('div');
            announcement.setAttribute('role', 'status');
            announcement.setAttribute('aria-live', 'polite');
            announcement.className = 'sr-only';
            announcement.textContent = 'Chat history cleared successfully';
            document.body.appendChild(announcement);
            
            setTimeout(() => {
                document.body.removeChild(announcement);
            }, 1000);
            
            // Focus on input field
            input.focus();
            
            console.log('[CLEAR] Chat history cleared');
        }
        
        // ===== ADD USER MESSAGE =====
        function addMessage(sender, content, type = 'normal') {
            const messagesArea = document.getElementById('messagesArea');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${sender}`;
            messageDiv.setAttribute('role', 'article');
            
            const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            
            let avatar = '';
            let label = '';
            
            if (sender === 'user') {
                avatar = 'U';
                label = 'You';
            } else if (sender === 'assistant') {
                avatar = 'AI';
                label = 'Assistant';
            } else {
                avatar = 'ℹ️';
                label = 'System';
            }
            
            messageDiv.innerHTML = `
                <div class="message-header">
                    <div class="message-avatar ${sender}" aria-hidden="true">${avatar}</div>
                    <span class="message-meta">
                        <strong>${label}</strong> • ${timestamp}
                    </span>
                </div>
                <div class="message-bubble">
                    ${content}
                </div>
            `;
            
            messagesArea.appendChild(messageDiv);
            scrollToBottom();
        }
        
        // ===== ADD ASSISTANT MESSAGE WITH METADATA =====
        function addAssistantMessage(data) {
            const messagesArea = document.getElementById('messagesArea');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message assistant';
            messageDiv.setAttribute('role', 'article');
            
            const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            const confidence = Math.round(data.confidence * 100);
            
            let confidenceClass = 'high';
            let confidenceLabel = 'High';
            if (confidence < 70) {
                confidenceClass = 'medium';
                confidenceLabel = 'Medium';
            }
            if (confidence < 50) {
                confidenceClass = 'low';
                confidenceLabel = 'Low';
            }
            
            const sourcesHtml = data.sources && data.sources.length > 0 ? `
                <div class="response-metadata">
                    <div class="confidence-indicator" role="status" aria-label="Response confidence: ${confidenceLabel}">
                        <span style="font-size: 0.875rem; color: #6c757d; min-width: 80px;">
                            Confidence: ${confidence}%
                        </span>
                        <div class="confidence-bar">
                            <div class="confidence-fill ${confidenceClass}" 
                                 style="width: ${confidence}%"
                                 role="progressbar" 
                                 aria-valuenow="${confidence}" 
                                 aria-valuemin="0" 
                                 aria-valuemax="100"></div>
                        </div>
                    </div>
                    <button class="sources-toggle" 
                            onclick="toggleSources(this)"
                            aria-expanded="false"
                            aria-controls="sources-${Date.now()}">
                        📚 View Sources (${data.sources.length})
                    </button>
                    <div class="sources-drawer" 
                         id="sources-${Date.now()}" 
                         style="display: none;"
                         role="region"
                         aria-label="Source documents">
                        <h4>Source Documents:</h4>
                        ${data.sources.map(source => `
                            <div class="source-item">
                                <strong>${source.title}</strong><br>
                                <small>Relevance: ${source.relevance} ${source.pages ? '• Pages: ' + source.pages.join(', ') : ''}</small>
                            </div>
                        `).join('')}
                    </div>
                </div>
            ` : '';
            
            const metadataHtml = data.metadata ? `
                <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #dee2e6; font-size: 0.75rem; color: #6c757d;">
                    <strong>Model:</strong> ${data.metadata.model} • 
                    <strong>Processing:</strong> ${data.metadata.processing_time_ms}ms
                </div>
            ` : '';
            
            messageDiv.innerHTML = `
                <div class="message-header">
                    <div class="message-avatar assistant" aria-hidden="true">AI</div>
                    <span class="message-meta">
                        <strong>Assistant</strong> • ${timestamp}
                    </span>
                </div>
                <div class="message-bubble">
                    ${data.response}
                    ${sourcesHtml}
                    ${metadataHtml}
                    <div class="feedback-controls" role="group" aria-label="Feedback controls">
                        <button class="feedback-btn" 
                                onclick="submitFeedback(this, 'helpful')"
                                aria-label="Mark as helpful">
                            👍 Helpful
                        </button>
                        <button class="feedback-btn" 
                                onclick="submitFeedback(this, 'not-helpful')"
                                aria-label="Mark as not helpful">
                            👎 Not helpful
                        </button>
                        <button class="feedback-btn" 
                                onclick="reportIssue()"
                                aria-label="Report an issue">
                            ⚠️ Report issue
                        </button>
                    </div>
                </div>
            `;
            
            messagesArea.appendChild(messageDiv);
            scrollToBottom();
        }
        
        // ===== TYPING INDICATOR =====
        function addTypingIndicator() {
            const messagesArea = document.getElementById('messagesArea');
            const typingDiv = document.createElement('div');
            const id = 'typing-' + Date.now();
            typingDiv.id = id;
            typingDiv.className = 'message assistant';
            typingDiv.setAttribute('aria-live', 'polite');
            typingDiv.setAttribute('aria-label', 'Assistant is typing');
            
            typingDiv.innerHTML = `
                <div class="message-header">
                    <div class="message-avatar assistant" aria-hidden="true">AI</div>
                    <span class="message-meta"><strong>Assistant</strong> • typing...</span>
                </div>
                <div class="message-bubble">
                    <div class="typing-indicator">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                </div>
            `;
            
            messagesArea.appendChild(typingDiv);
            scrollToBottom();
            return id;
        }
        
        function removeTypingIndicator(id) {
            const element = document.getElementById(id);
            if (element) element.remove();
        }
        
        // ===== TOGGLE SOURCES =====
        function toggleSources(button) {
            const drawer = button.nextElementSibling;
            const isExpanded = button.getAttribute('aria-expanded') === 'true';
            
            drawer.style.display = isExpanded ? 'none' : 'block';
            button.setAttribute('aria-expanded', !isExpanded);
            button.textContent = isExpanded ? 
                button.textContent.replace('Hide', 'View') : 
                button.textContent.replace('View', 'Hide');
        }
        
        // ===== FEEDBACK =====
        function submitFeedback(button, type) {
            button.classList.add('active');
            
            // Disable other feedback buttons in the same group
            const group = button.parentElement;
            Array.from(group.children).forEach(btn => {
                if (btn !== button && btn.classList.contains('feedback-btn')) {
                    btn.disabled = true;
                    btn.style.opacity = '0.5';
                }
            });
            
            // Send feedback to server
            fetch('/feedback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    session_id: sessionId, 
                    feedback: { type, timestamp: Date.now() }
                })
            });
            
            // Announce to screen readers
            const announcement = document.createElement('div');
            announcement.setAttribute('role', 'status');
            announcement.setAttribute('aria-live', 'polite');
            announcement.className = 'sr-only';
            announcement.textContent = 'Feedback submitted. Thank you!';
            document.body.appendChild(announcement);
            setTimeout(() => announcement.remove(), 1000);
        }
        
        function reportIssue() {
            alert('Issue reporting feature coming soon. For now, please contact support.');
        }
        
        // ===== UTILITY FUNCTIONS =====
        function updateSendButton(disabled) {
            const button = document.getElementById('sendButton');
            button.disabled = disabled;
            button.textContent = disabled ? 'Sending...' : 'Send';
        }
        
        function scrollToBottom() {
            const messagesArea = document.getElementById('messagesArea');
            messagesArea.scrollTop = messagesArea.scrollHeight;
        }
        
        // ===== SETTINGS & HELP =====
        function toggleSettings() {
            alert('Settings panel coming soon: Theme, Accessibility, Privacy preferences');
        }
        
        function showHelp() {
            alert('Help documentation coming soon. For assistance, contact your administrator.');
        }
        
        function showPrivacyPolicy() {
            alert('Privacy Policy: Your data is processed locally and not shared with third parties.');
        }
        
        function showDataUsage() {
            alert('Data Usage: Queries are used to improve responses. You can opt out in Settings.');
        }
        
        // ===== SCREEN READER ONLY CLASS =====
        const style = document.createElement('style');
        style.textContent = '.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); border: 0; }';
        document.head.appendChild(style);
        
        // ===== INITIALIZE =====
        document.getElementById('messageInput').focus();
    </script>
</body>
</html>
"""

def main():
    PORT = 8092
    print("[STARTUP] Starting Enterprise Document Intelligence Chatbot...")
    print("[STARTUP] Production-ready UI with WCAG AA compliance")
    print("[STARTUP] Privacy by Design & Responsible AI built-in")
    
    with socketserver.TCPServer(("127.0.0.1", PORT), EnterpriseChatbotHandler) as httpd:
        print(f"\n[SERVER] Enterprise chatbot running at http://127.0.0.1:{PORT}")
        print("[SERVER] Features: Accessibility, Citations, Feedback, Confidence Indicators")
        print("\nPress Ctrl+C to stop")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[SHUTDOWN] Chatbot stopped")

if __name__ == "__main__":
    main()

