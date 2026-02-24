import http.server
import socketserver
import json
import uuid
import re
import os
import PyPDF2
from urllib.parse import parse_qs, urlparse
from pathlib import Path
from scripts.utilities.image_extractor import DocumentImageExtractor
from scripts.utilities.simple_extractor import SimpleDocumentExtractor
from intelligent_query_analyzer import IntelligentQueryAnalyzer

class IntelligentChatbot:
    def __init__(self):
        # Load knowledge base
        kb_path = os.path.join("knowledge_base", "knowledge_base.json")
        try:
            with open(kb_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
                print(f"📚 Loaded {len(self.knowledge_base.get('documents', []))} documents for intelligent analysis")
        except FileNotFoundError:
            print("❌ Knowledge base not found!")
            self.knowledge_base = {"documents": []}
        
        self.sessions = {}
        self.extractor = SimpleDocumentExtractor()
        self.image_extractor = DocumentImageExtractor()
        self.query_analyzer = IntelligentQueryAnalyzer()
    
    def create_session(self):
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {"history": []}
        return session_id
    
    def analyze_query_intent(self, message):
        """Analyze user query to understand intent"""
        message_lower = message.lower()
        
        intents = {
            "dag_upgrade": ["dag", "upgrade", "migration", "modernize"],
            "cost_analysis": ["cost", "savings", "budget", "expense", "financial"],
            "infrastructure": ["infrastructure", "server", "hardware", "capacity"],
            "commercial": ["commercial", "business", "revenue", "profit"],
            "medical": ["yescart", "physician", "medical", "therapy", "efrm", "qp", "doctor", "healthcare"],
            "general": []
        }
        
        for intent, keywords in intents.items():
            if any(keyword in message_lower for keyword in keywords):
                return intent
        
        return "general"
    
    def analyze_extracted_content(self, extracted_content, query, intent):
        """Analyze extracted document content to generate specific insights"""
        import re  # Import at function level
        
        if not extracted_content or "matches" not in extracted_content:
            return []
        
        matches = extracted_content["matches"]
        if not matches:
            return []
        
        # Combine all extracted text for analysis
        combined_text = " ".join([match["context"] for match in matches]).lower()
        query_lower = query.lower()
        
        insights = []
        
        # Analyze for specific FRM/EFRM numbers
        frm_pattern = r'(frm|efrm)[-\s]?(\d{4,6})'
        frm_matches = re.findall(frm_pattern, combined_text, re.IGNORECASE)
        
        if frm_matches and any("frm" in query_lower for x in ["frm", "efrm"]):
            frm_numbers = [f"{prefix.upper()}-{number}" for prefix, number in frm_matches]
            insights.append(f"🔬 **FRM Analysis:**")
            insights.append(f"Document references FRM numbers: {', '.join(set(frm_numbers[:3]))}")
            
            # Look for status indicators in the content
            status_keywords = ["approved", "pending", "completed", "reviewed", "acceptable", "conformance"]
            found_statuses = [status for status in status_keywords if status in combined_text]
            
            if found_statuses:
                insights.append(f"Status indicators found: {', '.join(found_statuses)}")
        
        # Analyze for CQA-specific information
        if "cqa" in query_lower or "quality" in query_lower:
            cqa_insights = []
            
            if "comprehensive quality assessment" in combined_text:
                cqa_insights.append("Document contains Comprehensive Quality Assessment (CQA) data")
            
            if "certificate of conformance" in combined_text:
                cqa_insights.append("Certificate of Conformance referenced")
            
            if "final product" in combined_text:
                cqa_insights.append("Final product quality specifications included")
            
            if "deviation" in combined_text:
                cqa_insights.append("Quality deviation analysis present")
                
            if cqa_insights:
                insights.append(f"📋 **Quality Assessment Details:**")
                insights.extend(cqa_insights)
        
        # Analyze for Yescarta-specific information
        if "yescart" in query_lower or "yescarta" in combined_text:
            yescarta_insights = []
            
            if "axicabtagene ciloleucel" in combined_text:
                yescarta_insights.append("🧬 **Active Ingredient:** Axicabtagene ciloleucel")
            
            if "commercial" in combined_text and "product" in combined_text:
                yescarta_insights.append("📋 **Documentation Type:** Commercial product documentation")
            
            if "batch" in combined_text or "lot" in combined_text:
                yescarta_insights.append("📦 **Production Info:** Batch/lot information available")
                
            if yescarta_insights:
                insights.append(f"💊 **Yescarta Product Information:**")
                insights.extend(yescarta_insights)
                insights.append("")  # Add spacing
        
        # NEW: Analyze for inventory/item number information
        if any(term in query_lower for term in ["item number", "on-hand", "inventory", "stock"]):
            inventory_insights = []
            
            # Look for item numbers in the format KF001723-D2
            item_pattern = r'[A-Z]{2}\d{6}-[A-Z]\d+'
            found_items = re.findall(item_pattern, combined_text, re.IGNORECASE)
            
            # Look for specific item mentioned in query first
            query_items = re.findall(r'[A-Z]{2}\d{6}-[A-Z]\d+', query)
            specific_item_found = False
            
            if query_items:
                for item in query_items:
                    if item.lower() in combined_text.lower():
                        specific_item_found = True
                        inventory_insights.append(f"🔍 **Requested Item:** {item}")
                        
                        # Look for status specifically for this item
                        item_context = ""
                        for match in matches:
                            if item.lower() in match["context"].lower():
                                item_context += match["context"] + " "
                        
                        # Enhanced status detection for the specific item
                        if "release" in item_context.lower():
                            inventory_insights.append(f"📋 **Status:** Release")
                        elif "on-hand" in item_context.lower():
                            inventory_insights.append(f"📋 **Status:** On-Hand")
                        elif any(status in item_context.lower() for status in ["approved", "available", "ready"]):
                            inventory_insights.append(f"📋 **Status:** Available")
                        else:
                            inventory_insights.append(f"📋 **Status:** Found in documentation")
                        
                        inventory_insights.append("")  # Add spacing
            
            # Add general inventory information if relevant
            if found_items and not specific_item_found:
                inventory_insights.append(f"📦 **Related Item Numbers Found:** {', '.join(set(found_items[:4]))}")
            
            # Look for general status information
            if not specific_item_found:
                status_patterns = [
                    (r'on[\s-]?hand[:\s]*([a-zA-Z]+)', 'On-Hand Status'),
                    (r'status[:\s]*([a-zA-Z]+)', 'General Status'),
                    (r'disposition[:\s]*([a-zA-Z]+)', 'Disposition')
                ]
                
                for pattern, label in status_patterns:
                    matches_found = re.findall(pattern, combined_text, re.IGNORECASE)
                    if matches_found:
                        unique_statuses = list(set([m for m in matches_found if m.strip() and len(m) > 2]))
                        if unique_statuses:
                            inventory_insights.append(f"ℹ️ **{label}:** {', '.join(unique_statuses[:3])}")
                        
            if inventory_insights:
                insights.append(f"📊 **Inventory Information:**")
                insights.extend(inventory_insights)
        
        # Analyze for regulatory/approval status
        if any(term in query_lower for term in ["status", "approval", "regulatory"]):
            regulatory_insights = []
            
            approval_terms = ["approved", "approval", "acceptable", "conformance", "reviewed"]
            found_approvals = [term for term in approval_terms if term in combined_text]
            
            if found_approvals:
                regulatory_insights.append(f"Approval status indicators: {', '.join(set(found_approvals))}")
            
            if "qa operations" in combined_text:
                regulatory_insights.append("QA Operations oversight documented")
                
            if regulatory_insights:
                insights.append(f"✅ **Regulatory Status:**")
                insights.extend(regulatory_insights)
        
        return insights
    
    def generate_intelligent_insights(self, documents, intent, query, extracted_content=None):
        """Generate intelligent insights based on documents, intent, and extracted content"""
        if not documents:
            return "I couldn't find specific documents matching your query, but I can help you with business analysis."
        
        insights = []
        
        # First, add content-based insights if we have extracted content
        if extracted_content:
            content_insights = self.analyze_extracted_content(extracted_content, query, intent)
            if content_insights:
                insights.extend(content_insights)
                insights.append("")  # Add spacing
        
        # Then add document-level insights (only if no specific content insights were generated)
        if not extracted_content or not any(content_insights):
            if intent == "dag_upgrade":
                # Analyze DAG-related documents
                dag_docs = [doc for doc in documents if "dag" in doc.get("title", "").lower()]
                if dag_docs:
                    # Handle both old and new document formats for file_size
                    total_size = 0
                    for doc in dag_docs:
                        size = doc.get("file_size") or doc.get("metadata", {}).get("file_size", 0)
                        total_size += size
                    estimated_dags = max(1, int(total_size / (50 * 1024)))  # Estimate based on file size
                    
                    insights.append(f"🔄 **DAG Upgrade Analysis:**")
                    insights.append(f"Based on the file analysis, I estimate approximately **{estimated_dags} DAGs** may need upgrading.")
                    insights.append(f"The total data volume suggests a **medium-complexity** migration project.")
            
            elif intent == "cost_analysis":
                # Analyze cost-related documents
                cost_docs = [doc for doc in documents if any(term in doc.get("title", "").lower() 
                            for term in ["cost", "savings", "budget"])]
                if cost_docs:
                    # Handle both old and new document formats for file_size
                    total_size = 0
                    for doc in cost_docs:
                        size = doc.get("file_size") or doc.get("metadata", {}).get("file_size", 0)
                        total_size += size
                    if total_size > 500 * 1024:  # 500KB+
                        insights.append(f"💰 **Cost Analysis Insights:**")
                        insights.append(f"The comprehensive cost documentation indicates **significant financial impact**.")
                        insights.append(f"Recommended focus: Review detailed projections in the larger documents first.")
            
            elif intent == "infrastructure":
                infra_docs = [doc for doc in documents if "infrastructure" in doc.get("title", "").lower()]
                if infra_docs:
                    insights.append(f"🏗️ **Infrastructure Assessment:**")
                    insights.append(f"Found **{len(infra_docs)} infrastructure-related document(s)**.")
                    insights.append(f"Recommendation: Review capacity planning and issue tracking details.")
            
            elif intent == "medical":
                medical_docs = [doc for doc in documents if any(term in doc.get("title", "").lower() or 
                              term in doc.get("content", "").lower() for term in ["physician", "medical", "therapy", "efrm"])]
                if medical_docs:
                    insights.append(f"🏥 **Medical Documentation Analysis:**")
                    insights.append(f"Found **{len(medical_docs)} medical-related document(s)**.")
                    insights.append(f"Contains physician protocols, therapy guidelines, and medical procedures.")
                    insights.append(f"Recommendation: Review for compliance and regulatory requirements.")
        
        return "\n".join(insights) if insights else ""
    
    def format_response(self, documents, insights, query):
        """Format the complete response with insights and document links"""
        
        # Use intelligent query analyzer for ALL queries with relevant documents
        if documents and len(documents) > 0:
            # Check if this is a medical/pharmaceutical query (use intelligent analyzer)
            query_lower = query.lower()
            is_medical_query = any(keyword in query_lower for keyword in 
                ['yescart', 'yescarta', 'physician', 'medical', 'therapy', 'efrm', 'qp', 
                 'batch', 'lot', 'item', 'on-hand', 'status', 'inventory', 'stock', 
                 'environmental', 'monitoring', 'report', 'release', 'quarantine'])
            
            # Use intelligent analyzer for medical queries or when specific entities are detected
            if is_medical_query:
                return self.format_inventory_response(documents, query)
        
        # Fallback to traditional response for non-medical queries
        response_parts = []
        
        # Add insights first
        if insights:
            response_parts.append(insights)
            response_parts.append("")  # Empty line
        
        # Check if we should extract content for specific queries
        content_keywords = self.extract_query_keywords(query)
        
        # Add document information
        if documents:
            response_parts.append(f"📋 **Source Documents ({len(documents)} found):**")
            response_parts.append("")
            
            for i, doc in enumerate(documents, 1):
                title = doc.get("title", "Unknown Document")
                file_path = doc.get("file_path") or doc.get("source", "")
                
                # Handle both old and new document formats for file_size
                file_size = doc.get("file_size") or doc.get("metadata", {}).get("file_size", 0)
                file_size_mb = round(file_size / (1024*1024), 2) if file_size else 0.0
                
                # Handle both old and new document formats for description
                description = doc.get("description")
                if not description:
                    # Try to extract from content field for old documents
                    content = doc.get("content", "")
                    if "This document contains" in content:
                        lines = content.split("\\n")
                        for line in lines:
                            if "This document contains" in line:
                                description = line.strip()
                                break
                    if not description:
                        description = "Business document available for analysis"
                
                # Create clickable hyperlink
                clean_path = file_path.replace("\\", "/")
                file_link = f'<a href="file:///{clean_path}" target="_blank">{title}</a>'
                
                response_parts.append(f"📄 **Document {i}:** {file_link}")
                response_parts.append(f"� **Size:** {file_size_mb} MB")
                if description and "pdf document data" not in description.lower():
                    response_parts.append(f"📝 **Description:** {description}")
                response_parts.append("")
                
                # Extract specific content for PDF files with relevant keywords
                if (content_keywords and 
                    file_path.lower().endswith('.pdf') and 
                    any(kw in query.lower() for kw in ['yescart', 'cqa', 'summarize', 'details', 'about'])):
                    
                    print(f"🔍 Extracting content from {title} for keywords: {content_keywords}")
                    content_result = self.extractor.extract_and_search(file_path, content_keywords)
                    
                    # Also extract images of relevant sections
                    print(f"🖼️ Extracting section images for keywords: {content_keywords[:3]}")
                    image_result = self.image_extractor.extract_pdf_section_images(file_path, content_keywords[:3], max_sections=2)
                    
                    if "error" not in content_result and content_result.get("matches"):
                        response_parts.append("")
                        response_parts.append(f"📖 **Content Extract from {title}:**")
                        
                        for match in content_result["matches"][:2]:  # Show top 2 matches
                            response_parts.append(f"   📄 Page {match['page']}: ...{match['context'][:200]}...")
                        response_parts.append(f"   _(Found {len(content_result['matches'])} relevant sections)_")
                    
                    # Display extracted images
                    if image_result.get("success") and image_result.get("sections"):
                        response_parts.append("")
                        response_parts.append(f"📷 **Document Section Images from {title}:**")
                        response_parts.append("")
                        
                        for section in image_result["sections"]:
                            response_parts.append(f"**📄 Page {section['page']} - Keywords: {', '.join(section['keywords_found'])}**")
                            # Embed image as base64 data URL
                            image_html = f'<img src="data:image/png;base64,{section["image_base64"]}" alt="Document Section Page {section["page"]}" style="max-width: 100%; height: auto; border: 2px solid #007acc; border-radius: 8px; margin: 10px 0;" />'
                            response_parts.append(image_html)
                            response_parts.append(f"_Preview: {section['text_preview']}_")
                            response_parts.append("")
                        
                        response_parts.append(f"✨ _Extracted {len(image_result['sections'])} relevant document sections with visual highlights_")
                
                response_parts.append("")
        else:
            response_parts.append("No specific documents found for your query, but I'm ready to help with business analysis.")
        
        # Add professional summary section
        summary_parts = []
        summary_parts.append("")
        summary_parts.append("---")
        summary_parts.append("## 📊 **Query Summary**")
        summary_parts.append("")
        
        # Check for item number in query
        import re
        item_number_match = re.search(r'[A-Z]{2}\d{6}-[A-Z]\d+', query)
        
        if item_number_match:
            item_num = item_number_match.group()
            summary_parts.append(f"🔍 **Search Target:** Item Number `{item_num}`")
            # Find specific status for this item
            for doc in documents:
                if doc.get("file_path", "").endswith('.pdf'):
                    try:
                        extracted_result = self.extractor.extract_and_search(doc.get("file_path", ""), [item_num])
                        if extracted_result.get("success") and extracted_result.get("matches"):
                            # Look for status information in matches
                            for match in extracted_result["matches"]:
                                context = match.get("context", "").lower()
                                if 'release' in context:
                                    summary_parts.append(f"✅ **Quick Status:** Item `{item_num}` - **Released**")
                                    break
                                elif 'hold' in context or 'quarantine' in context:
                                    summary_parts.append(f"⚠️ **Quick Status:** Item `{item_num}` - **On Hold**")
                                    break
                            break
                    except Exception as e:
                        print(f"⚠️ Error extracting content for {item_num}: {e}")
                        continue
        else:
            summary_parts.append(f"🔍 **Search Query:** {query}")
            
        summary_parts.append(f"📋 **Documents Analyzed:** {len(documents)} file(s)")
        
        # Add confidence indicator
        if documents and any(doc.get('similarity_score', 0) > 20 for doc in documents):
            summary_parts.append("🎯 **Match Confidence:** High")
        elif documents:
            summary_parts.append("🎯 **Match Confidence:** Moderate")
            
        summary_parts.append("")
        
        # Combine main response with summary
        final_response = "\n".join(response_parts + summary_parts)
        return final_response
    
    def format_inventory_response(self, documents, query):
        """Format response dynamically based on intelligent query analysis"""
        print(f"🧠 Using Intelligent Query Analyzer for: {query}")
        
        # Analyze the query
        query_analysis = self.query_analyzer.analyze_query(query)
        print(f"📊 Query Analysis: Intent={query_analysis['intent']}, Entities={list(query_analysis['entities'].keys())}")
        print(f"🔍 Search Keywords: {query_analysis['search_keywords']}")
        print(f"🖼️ Visual Keywords: {query_analysis['visual_keywords']}")
        
        if not documents:
            return "<p>No documents found matching your query.</p>"
        
        # Extract content from the first relevant document
        doc = documents[0]
        file_path = doc.get('file_path') or doc.get('source', '')
        
        insights = {
            'status_info': None,
            'key_values': {},
            'relevant_lines': [],
            'summary': 'Processing document...'
        }
        
        if file_path and file_path.lower().endswith('.pdf'):
            try:
                print(f"📄 Extracting content from: {file_path}")
                
                # For report/summary queries, extract FULL content for better analysis
                if query_analysis['intent'] in ['summary_query', 'detail_query']:
                    # Extract full PDF content
                    full_extraction = self.extractor.extract_pdf_content(file_path)
                    if full_extraction and full_extraction.get('success'):
                        combined_content = full_extraction['full_text']
                        print(f"✅ Extracted full document content ({len(combined_content)} chars)")
                else:
                    # For other queries, use keyword-based extraction
                    all_keywords = query_analysis['search_keywords'] + query_analysis['context_keywords']
                    all_keywords = list(dict.fromkeys(all_keywords))  # Remove duplicates
                    
                    extracted_result = self.extractor.extract_and_search(file_path, all_keywords[:10])
                    
                    if extracted_result and 'matches' in extracted_result and extracted_result['matches']:
                        print(f"✅ Found {len(extracted_result['matches'])} matches")
                        
                        # Combine content from matches
                        combined_content = '\n'.join([
                            match.get('content', match.get('context', '')) 
                            for match in extracted_result['matches'][:10]  # Increased from 5 to 10
                        ])
                    else:
                        combined_content = ""
                
                if combined_content:
                    # Extract insights using the analyzer
                    insights = self.query_analyzer.extract_insights_from_content(
                        combined_content, 
                        query_analysis
                    )
                    print(f"💡 Insights: {insights['summary']}")
                    
            except Exception as e:
                print(f"⚠️ Error extracting content: {e}")
                insights['summary'] = f"Document located, extraction in progress"
        
        # Extract images using visual keywords
        images = []
        try:
            if query_analysis['visual_keywords']:
                print(f"🖼️ Extracting images for keywords: {query_analysis['visual_keywords']}")
                images = self._extract_relevant_images(
                    documents[:2], 
                    keywords=query_analysis['visual_keywords']
                )
                print(f"📸 Extracted {len(images)} image(s)")
        except Exception as e:
            print(f"⚠️ Image extraction error: {e}")
        
        # Add source information to response
        source = documents[0].get('source', 'Document')
        page = documents[0].get('page', 'N/A')
        
        # Format the response using the analyzer
        html_response = self.query_analyzer.format_html_response(
            insights, 
            query_analysis, 
            images
        )
        
        # Add source reference
        html_response += f'''
<div style="margin-top: 20px; padding: 15px; background-color: #e7f3ff; border-left: 4px solid #007acc; border-radius: 5px;">
    <p style="margin: 0; color: #004085;"><strong>� Source:</strong> {source} <span style="color: #6c757d;">(Page {page})</span></p>
</div>
</div>
'''
        
        return html_response

    def _extract_relevant_images(self, documents, keywords=None):
        """Extract images from relevant documents based on keywords
        
        Args:
            documents: List of document objects to extract images from
            keywords: List of keywords to search for in pages (can be item numbers, product names, etc.)
        """
        images = []
        if not hasattr(self, 'image_extractor') or not self.image_extractor:
            print(f"🔍 DEBUG: No image extractor available")
            return images
            
        # Ensure keywords is a list
        if keywords is None:
            keywords = ['status', 'inventory', 'on-hand']
        elif isinstance(keywords, str):
            keywords = [keywords]
        
        print(f"🔍 DEBUG: Image extraction with keywords: {keywords}")
        
        for doc in documents:
            try:
                # Get the full file path from the document
                doc_path = doc.get('file_path') or doc.get('source', '')
                print(f"🔍 DEBUG: Attempting image extraction from: {doc_path}")
                
                if doc_path and doc_path.lower().endswith('.pdf'):
                    if os.path.exists(doc_path):
                        # Extract images using provided keywords
                        image_result = self.image_extractor.extract_pdf_section_images(
                            doc_path, 
                            keywords, 
                            max_sections=3
                        )
                        print(f"🔍 DEBUG: Image extraction result type: {type(image_result)}")
                        
                        if image_result:
                            print(f"🔍 DEBUG: Image result keys: {list(image_result.keys()) if isinstance(image_result, dict) else 'Not a dict'}")
                            if isinstance(image_result, dict) and 'sections' in image_result:
                                for i, section in enumerate(image_result['sections'][:3]):
                                    print(f"🔍 DEBUG: Section {i} keys: {list(section.keys()) if isinstance(section, dict) else 'Not a dict'}")
                                    if isinstance(section, dict):
                                        # Check for both 'image' and 'image_base64' keys
                                        image_data = section.get('image') or section.get('image_base64')
                                        if image_data:
                                            print(f"🔍 DEBUG: Found image data in section {i}, length: {len(image_data)}")
                                            images.append(image_data)
                                        else:
                                            print(f"🔍 DEBUG: No 'image' or 'image_base64' key in section {i}")
                            else:
                                print(f"🔍 DEBUG: No 'sections' key in image result")
                        else:
                            print(f"🔍 DEBUG: Image extraction returned None/empty")
                    else:
                        print(f"🚨 DEBUG: PDF file not found at: {doc_path}")
                else:
                    print(f"🔍 DEBUG: Not a PDF file: {doc_path}")
            except Exception as e:
                print(f"🚨 DEBUG: Error extracting images: {e}")
        
        print(f"🔍 DEBUG: Total images extracted: {len(images)}")
        return images

    def extract_query_keywords(self, query):
        """Extract relevant keywords from user query for content search"""
        import re  # Import at function level
        
        query_lower = query.lower()
        
        # Medical/pharmaceutical keywords
        medical_keywords = ["yescart", "cqa", "physician", "therapy", "quality", "assessment", "approval"]
        
        # Business keywords  
        business_keywords = ["dag", "upgrade", "cost", "savings", "infrastructure", "optimization"]
        
        # Inventory/Item keywords
        inventory_keywords = ["on-hand", "status", "release", "item number", "batch", "lot", "inventory", "stock"]
        
        relevant_keywords = []
        
        # Extract specific item numbers (like KF001723-D2)
        item_numbers = re.findall(r'[A-Z]{2}\d{6}-[A-Z]\d+', query)
        if item_numbers:
            relevant_keywords.extend(item_numbers)
            relevant_keywords.extend(inventory_keywords)
            print(f"🔍 Detected item numbers: {item_numbers}")
        
        # Add medical keywords if relevant
        if any(kw in query_lower for kw in ["yescart", "physician", "medical", "therapy"]):
            relevant_keywords.extend(medical_keywords)
        
        # Add business keywords if relevant
        if any(kw in query_lower for kw in ["dag", "cost", "infrastructure"]):
            relevant_keywords.extend(business_keywords)
            
        # Add inventory keywords if relevant
        if any(kw in query_lower for kw in ["on-hand", "status", "item", "inventory", "stock", "release"]):
            relevant_keywords.extend(inventory_keywords)
        
        # Add specific query terms
        for word in query.split():
            if len(word) > 3 and word.lower() not in ['about', 'tell', 'show', 'what', 'how']:
                relevant_keywords.append(word)
        
        return list(set(relevant_keywords))  # Remove duplicates
    
    def get_intelligent_response(self, session_id, message):
        """Generate intelligent response based on query analysis"""
        if not message.strip():
            return "Please enter a business query to get intelligent insights!"
        
        # Analyze query intent
        intent = self.analyze_query_intent(message)
        
        # Find relevant documents
        documents = self.knowledge_base.get("documents", [])
        relevant_docs = []
        
        message_lower = message.lower()
        
        # Smart document matching based on intent and keywords
        for doc in documents:
            title = doc.get("title", "").lower()
            description = doc.get("description", "").lower()
            content = doc.get("content", "").lower()
            
            # If no description, try to get it from content
            if not description and content:
                description = content
            
            score = 0
            
            # Intent-based scoring
            intent_score = 0
            if intent == "dag_upgrade" and "dag" in title:
                intent_score = 10
            elif intent == "cost_analysis" and any(term in title for term in ["cost", "commercial"]):
                intent_score = 10
            elif intent == "infrastructure" and "infrastructure" in title:
                intent_score = 10
            elif intent == "medical" and any(term in (title + " " + content) for term in ["physician", "medical", "efrm", "therapy"]):
                intent_score = 15  # Higher score for medical matches
            
            score += intent_score
            
            # Keyword matching in title, description, and content
            keyword_score = 0
            query_words = message_lower.split()
            for word in query_words:
                if len(word) > 2:  # Skip short words
                    if word in title or word in description or word in content:
                        keyword_score += 2
                    # Special boost for medical/pharmaceutical terms
                    if word in ["yescart", "physician", "medical", "efrm", "qp", "therapy", "pharmaceutical"]:
                        keyword_score += 5
                    # Partial matching for compound terms
                    if "cart" in word and "yes" in message_lower:
                        keyword_score += 3
                    if "physician" in word or "doctor" in word:
                        keyword_score += 3
            
            score += keyword_score
            
            if score > 0:
                doc["relevance_score"] = score
                relevant_docs.append(doc)
                print(f"📊 Document '{doc.get('title', 'Unknown')}' scored {score} points (Intent: {intent_score}, Keywords: {keyword_score})")
        
        print(f"🔍 Found {len(relevant_docs)} documents with scores > 0")
        
        # Sort by relevance and filter by minimum score
        relevant_docs.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        
        # Only show documents with meaningful relevance scores
        min_score_threshold = 5  # Require at least 5 points to be considered relevant
        
        # For specific queries (medical, technical terms), use much higher threshold
        if any(term in message_lower for term in ["yescart", "efrm", "physician", "dag", "infrastructure"]):
            min_score_threshold = 15  # Much higher threshold for specific queries
        
        # Filter by minimum score
        high_relevance_docs = [doc for doc in relevant_docs if doc.get("relevance_score", 0) >= min_score_threshold]
        
        print(f"🎯 Using threshold: {min_score_threshold}, High relevance docs: {len(high_relevance_docs)}")
        
        # Take top 3 from highly relevant docs, or fallback to top scored docs if none meet threshold
        if high_relevance_docs:
            top_docs = high_relevance_docs[:3]
        elif relevant_docs:
            # If we have some scored docs but none meet threshold, take the highest scored one
            top_docs = relevant_docs[:1]
        else:
            # Only if no relevant docs at all, show general docs
            top_docs = documents[:3]
        
        # Generate intelligent insights and extract content for analysis
        extracted_content_for_insights = None
        
        # Pre-extract content for insight generation if we have PDF documents
        if (top_docs and any(doc.get("file_path", "").lower().endswith('.pdf') for doc in top_docs)):
            content_keywords = self.extract_query_keywords(message)
            if content_keywords:
                for doc in top_docs:
                    if doc.get("file_path", "").lower().endswith('.pdf'):
                        print(f"🧠 Pre-extracting content for insight generation from {doc.get('title', 'Unknown')}")
                        extracted_content_for_insights = self.extractor.extract_and_search(
                            doc.get("file_path") or doc.get("source", ""), 
                            content_keywords
                        )
                        break  # Use first PDF for insights
        
        insights = self.generate_intelligent_insights(top_docs, intent, message, extracted_content_for_insights)
        
        # Format complete response
        response = self.format_response(top_docs, insights, message)
        
        # Store in session history
        if session_id not in self.sessions:
            self.sessions[session_id] = {"history": []}
        
        self.sessions[session_id]["history"].append({
            "query": message,
            "intent": intent,
            "response": response
        })
        
        return response

class IntelligentHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.chatbot = IntelligentChatbot()
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """<!DOCTYPE html>
<html>
<head>
    <title>Intelligent Document Chat</title>
    <meta charset="UTF-8">
    <style>
        * { box-sizing: border-box; }
        
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
        }
        
        .chat-container { 
            max-width: 800px; 
            margin: 20px auto; 
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
            height: calc(100vh - 40px);
            display: flex;
            flex-direction: column;
        }
        
        .chat-header {
            background: linear-gradient(135deg, #4a90e2, #357abd);
            color: white;
            padding: 20px;
            border-radius: 15px 15px 0 0;
            text-align: center;
        }
        
        .chat-header h1 {
            margin: 0;
            font-size: 24px;
            font-weight: 600;
        }
        
        .chat-header p {
            margin: 5px 0 0 0;
            opacity: 0.9;
            font-size: 14px;
        }
        
        .messages { 
            flex: 1;
            overflow-y: auto; 
            padding: 20px; 
            background: #f8f9fa;
        }
        
        .message { 
            margin: 15px 0; 
            padding: 15px; 
            border-radius: 18px;
            max-width: 85%;
            line-height: 1.5;
        }
        
        .user { 
            background: linear-gradient(135deg, #4a90e2, #357abd);
            color: white;
            margin-left: auto;
            text-align: right;
            border-bottom-right-radius: 5px;
        }
        
        .bot { 
            background: white;
            border: 1px solid #e1e5e9;
            margin-right: auto;
            border-bottom-left-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }
        
        .bot a {
            color: #4a90e2;
            text-decoration: none;
            font-weight: 600;
        }
        
        .bot a:hover {
            text-decoration: underline;
        }
        
        .input-container {
            padding: 20px;
            border-top: 1px solid #e1e5e9;
            background: white;
            border-radius: 0 0 15px 15px;
        }
        
        .input-form {
            display: flex;
            gap: 10px;
        }
        
        input[type="text"] { 
            flex: 1;
            padding: 15px;
            border: 2px solid #e1e5e9;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
            transition: border-color 0.3s;
        }
        
        input[type="text"]:focus {
            border-color: #4a90e2;
        }
        
        button { 
            padding: 15px 25px;
            background: linear-gradient(135deg, #4a90e2, #357abd);
            color: white;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        button:hover {
            transform: translateY(-1px);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .welcome-message {
            background: linear-gradient(135deg, #28a745, #20c997);
            color: white;
            text-align: center;
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
        }
        
        .typing {
            display: inline-block;
            font-weight: bold;
            color: #4a90e2;
        }
        
        @media (max-width: 600px) {
            .chat-container {
                margin: 10px;
                height: calc(100vh - 20px);
            }
            
            .message {
                max-width: 95%;
            }
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 Intelligent Document Assistant</h1>
            <p>Get smart insights from your business documents with AI-powered analysis</p>
        </div>
        
        <div class="messages" id="messages">
        </div>
        
        <div class="input-container">
            <form class="input-form" onsubmit="return sendMessage(event)">
                <input type="text" id="messageInput" placeholder="Enter your Business Query" required>
                <button type="submit" id="sendButton">Send</button>
            </form>
        </div>
    </div>

    <script>
        let sessionId = 'default-session';
        
        function addMessage(message, isUser) {
            const messages = document.getElementById('messages');
            const div = document.createElement('div');
            div.className = 'message ' + (isUser ? 'user' : 'bot');
            
            // Handle HTML content for bot messages (for hyperlinks)
            if (!isUser && message.includes('<a href=')) {
                div.innerHTML = message.replace(/\\n/g, '<br>');
            } else {
                div.innerHTML = message.replace(/\\n/g, '<br>');
            }
            
            messages.appendChild(div);
            messages.scrollTop = messages.scrollHeight;
        }
        
        function showTyping() {
            const messages = document.getElementById('messages');
            const div = document.createElement('div');
            div.className = 'message bot typing';
            div.innerHTML = '🤖 Analyzing your query and generating insights...';
            messages.appendChild(div);
            messages.scrollTop = messages.scrollHeight;
            return div;
        }
        
        function sendMessage(event) {
            event.preventDefault();
            const input = document.getElementById('messageInput');
            const sendButton = document.getElementById('sendButton');
            const message = input.value.trim();
            
            if (!message) return false;
            
            // Add user message
            addMessage(message, true);
            input.value = '';
            sendButton.disabled = true;
            
            // Show typing indicator
            const typingDiv = showTyping();
            
            // Send to server using XMLHttpRequest
            const xhr = new XMLHttpRequest();
            xhr.open('POST', '/chat', true);
            xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
            
            xhr.onreadystatechange = function() {
                if (xhr.readyState === 4) {
                    // Remove typing indicator
                    typingDiv.remove();
                    sendButton.disabled = false;
                    
                    if (xhr.status === 200) {
                        addMessage(xhr.responseText, false);
                    } else {
                        addMessage('Sorry, I encountered an error. Please try again.', false);
                    }
                }
            };
            
            xhr.send('session_id=' + encodeURIComponent(sessionId) + '&message=' + encodeURIComponent(message));
            return false;
        }
        
        // Focus input on load
        window.onload = function() {
            document.getElementById('messageInput').focus();
        };
        
        // Enter key support
        document.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && document.activeElement.tagName !== 'BUTTON') {
                sendMessage(e);
            }
        });
    </script>
</body>
</html>"""
            
            self.wfile.write(html.encode('utf-8'))
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = parse_qs(post_data)
            
            session_id = params.get('session_id', ['default'])[0]
            message = params.get('message', [''])[0]
            
            print(f"💬 Query: {message}")
            
            response = self.chatbot.get_intelligent_response(session_id, message)
            
            self.send_response(200)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(response.encode('utf-8'))
        else:
            self.send_error(404)

def main():
    PORT = 8091
    print("🤖 Starting Intelligent Document Chatbot...")
    
    with socketserver.TCPServer(("127.0.0.1", PORT), IntelligentHandler) as httpd:
        print(f"💬 Intelligent chatbot running at http://127.0.0.1:{PORT}")
        print("🚀 Open the URL above for smart business insights!")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Chatbot stopped")

if __name__ == "__main__":
    main()


