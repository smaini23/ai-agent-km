    def format_response(self, documents, insights, query):
        """Format response optimized for user experience"""
        if not documents:
            return "I couldn't find specific information to answer your query. Please try rephrasing your question or check if the documents contain the information you're looking for."
        
        # Detect query type
        query_lower = query.lower()
        is_inventory_query = any(keyword in query_lower for keyword in 
            ['on-hand', 'status', 'inventory', 'stock', 'item number', 'availability'])
        
        # Extract item number if present
        item_numbers = re.findall(r'\b[A-Z]{2,3}\d{6}[-][A-Z0-9]{2,3}\b', query, re.IGNORECASE)
        item_number = item_numbers[0] if item_numbers else None
        
        response_parts = []
        
        if is_inventory_query:
            # INVENTORY FORMAT - Concise and Direct
            response_parts.append("### 📋 Inventory Status")
            
            # Find specific status information
            status_found = False
            for doc in documents[:2]:
                content = doc.get('content', '')
                if item_number and item_number in content:
                    lines = content.split('\n')
                    for line in lines:
                        if item_number in line and any(status in line.lower() for status in ['on-hand', 'available', 'stock', 'quantity']):
                            response_parts.append(f"**{item_number}:** {line.strip()}")
                            status_found = True
                            break
                    if status_found:
                        break
            
            if not status_found:
                response_parts.append(f"**Item {item_number or 'Information'}:** Found in documents below")
            
            # Extract and display images directly with status
            images = self._extract_relevant_images(documents[:2])
            if images:
                response_parts.append("")
                for i, img_data in enumerate(images[:2]):
                    response_parts.append(f"![Status Documentation](data:image/png;base64,{img_data})")
                    
            # Add source reference
            response_parts.append("")
            source = documents[0].get('source', 'Document')
            page = documents[0].get('page', 'N/A')
            response_parts.append(f"**Source:** {source} (Page {page})")
            
        else:
            # GENERAL FORMAT - More detailed
            response_parts.append("## 🎯 Answer")
            
            # Extract key information
            for i, doc in enumerate(documents[:2], 1):
                content = doc.get('content', '')
                # Get first meaningful sentence
                sentences = [s.strip() for s in content.split('.') if len(s.strip()) > 20]
                if sentences:
                    response_parts.append(f"• {sentences[0]}.")
            
            response_parts.append("")
            
            # Add clean insights if valuable
            if insights and len(insights.strip()) > 20:
                clean_insights = insights.replace('**', '').replace('*', '').strip()
                # Skip CQA and regulatory content
                if clean_insights and not any(skip in clean_insights.lower() for skip in ['cqa', 'regulatory', 'compliance']):
                    response_parts.append("## 💡 Key Points")
                    insight_lines = [line.strip() for line in clean_insights.split('\n') if line.strip()]
                    for line in insight_lines[:2]:
                        if len(line) > 10:
                            response_parts.append(f"• {line}")
                    response_parts.append("")
            
            # Add images for general queries
            images = self._extract_relevant_images(documents[:2])
            if images:
                response_parts.append("## 📊 Related Documentation")
                for i, img_data in enumerate(images[:2]):
                    response_parts.append(f"![Related Documentation](data:image/png;base64,{img_data})")
                response_parts.append("")
            
            # Add sources
            response_parts.append("## 📚 Sources")
            for i, doc in enumerate(documents[:2], 1):
                source = doc.get('source', 'Unknown')
                page = doc.get('page', 'N/A')
                response_parts.append(f"{i}. {source} (Page {page})")
        
        return "\n".join(response_parts)
    
    def _extract_relevant_images(self, documents):
        """Extract images from relevant documents"""
        images = []
        if hasattr(self, 'image_extractor') and self.image_extractor:
            for doc in documents:
                try:
                    source = doc.get('source', '')
                    if source and source.endswith('.pdf'):
                        doc_path = os.path.join(self.doc_folder, source)
                        if os.path.exists(doc_path):
                            doc_images = self.image_extractor.extract_images_from_pdf(doc_path, doc.get('page', 1))
                            images.extend(doc_images)
                except Exception as e:
                    print(f"Error extracting images: {e}")
        return images
