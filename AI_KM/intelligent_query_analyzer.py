"""
Intelligent Query Analyzer - Dynamically analyzes queries and extracts relevant information
"""
import re
from typing import Dict, List, Tuple, Any, Optional

class IntelligentQueryAnalyzer:
    """
    Analyzes user queries to extract key entities, intent, and generate dynamic responses
    """
    
    def __init__(self):
        # Define entity patterns
        self.entity_patterns = {
            'item_number': r'\b[A-Z]{2,3}\d{6}[-‑][A-Z0-9]{2,3}\b',  # Accepts both - (hyphen) and ‑ (non-breaking hyphen)
            'batch_number': r'\b[0-9]{9}[-‑][0-9]{2}\b|\b(?:batch|lot)\s*[#:]?\s*[A-Z0-9-‑]{5,}\b',  # Accepts both hyphen types
            'date': r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b',
            'product_name': r'\b(?:yescart|yescarta|kymriah|breyanzi|abecma|tecartus)\b',
            'status_keywords': r'\b(?:on-hand|status|release|quarantine|hold|available|inventory|stock)\b',
            'quantity': r'\b\d+\s*(?:units?|ea|pieces?|qty)\b',
            'percentage': r'\b\d+\.?\d*\s*%\b',
            'report_type': r'\b(?:environmental\s+monitoring|em\s+report|lot\s+related\s+report|physician\s+release|batch\s+report|certificate\s+of\s+conformance)\b'
        }
        
        # Define query intent patterns
        self.intent_patterns = {
            'status_query': ['status', 'on-hand', 'available', 'inventory', 'stock'],
            'quantity_query': ['how many', 'quantity', 'count', 'number of'],
            'location_query': ['where', 'location', 'located', 'find'],
            'comparison_query': ['compare', 'versus', 'vs', 'difference'],
            'summary_query': ['summarize', 'summary', 'overview', 'total', 'results', 'report'],
            'detail_query': ['details', 'information', 'about', 'what is']
        }
        
        # Define status indicators and their visual representations
        self.status_config = {
            'release': {
                'color': '#28a745',
                'bg_color': '#d4edda',
                'icon': '✅',
                'label': 'RELEASE',
                'priority': 1
            },
            'quarantine': {
                'color': '#dc3545',
                'bg_color': '#f8d7da',
                'icon': '⚠️',
                'label': 'QUARANTINE',
                'priority': 3
            },
            'hold': {
                'color': '#ffc107',
                'bg_color': '#fff3cd',
                'icon': '⏸️',
                'label': 'HOLD',
                'priority': 2
            },
            'available': {
                'color': '#28a745',
                'bg_color': '#d4edda',
                'icon': '✅',
                'label': 'AVAILABLE',
                'priority': 1
            },
            'pending': {
                'color': '#6c757d',
                'bg_color': '#e2e3e5',
                'icon': '⏳',
                'label': 'PENDING',
                'priority': 2
            }
        }
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze query to extract entities, intent, and search keywords
        
        Args:
            query: User query string
            
        Returns:
            Dictionary with analysis results
        """
        query_lower = query.lower()
        
        analysis = {
            'entities': {},
            'intent': None,
            'search_keywords': [],
            'context_keywords': [],
            'visual_keywords': [],
            'query_lower': query_lower  # Add for status checking
        }
        
        # Extract entities
        for entity_type, pattern in self.entity_patterns.items():
            matches = re.findall(pattern, query, re.IGNORECASE)
            if matches:
                analysis['entities'][entity_type] = matches
        
        # Determine intent
        for intent, keywords in self.intent_patterns.items():
            if any(kw in query_lower for kw in keywords):
                analysis['intent'] = intent
                break
        
        # Extract search keywords (entities + important nouns)
        analysis['search_keywords'] = self._extract_search_keywords(query, analysis['entities'])
        
        # Extract context keywords for better matching
        analysis['context_keywords'] = self._extract_context_keywords(query_lower)
        
        # Extract visual keywords for image extraction
        analysis['visual_keywords'] = self._extract_visual_keywords(analysis)
        
        return analysis
    
    def _extract_search_keywords(self, query: str, entities: Dict) -> List[str]:
        """Extract primary keywords for document search"""
        keywords = []
        
        # Add all entity values
        for entity_type, values in entities.items():
            keywords.extend(values)
        
        # Extract capitalized words (likely important terms)
        capitalized = re.findall(r'\b[A-Z][a-z]+\b', query)
        keywords.extend(capitalized)
        
        # Remove duplicates while preserving order
        return list(dict.fromkeys(keywords))
    
    def _extract_context_keywords(self, query_lower: str) -> List[str]:
        """Extract contextual keywords for better content matching"""
        context_words = []
        
        # Common context indicators
        context_indicators = {
            'status': ['status', 'on-hand', 'available', 'release', 'quarantine', 'hold'],
            'quantity': ['quantity', 'count', 'number', 'amount', 'total'],
            'location': ['location', 'warehouse', 'site', 'facility'],
            'date': ['date', 'when', 'expiration', 'expiry'],
            'batch': ['batch', 'lot', 'production'],
            'report': ['report', 'summary', 'results', 'monitoring', 'environmental']
        }
        
        for category, keywords in context_indicators.items():
            if any(kw in query_lower for kw in keywords):
                context_words.extend(keywords)
        
        return list(set(context_words))
    
    def _extract_visual_keywords(self, analysis: Dict) -> List[str]:
        """Extract keywords specifically for image/visual content extraction"""
        visual_keywords = []
        
        # Primary entities for visual search
        if 'item_number' in analysis['entities']:
            visual_keywords.extend(analysis['entities']['item_number'])
        
        if 'product_name' in analysis['entities']:
            visual_keywords.extend(analysis['entities']['product_name'])
        
        if 'batch_number' in analysis['entities']:
            visual_keywords.extend(analysis['entities']['batch_number'])
        
        if 'report_type' in analysis['entities']:
            # For report queries, use the FULL report name for more specific matching
            report_name = ' '.join(analysis['entities']['report_type'])
            # Add the full report name and also key specific terms
            visual_keywords.append(report_name)
            # Add more specific multi-word phrases for better page matching
            if 'environmental monitoring' in report_name.lower():
                visual_keywords.extend(['Environmental Monitoring Lot', 'Lot Related Report', 'Final Environmental'])
            if 'physician release' in report_name.lower():
                visual_keywords.extend(['Physician Release', 'QP Release'])
            if 'certificate of conformance' in report_name.lower():
                visual_keywords.extend(['Certificate of Conformance', 'Conformance Certificate', 'COC'])
        
        # If no specific entities, use broader keywords
        if not visual_keywords and analysis['search_keywords']:
            # For summary/report queries, use relevant terms
            if analysis['intent'] == 'summary_query':
                visual_keywords = ['summary', 'results', 'conclusion', 'findings']
            else:
                visual_keywords = analysis['search_keywords'][:3]
        
        return visual_keywords
    
    def extract_insights_from_content(self, content: str, query_analysis: Dict) -> Dict[str, Any]:
        """
        Extract insights from document content based on query analysis
        
        Args:
            content: Extracted document content
            query_analysis: Results from analyze_query()
            
        Returns:
            Dictionary with extracted insights
        """
        insights = {
            'status_info': None,
            'key_values': {},
            'relevant_lines': [],
            'summary': None,
            'report_summary': None  # For report-type queries
        }
        
        # Clean the content first
        cleaned_content = self._clean_text(content)
        print(f"🔍 DEBUG: Cleaned content length: {len(cleaned_content)} chars")
        print(f"🔍 DEBUG: Newlines in cleaned content: {cleaned_content.count(chr(10))}")
        lines = [line.strip() for line in cleaned_content.split('\n') if line.strip() and len(line.strip()) > 10]
        print(f"🔍 DEBUG: Split into {len(lines)} lines after filtering (>10 chars)")
        content_upper = cleaned_content.upper()
        
        # Check if this is a report/summary query
        is_report_query = query_analysis['intent'] in ['summary_query', 'detail_query']
        
        if is_report_query:
            # Generate intelligent summary for report queries
            insights['report_summary'] = self._generate_report_summary(lines, query_analysis)
        
        # Extract status information
        insights['status_info'] = self._extract_status(content_upper, lines, query_analysis)
        
        # Extract key-value pairs based on entities
        insights['key_values'] = self._extract_key_values(lines, query_analysis)
        
        # Extract relevant lines mentioning key entities (cleaned and filtered)
        insights['relevant_lines'] = self._extract_relevant_lines(lines, query_analysis)
        
        # Generate summary
        insights['summary'] = self._generate_summary(insights, query_analysis)
        
        return insights
    
    def _clean_text(self, text: str) -> str:
        """Clean text artifacts and formatting issues"""
        # Remove unicode artifacts
        text = text.replace('տ', '')
        text = text.replace('\uf0b7', '•')
        text = text.replace('\uf0a7', '→')
        
        # Remove checkbox symbols common in PDFs
        text = text.replace('□', '')
        text = text.replace('☐', '')
        text = text.replace('☑', '')
        text = text.replace('☒', '')
        text = re.sub(r'\[[ Xx]\]', '', text)  # Remove [x] or [ ] checkboxes
        
        # Fix spacing issues (e.g., "Lo t" -> "Lot", "an d" -> "and")
        text = re.sub(r'\b(\w)\s+([a-z]{1,2})\b', r'\1\2', text)
        
        # Remove excessive whitespace WITHIN lines (not newlines!)
        text = re.sub(r'[ \t]+', ' ', text)  # Only spaces and tabs, preserve \n
        
        # Remove page markers
        text = re.sub(r'\[Page \d+\]', '', text)
        
        return text.strip()
    
    def _generate_report_summary(self, lines: List[str], analysis: Dict) -> str:
        """Generate intelligent summary for report-type queries"""
        summary_parts = []
        
        # Look for key report information
        report_name = None
        key_findings = []
        dates = []
        lot_info = []
        test_results = []
        
        print(f"🔍 DEBUG: Generating report summary from {len(lines)} lines")
        
        # Extract report name from entities or lines
        if 'report_type' in analysis['entities']:
            report_name = ' '.join(analysis['entities']['report_type'])
            print(f"🔍 DEBUG: Report name from entities: {report_name}")
        else:
            # Try to find report name in document
            for line in lines[:15]:
                if 'report' in line.lower() and len(line) > 15 and len(line) < 150:
                    # Check if it looks like a title (has capitals, reasonable length)
                    if any(word[0].isupper() for word in line.split()):
                        report_name = line
                        print(f"🔍 DEBUG: Report name from lines: {report_name}")
                        break
        
        if report_name:
            summary_parts.append(f"**Report:** {report_name}")
        
        # Look for dates
        date_pattern = r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b'
        for line in lines[:30]:
            if re.search(date_pattern, line):
                # Avoid lines with too many dates (likely headers)
                if len(re.findall(date_pattern, line)) <= 2:
                    dates.append(line)
                    if len(dates) >= 3:
                        break
        
        # Look for lot/batch information
        lot_keywords = ['lot', 'batch', 'manufacturing', 'production']
        for line in lines[:50]:
            line_lower = line.lower()
            # Look for lines that mention lot numbers or batch info
            if any(kw in line_lower for kw in lot_keywords):
                # Filter for meaningful content - must have actual value after colon
                if len(line) > 25 and len(line) < 200 and ':' in line:
                    # Check if there's actual content after the colon (not just empty)
                    parts = line.split(':', 1)
                    if len(parts) == 2 and len(parts[1].strip()) > 3:
                        # Avoid lines that end with just colons or empty values
                        if not parts[1].strip().endswith(':'):
                            lot_info.append(line)
                            if len(lot_info) >= 3:
                                break
        
        # Look for test results/specifications
        test_keywords = ['test', 'result', 'specification', 'criteria', 'acceptance', 'limit']
        for line in lines:
            line_lower = line.lower()
            if any(kw in line_lower for kw in test_keywords):
                # Ensure line is complete (ends with proper punctuation or is a complete statement)
                if len(line) > 30 and len(line) < 250:
                    # Prefer lines that look complete (end with period, comma, or have balanced structure)
                    looks_complete = (
                        line.rstrip().endswith(('.', ')', 'acceptable', 'approved', 'compliant', 'confirmed')) or
                        line.count('(') == line.count(')') or
                        ':' in line
                    )
                    if looks_complete:
                        # Avoid duplicates
                        if not any(similar in line or line in similar for similar in test_results):
                            test_results.append(line)
                            if len(test_results) >= 3:
                                break
        
        # Look for key findings/conclusions (expanded search)
        conclusion_keywords = ['approved', 'acceptable', 'accept', 'conclusion', 'result', 'finding', 
                              'summary', 'certify', 'confirm', 'reviewed', 'verified', 'released',
                              'compliant', 'meets', 'passed', 'successful', 'satisfactory']
        
        # Search through entire document for conclusions
        for line in lines:
            line_lower = line.lower()
            if any(kw in line_lower for kw in conclusion_keywords):
                # Filter for meaningful content and completeness
                if len(line) > 30 and len(line) < 250:
                    # Ensure line looks complete
                    looks_complete = (
                        line.rstrip().endswith(('.', ')', 'acceptable', 'approved', 'compliant', 'confirmed', 'verified')) or
                        ('reviewed' in line_lower and 'acceptable' in line_lower) or
                        line.count('(') == line.count(')')
                    )
                    
                    if looks_complete:
                        # Prioritize lines with multiple conclusion keywords or "all"
                        keyword_count = sum(1 for kw in conclusion_keywords if kw in line_lower)
                        has_all = 'all' in line_lower
                        
                        if keyword_count >= 2 or has_all:
                            # Avoid duplicates
                            if not any(similar in line or line in similar for similar in key_findings):
                                key_findings.append(line)
                                if len(key_findings) >= 5:
                                    break
        
        print(f"🔍 DEBUG: Found {len(lot_info)} lot info, {len(test_results)} test results, {len(key_findings)} findings, {len(dates)} dates")
        
        # Add lot information if found
        if lot_info:
            summary_parts.append(f"\n**Lot Information:**")
            for info in lot_info[:2]:
                summary_parts.append(f"• {info}")
        
        # Add test results if found
        if test_results:
            summary_parts.append(f"\n**Test Results:**")
            for result in test_results[:3]:
                summary_parts.append(f"• {result}")
        
        # Add key findings
        if key_findings:
            summary_parts.append(f"\n**Key Findings:**")
            for finding in key_findings[:4]:
                summary_parts.append(f"• {finding}")
        else:
            print(f"🔍 DEBUG: No key findings found! Checked {len(lines)} lines")
        
        # Add dates if found
        if dates:
            summary_parts.append(f"\n**Date Information:**")
            for date_line in dates[:2]:
                summary_parts.append(f"• {date_line}")
        
        # Look for product/entity mentions
        if 'product_name' in analysis['entities']:
            product = analysis['entities']['product_name'][0].title()
            summary_parts.append(f"\n**Product:** {product}")
        
        return '\n'.join(summary_parts) if summary_parts else None
    
    def _extract_status(self, content_upper: str, lines: List[str], analysis: Dict) -> Optional[Dict]:
        """Extract status information from content"""
        # For report/summary queries, don't extract status unless explicitly asked
        if analysis['intent'] in ['summary_query', 'detail_query']:
            # Only extract status if "status" is explicitly in the query
            if 'status' not in analysis.get('query_lower', ''):
                return None
        
        # Look for status keywords in content
        for status_key, config in self.status_config.items():
            if status_key.upper() in content_upper:
                # Find the line with status info
                for line in lines:
                    if status_key.upper() in line.upper():
                        # Check if it's related to our entities
                        entities_in_line = False
                        for entity_type, values in analysis['entities'].items():
                            if any(val.upper() in line.upper() for val in values):
                                entities_in_line = True
                                break
                        
                        if entities_in_line or not analysis['entities']:
                            return {
                                'status': status_key,
                                'config': config,
                                'line': line
                            }
        
        return None
    
    def _extract_key_values(self, lines: List[str], analysis: Dict) -> Dict[str, str]:
        """Extract key-value pairs from content"""
        key_values = {}
        
        # Look for lines with our entities
        for line in lines:
            for entity_type, values in analysis['entities'].items():
                for value in values:
                    if value.upper() in line.upper():
                        # Extract structured data from this line
                        # Look for patterns like "Key: Value" or "Key = Value"
                        parts = re.split(r'[:\t\|]', line)
                        if len(parts) >= 2:
                            key = parts[0].strip()
                            val = parts[1].strip()
                            if key and val and len(key) < 50:
                                key_values[key] = val
        
        return key_values
    
    def _extract_relevant_lines(self, lines: List[str], analysis: Dict) -> List[str]:
        """Extract lines that are most relevant to the query"""
        relevant = []
        seen_lines = set()  # Track unique content
        
        # Get all entity values
        all_entity_values = []
        for entity_type, values in analysis['entities'].items():
            all_entity_values.extend(values)
        
        # Find lines containing entities
        for line in lines:
            # Filter criteria
            if len(line) < 20:  # Skip very short lines
                continue
            if len(line) > 300:  # Skip very long lines (likely noise)
                continue
            if line.startswith('[Page'):  # Skip page markers
                continue
            if re.match(r'^[\d\s\-_]+$', line):  # Skip lines with only numbers/special chars
                continue
            
            # Check for entity matches
            has_entity = False
            for entity_val in all_entity_values:
                if entity_val.upper() in line.upper():
                    has_entity = True
                    break
            
            if has_entity:
                # Create a normalized version to check for duplicates
                normalized = re.sub(r'\s+', ' ', line.lower().strip())
                if normalized not in seen_lines:
                    seen_lines.add(normalized)
                    relevant.append(line)
        
        # If we have context keywords and not many entity matches, add contextual lines
        if len(relevant) < 5:
            for line in lines:
                if len(line) < 20 or len(line) > 300:
                    continue
                if line in relevant:
                    continue
                if line.startswith('[Page'):
                    continue
                
                # Count context keyword matches
                context_matches = sum(1 for kw in analysis['context_keywords'] if kw in line.lower())
                if context_matches >= 2:  # Line has multiple context keywords
                    normalized = re.sub(r'\s+', ' ', line.lower().strip())
                    if normalized not in seen_lines:
                        seen_lines.add(normalized)
                        relevant.append(line)
        
        # Score and rank lines by relevance
        scored_lines = []
        for line in relevant:
            score = 0
            line_lower = line.lower()
            
            # Score based on entity presence
            for entity_val in all_entity_values:
                if entity_val.lower() in line_lower:
                    score += 10
            
            # Score based on context keywords
            for kw in analysis['context_keywords']:
                if kw in line_lower:
                    score += 2
            
            # Score based on important keywords
            important_keywords = ['approved', 'acceptable', 'certified', 'result', 'conclusion', 
                                'status', 'confirmed', 'completed', 'released', 'summary']
            for kw in important_keywords:
                if kw in line_lower:
                    score += 5
            
            # Penalize very technical/fragmented lines
            if re.search(r'[A-Z]{5,}', line):  # Lots of caps (likely table headers)
                score -= 3
            
            scored_lines.append((score, line))
        
        # Sort by score descending and return top lines
        scored_lines.sort(key=lambda x: x[0], reverse=True)
        return [line for score, line in scored_lines[:8]]  # Top 8 most relevant lines
    
    def _generate_summary(self, insights: Dict, analysis: Dict) -> str:
        """Generate a natural language summary of findings"""
        summary_parts = []
        
        if insights['status_info']:
            status = insights['status_info']['status'].upper()
            summary_parts.append(f"Status: {status}")
        
        if insights['key_values']:
            summary_parts.append(f"Found {len(insights['key_values'])} key data points")
        
        if insights['relevant_lines']:
            summary_parts.append(f"Extracted {len(insights['relevant_lines'])} relevant details")
        
        return " | ".join(summary_parts) if summary_parts else "Information extracted successfully"
    
    def format_html_response(self, insights: Dict, query_analysis: Dict, images: List[str] = None) -> str:
        """
        Format insights into professional HTML response
        
        Args:
            insights: Extracted insights dictionary
            query_analysis: Query analysis results
            images: List of base64-encoded images
            
        Returns:
            HTML formatted response string
        """
        html_parts = []
        
        # Main container
        html_parts.append('<div style="font-family: Arial, sans-serif; line-height: 1.6;">')
        
        # Header based on intent
        header_text = self._get_header_text(query_analysis['intent'])
        html_parts.append(f'<h2 style="color: #007acc; border-bottom: 3px solid #007acc; padding-bottom: 10px; margin-bottom: 20px;">{header_text}</h2>')
        
        # Report summary section (for report/summary queries)
        if insights.get('report_summary'):
            html_parts.append(self._format_report_summary_section(insights['report_summary']))
        
        # Status section if available
        if insights['status_info']:
            html_parts.append(self._format_status_section(insights['status_info'], query_analysis))
        
        # Key details section
        if insights['relevant_lines'] or insights['key_values']:
            html_parts.append(self._format_details_section(insights, query_analysis))
        
        # Images section
        if images:
            html_parts.append(self._format_images_section(images))
        
        # Summary footer
        if insights['summary']:
            html_parts.append(self._format_summary_section(insights['summary']))
        
        html_parts.append('</div>')
        
        return '\n'.join(html_parts)
    
    def _get_header_text(self, intent: Optional[str]) -> str:
        """Get appropriate header text based on intent"""
        headers = {
            'status_query': '📋 Status Report',
            'quantity_query': '📊 Quantity Analysis',
            'location_query': '📍 Location Information',
            'comparison_query': '⚖️ Comparison Report',
            'summary_query': '📑 Summary Report',
            'detail_query': '📄 Detailed Information'
        }
        return headers.get(intent, '📋 Query Results')
    
    def _format_status_section(self, status_info: Dict, query_analysis: Dict) -> str:
        """Format the status section with color coding"""
        config = status_info['config']
        status = status_info['status']
        
        html = f'''
<div style="background-color: {config['bg_color']}; border-left: 4px solid {config['color']}; padding: 15px; margin: 15px 0; border-radius: 5px;">
    <h3 style="color: {config['color']}; margin: 0; font-size: 18px;">
        {config['icon']} Status: <span style="font-weight: bold;">{config['label']}</span>
    </h3>
</div>
'''
        return html
    
    def _format_report_summary_section(self, report_summary: str) -> str:
        """Format the report summary section"""
        html = f'''
<div style="background-color: #e8f4f8; border-left: 4px solid #17a2b8; padding: 20px; margin: 15px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <h3 style="color: #0c5460; margin-top: 0; font-size: 18px;">📄 Report Summary</h3>
    <div style="color: #0c5460; line-height: 1.8; white-space: pre-line;">
{report_summary}
    </div>
</div>
'''
        return html
    
    def _format_details_section(self, insights: Dict, query_analysis: Dict) -> str:
        """Format the details section"""
        html_parts = []
        
        # Get entity label for header
        entity_label = self._get_entity_label(query_analysis['entities'])
        
        html_parts.append(f'<div style="background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 20px; margin: 15px 0; border-radius: 8px;">')
        html_parts.append(f'<h3 style="color: #495057; margin-top: 0;">{entity_label}</h3>')
        
        # Add relevant lines
        if insights['relevant_lines']:
            html_parts.append('<ul style="list-style-type: none; padding-left: 0;">')
            for line in insights['relevant_lines'][:8]:
                # Clean the line one more time before display
                clean_line = line.replace('[Page', '').replace(']', '').strip()
                html_parts.append(f'<li style="padding: 8px 0; border-bottom: 1px solid #e9ecef;">🔹 {clean_line}</li>')
            html_parts.append('</ul>')
        
        # Add key-value pairs
        if insights['key_values']:
            html_parts.append('<div style="margin-top: 15px;">')
            for key, value in list(insights['key_values'].items())[:5]:
                html_parts.append(f'<p style="margin: 5px 0;"><strong>{key}:</strong> {value}</p>')
            html_parts.append('</div>')
        
        html_parts.append('</div>')
        
        return '\n'.join(html_parts)
    
    def _get_entity_label(self, entities: Dict) -> str:
        """Get appropriate label based on entities"""
        if 'item_number' in entities:
            return f'📦 Item Details: <span style="color: #007acc; font-family: monospace;">{entities["item_number"][0]}</span>'
        elif 'product_name' in entities:
            product = entities["product_name"][0].title()
            return f'💊 Product: <span style="color: #007acc;">{product}</span>'
        elif 'batch_number' in entities:
            return f'🔖 Batch: <span style="color: #007acc; font-family: monospace;">{entities["batch_number"][0]}</span>'
        elif 'report_type' in entities:
            return f'📊 Report: <span style="color: #007acc;">{entities["report_type"][0].title()}</span>'
        else:
            return '📄 Details'
    
    def _format_images_section(self, images: List[str]) -> str:
        """Format the images section"""
        html_parts = []
        
        html_parts.append('<div style="margin: 20px 0;">')
        html_parts.append('<h3 style="color: #007acc; border-bottom: 2px solid #007acc; padding-bottom: 8px; margin-bottom: 15px;">📷 Document Visual Reference</h3>')
        
        for i, img_data in enumerate(images[:3]):
            html_parts.append('<div style="margin: 15px 0; padding: 10px; background-color: #f8f9fa; border-radius: 8px;">')
            html_parts.append(f'<p style="color: #6c757d; font-size: 14px; margin-bottom: 10px;">Page Extract {i+1}:</p>')
            html_parts.append(f'<img src="data:image/png;base64,{img_data}" alt="Document Page {i+1}" style="max-width: 100%; height: auto; border: 3px solid #007acc; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);" />')
            html_parts.append('</div>')
        
        html_parts.append('</div>')
        
        return '\n'.join(html_parts)
    
    def _format_summary_section(self, summary: str) -> str:
        """Format the summary footer"""
        return f'''
<div style="margin-top: 20px; padding: 15px; background-color: #e7f3ff; border-left: 4px solid #007acc; border-radius: 5px;">
    <p style="margin: 0; color: #004085;"><strong>📊 Summary:</strong> {summary}</p>
</div>
'''
