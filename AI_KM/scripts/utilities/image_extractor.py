import os
import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFont
import base64
import io
import re
from pathlib import Path

class DocumentImageExtractor:
    """Extract images from document sections containing specific keywords"""
    
    def __init__(self):
        self.output_dir = "extracted_images"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def extract_pdf_section_images(self, file_path, keywords, max_sections=3):
        """Extract images of PDF sections containing keywords"""
        try:
            doc = fitz.open(file_path)
            extracted_sections = []
            
            # First, scan ALL pages to find best matches (prioritize multi-word phrases)
            page_scores = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text().lower()
                
                # Score pages by keyword match quality
                score = 0
                matched_keywords = []
                
                for keyword in keywords:
                    if keyword.lower() in text:
                        # Multi-word phrases score higher
                        word_count = len(keyword.split())
                        keyword_score = word_count * 10  # 10 points per word
                        score += keyword_score
                        matched_keywords.append(keyword)
                
                if score > 0:
                    page_scores.append({
                        'page_num': page_num,
                        'score': score,
                        'keywords': matched_keywords
                    })
            
            # Sort pages by score (highest first) and take top matches
            page_scores.sort(key=lambda x: x['score'], reverse=True)
            
            # Extract images from top-scoring pages
            for page_info in page_scores[:max_sections]:
                page_num = page_info['page_num']
                keyword_matches = page_info['keywords']
                page = doc[page_num]
                text = page.get_text().lower()
                
                print(f"📄 Found keywords {keyword_matches} on page {page_num + 1} (score: {page_info['score']})")
                    
                # Extract the entire page as image
                mat = fitz.Matrix(2, 2)  # 2x zoom for better quality
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PIL Image
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                
                # Highlight keyword sections (optional enhancement)
                highlighted_img = self.highlight_keywords_on_image(img, page, keywords)
                
                # Save image
                filename = f"page_{page_num + 1}_keywords_{'_'.join([kw.replace(' ', '_') for kw in keyword_matches[:2]])}.png"
                image_path = os.path.join(self.output_dir, filename)
                highlighted_img.save(image_path)
                
                # Convert to base64 for web display
                img_base64 = self.image_to_base64(highlighted_img)
                
                extracted_sections.append({
                    "page": page_num + 1,
                    "keywords_found": keyword_matches,
                    "image_path": image_path,
                    "image_base64": img_base64,
                    "text_preview": text[:200] + "..."
                })
            
            doc.close()
            return {
                "success": True,
                "sections": extracted_sections,
                "total_sections": len(extracted_sections)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Image extraction failed: {str(e)}"
            }
    
    def highlight_keywords_on_image(self, img, page, keywords):
        """Highlight keyword locations on the image"""
        try:
            # Create a copy of the image for highlighting
            highlighted_img = img.copy()
            draw = ImageDraw.Draw(highlighted_img, 'RGBA')
            
            # Get text blocks with coordinates
            blocks = page.get_text("dict")["blocks"]
            
            for block in blocks:
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text = span["text"].lower()
                            
                            # Check if any keyword is in this text span
                            for keyword in keywords:
                                if keyword.lower() in text:
                                    # Get bounding box and scale it (since we used 2x zoom)
                                    bbox = span["bbox"]
                                    x0, y0, x1, y1 = [coord * 2 for coord in bbox]  # Scale for 2x zoom
                                    
                                    # Draw semi-transparent highlight
                                    draw.rectangle([x0-2, y0-2, x1+2, y1+2], 
                                                 fill=(255, 255, 0, 100),  # Yellow highlight
                                                 outline=(255, 215, 0, 200))  # Gold border
                                    break
            
            return highlighted_img
            
        except Exception as e:
            print(f"Warning: Could not highlight keywords: {e}")
            return img  # Return original image if highlighting fails
    
    def image_to_base64(self, img):
        """Convert PIL Image to base64 string for web display"""
        buffer = io.BytesIO()
        # Resize if too large (for web performance)
        if img.width > 800:
            ratio = 800 / img.width
            new_size = (800, int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        img.save(buffer, format='PNG', quality=85)
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        return img_base64
    
    def create_thumbnail(self, img, max_size=(300, 400)):
        """Create thumbnail for preview"""
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        return img

# Test the image extractor
if __name__ == "__main__":
    extractor = DocumentImageExtractor()
    
    # Test with YesCart PDF
    file_path = "Z:\\knowledgebase\\EFRM-427768 767577216-01 QP Physician Release.pdf"
    keywords = ["YesCart", "CQA", "FRM-15374", "quality assessment"]
    
    print(f"🖼️  Extracting images from: {os.path.basename(file_path)}")
    
    result = extractor.extract_pdf_section_images(file_path, keywords)
    
    if result["success"]:
        print(f"✅ Successfully extracted {result['total_sections']} section images")
        
        for i, section in enumerate(result["sections"], 1):
            print(f"\n📷 Section {i}:")
            print(f"   Page: {section['page']}")
            print(f"   Keywords found: {', '.join(section['keywords_found'])}")
            print(f"   Image saved to: {section['image_path']}")
            print(f"   Base64 length: {len(section['image_base64'])} chars")
    else:
        print(f"❌ Error: {result['error']}")
