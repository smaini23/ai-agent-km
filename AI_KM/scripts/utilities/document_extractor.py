import os
import json
from pathlib import Path
import PyPDF2
import pandas as pd
from pptx import Presentation
import docx
import re

class DocumentContentExtractor:
    """Extract and analyze content from various document types"""
    
    def __init__(self):
        self.supported_extractors = {
            '.pdf': self.extract_pdf_content,
            '.xlsx': self.extract_excel_content,
            '.xls': self.extract_excel_content,
            '.pptx': self.extract_pptx_content,
            '.ppt': self.extract_pptx_content,
            '.docx': self.extract_docx_content,
            '.doc': self.extract_docx_content,
            '.txt': self.extract_text_content,
            '.csv': self.extract_csv_content
        }
    
    def extract_document_content(self, file_path):
        """Extract content from document based on file type"""
        try:
            if not os.path.exists(file_path):
                return {"error": f"File not found: {file_path}"}
            
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext not in self.supported_extractors:
                return {"error": f"Unsupported file type: {file_ext}"}
            
            extractor = self.supported_extractors[file_ext]
            return extractor(file_path)
            
        except Exception as e:
            return {"error": f"Failed to extract content: {str(e)}"}
    
    def extract_pdf_content(self, file_path):
        """Extract text content from PDF"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                content = []
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        text = page.extract_text()
                        if text.strip():
                            content.append({
                                "page": page_num,
                                "content": text.strip()
                            })
                    except Exception as e:
                        content.append({
                            "page": page_num,
                            "content": f"Error extracting page {page_num}: {str(e)}"
                        })
                
                return {
                    "type": "pdf",
                    "pages": len(pdf_reader.pages),
                    "content": content
                }
                
        except Exception as e:
            return {"error": f"PDF extraction failed: {str(e)}"}
    
    def extract_excel_content(self, file_path):
        """Extract content from Excel files"""
        try:
            # Try reading all sheets
            excel_data = pd.read_excel(file_path, sheet_name=None)
            
            content = []
            for sheet_name, df in excel_data.items():
                # Convert dataframe to text summary
                sheet_summary = {
                    "sheet": sheet_name,
                    "rows": len(df),
                    "columns": len(df.columns),
                    "column_names": df.columns.tolist(),
                    "sample_data": df.head(3).to_dict('records') if not df.empty else []
                }
                
                # Extract text content from cells
                text_content = []
                for col in df.columns:
                    if df[col].dtype == 'object':  # Text columns
                        unique_values = df[col].dropna().unique()[:10]  # First 10 unique values
                        text_content.extend([str(val) for val in unique_values])
                
                sheet_summary["text_content"] = text_content
                content.append(sheet_summary)
            
            return {
                "type": "excel",
                "sheets": list(excel_data.keys()),
                "content": content
            }
            
        except Exception as e:
            return {"error": f"Excel extraction failed: {str(e)}"}
    
    def extract_pptx_content(self, file_path):
        """Extract content from PowerPoint files"""
        try:
            prs = Presentation(file_path)
            content = []
            
            for slide_num, slide in enumerate(prs.slides, 1):
                slide_text = []
                
                for shape in slide.shapes:
                    if hasattr(shape, 'text') and shape.text.strip():
                        slide_text.append(shape.text.strip())
                
                if slide_text:
                    content.append({
                        "slide": slide_num,
                        "content": "\n".join(slide_text)
                    })
            
            return {
                "type": "powerpoint",
                "slides": len(prs.slides),
                "content": content
            }
            
        except Exception as e:
            return {"error": f"PowerPoint extraction failed: {str(e)}"}
    
    def extract_docx_content(self, file_path):
        """Extract content from Word documents"""
        try:
            doc = docx.Document(file_path)
            content = []
            
            for para_num, paragraph in enumerate(doc.paragraphs, 1):
                if paragraph.text.strip():
                    content.append({
                        "paragraph": para_num,
                        "content": paragraph.text.strip()
                    })
            
            return {
                "type": "word",
                "paragraphs": len(doc.paragraphs),
                "content": content
            }
            
        except Exception as e:
            return {"error": f"Word extraction failed: {str(e)}"}
    
    def extract_text_content(self, file_path):
        """Extract content from text files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            return {
                "type": "text",
                "content": content
            }
            
        except Exception as e:
            return {"error": f"Text extraction failed: {str(e)}"}
    
    def extract_csv_content(self, file_path):
        """Extract content from CSV files"""
        try:
            df = pd.read_csv(file_path)
            
            return {
                "type": "csv",
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": df.columns.tolist(),
                "sample_data": df.head(5).to_dict('records'),
                "text_summary": self.summarize_dataframe(df)
            }
            
        except Exception as e:
            return {"error": f"CSV extraction failed: {str(e)}"}
    
    def summarize_dataframe(self, df):
        """Create text summary of dataframe content"""
        summary = []
        
        for col in df.columns:
            if df[col].dtype == 'object':  # Text columns
                unique_vals = df[col].dropna().unique()
                if len(unique_vals) <= 20:  # If reasonable number of unique values
                    summary.append(f"{col}: {', '.join(map(str, unique_vals))}")
        
        return summary
    
    def search_content_for_keywords(self, extracted_content, keywords):
        """Search extracted content for specific keywords"""
        matches = []
        keywords_lower = [kw.lower() for kw in keywords]
        
        def search_text(text, location_info):
            text_lower = text.lower()
            for keyword in keywords_lower:
                if keyword in text_lower:
                    # Find context around the keyword
                    start = max(0, text_lower.find(keyword) - 100)
                    end = min(len(text), text_lower.find(keyword) + len(keyword) + 100)
                    context = text[start:end]
                    
                    matches.append({
                        "keyword": keyword,
                        "location": location_info,
                        "context": context.strip(),
                        "full_text": text
                    })
        
        if "error" in extracted_content:
            return {"error": extracted_content["error"]}
        
        content_type = extracted_content.get("type", "unknown")
        content_data = extracted_content.get("content", [])
        
        if content_type == "pdf":
            for page_data in content_data:
                search_text(page_data["content"], f"Page {page_data['page']}")
        
        elif content_type in ["powerpoint"]:
            for slide_data in content_data:
                search_text(slide_data["content"], f"Slide {slide_data['slide']}")
        
        elif content_type == "word":
            for para_data in content_data:
                search_text(para_data["content"], f"Paragraph {para_data['paragraph']}")
        
        elif content_type == "excel":
            for sheet_data in content_data:
                for text in sheet_data.get("text_content", []):
                    search_text(text, f"Sheet: {sheet_data['sheet']}")
        
        elif content_type == "text":
            search_text(content_data, "Full document")
        
        return {
            "matches": matches,
            "total_matches": len(matches),
            "keywords_searched": keywords
        }

def test_extractor():
    """Test the document extractor"""
    extractor = DocumentContentExtractor()
    
    # Test with a known file
    file_path = "Z:\\knowledgebase\\EFRM-427768 767577216-01 QP Physician Release.pdf"
    
    print(f"Testing extraction from: {file_path}")
    
    # Extract content
    content = extractor.extract_document_content(file_path)
    
    if "error" in content:
        print(f"Error: {content['error']}")
        return
    
    print(f"Document type: {content['type']}")
    print(f"Pages: {content.get('pages', 'N/A')}")
    
    # Search for YesCart
    search_results = extractor.search_content_for_keywords(content, ["YesCart", "CQA", "physician", "therapy"])
    
    print(f"\nSearch Results:")
    print(f"Total matches: {search_results['total_matches']}")
    
    for match in search_results['matches'][:3]:  # Show first 3 matches
        print(f"\nKeyword: {match['keyword']}")
        print(f"Location: {match['location']}")
        print(f"Context: {match['context'][:200]}...")

if __name__ == "__main__":
    test_extractor()
