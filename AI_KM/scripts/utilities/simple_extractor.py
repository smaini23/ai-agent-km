import os
import json
from pathlib import Path
import PyPDF2
import re

class SimpleDocumentExtractor:
    """Simple document content extractor focused on PDF and text"""
    
    def extract_pdf_content(self, file_path):
        """Extract text content from PDF"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                all_text = []
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        text = page.extract_text()
                        if text.strip():
                            all_text.append(f"[Page {page_num}] {text.strip()}")
                    except Exception as e:
                        all_text.append(f"[Page {page_num}] Error: {str(e)}")
                
                return {
                    "success": True,
                    "pages": len(pdf_reader.pages),
                    "full_text": "\n\n".join(all_text)
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"PDF extraction failed: {str(e)}"
            }
    
    def search_for_keywords(self, text, keywords):
        """Search for keywords and extract relevant sections"""
        matches = []
        text_lower = text.lower()
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Find all occurrences
            start = 0
            while True:
                pos = text_lower.find(keyword_lower, start)
                if pos == -1:
                    break
                
                # Extract context (200 chars before and after)
                context_start = max(0, pos - 200)
                context_end = min(len(text), pos + len(keyword) + 200)
                context = text[context_start:context_end]
                
                # Find the page number if available
                page_match = re.search(r'\[Page (\d+)\]', text[:pos])
                page_num = page_match.group(1) if page_match else "Unknown"
                
                matches.append({
                    "keyword": keyword,
                    "page": page_num,
                    "context": context.strip(),
                    "position": pos
                })
                
                start = pos + len(keyword)
        
        return matches
    
    def extract_and_search(self, file_path, keywords):
        """Extract document content and search for keywords"""
        print(f"🔍 Extracting content from: {os.path.basename(file_path)}")
        
        # Extract content
        result = self.extract_pdf_content(file_path)
        
        if not result["success"]:
            return {"error": result["error"]}
        
        print(f"📄 Successfully extracted {result['pages']} pages")
        
        # Search for keywords
        matches = self.search_for_keywords(result["full_text"], keywords)
        
        print(f"🎯 Found {len(matches)} matches for keywords: {', '.join(keywords)}")
        
        return {
            "success": True,
            "pages": result["pages"],
            "matches": matches,
            "total_matches": len(matches)
        }

# Test the extractor
if __name__ == "__main__":
    extractor = SimpleDocumentExtractor()
    
    # Test with the YesCart PDF
    file_path = "Z:\\knowledgebase\\EFRM-427768 767577216-01 QP Physician Release.pdf"
    keywords = ["YesCart", "CQA", "yescarta", "physician", "therapy", "quality", "approval"]
    
    result = extractor.extract_and_search(file_path, keywords)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"\n📋 Search Results Summary:")
        print(f"Total pages: {result['pages']}")
        print(f"Total matches: {result['total_matches']}")
        
        # Show first few matches
        for i, match in enumerate(result['matches'][:5], 1):
            print(f"\n🔍 Match {i}:")
            print(f"   Keyword: {match['keyword']}")
            print(f"   Page: {match['page']}")
            print(f"   Context: {match['context'][:150]}...")
