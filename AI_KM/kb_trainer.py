#!/usr/bin/env python3
"""
Simple Knowledge Base Training Script
Scans directories for business documents and adds them to the knowledge base
"""

import os
import json
from datetime import datetime
from pathlib import Path

class SimpleKBTrainer:
    def __init__(self, kb_path="knowledge_base/knowledge_base.json"):
        self.kb_path = kb_path
        self.kb = self.load_kb()
        
        # Supported business document types
        self.supported_types = {
            '.xlsx': 'Excel Spreadsheet',
            '.xls': 'Excel Spreadsheet (Legacy)', 
            '.pptx': 'PowerPoint Presentation',
            '.ppt': 'PowerPoint Presentation (Legacy)',
            '.docx': 'Word Document',
            '.doc': 'Word Document (Legacy)',
            '.pdf': 'PDF Document',
            '.txt': 'Text Document',
            '.csv': 'CSV Data File'
        }
    
    def load_kb(self):
        """Load existing knowledge base or create new one"""
        if os.path.exists(self.kb_path):
            with open(self.kb_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "metadata": {
                "creation_time": datetime.now().isoformat(),
                "total_documents": 0,
                "processing_stats": {"total_files": 0, "processed_files": 0, "formats": {}},
                "version": "1.0"
            },
            "documents": []
        }
    
    def get_existing_files(self):
        """Get set of files already in KB"""
        return {doc.get("metadata", {}).get("file_path") for doc in self.kb.get("documents", [])}
    
    def create_doc_entry(self, file_path):
        """Create document entry for file"""
        try:
            stat = os.stat(file_path)
            size = stat.st_size
            modified = datetime.fromtimestamp(stat.st_mtime).isoformat()
            
            path_obj = Path(file_path)
            name = path_obj.name
            stem = path_obj.stem
            ext = path_obj.suffix.lower()
            
            if ext not in self.supported_types:
                return None
            
            # Generate smart description
            description = self.generate_description(stem, ext)
            
            doc = {
                "id": f"doc_{stem.replace(' ', '_').replace('-', '_')}",
                "title": stem.replace('_', ' ').replace('-', ' ').title(),
                "description": description,
                "content": f"Document: {name}\\n\\nFile Type: {ext}\\nSize: {size:,} bytes\\n\\n{description}",
                "source": file_path,
                "file_type": ext,
                "file_path": file_path,
                "file_size": size,
                "metadata": {
                    "file_name": name,
                    "file_size": size,
                    "file_path": file_path,
                    "modified_time": modified,
                    "created_time": datetime.now().isoformat(),
                    "file_extension": ext
                }
            }
            
            return doc
            
        except Exception as e:
            print(f"❌ Error processing {file_path}: {e}")
            return None
    
    def generate_description(self, filename, ext):
        """Generate intelligent description based on filename"""
        name_lower = filename.lower()
        type_desc = self.supported_types.get(ext, 'Document')
        
        hints = []
        
        # Analyze filename for content
        if any(word in name_lower for word in ['dag', 'upgrade', 'migration']):
            hints.append("Contains DAG upgrade and migration planning data")
        
        if any(word in name_lower for word in ['cost', 'budget', 'savings', 'financial']):
            hints.append("Contains financial analysis and cost data")
        
        if any(word in name_lower for word in ['infrastructure', 'server', 'hardware']):
            hints.append("Contains infrastructure and systems information")
        
        if any(word in name_lower for word in ['commercial', 'business', 'revenue']):
            hints.append("Contains commercial and business insights")
        
        if any(word in name_lower for word in ['tracker', 'issues', 'problems']):
            hints.append("Contains issue tracking and problem management")
        
        if any(word in name_lower for word in ['report', 'summary', 'analysis']):
            hints.append("Contains analytical reports and summaries")
        
        base_desc = f"This document contains {type_desc.lower()} data"
        
        if hints:
            return f"{base_desc}. {' and '.join(hints)}."
        else:
            return f"{base_desc} and is available for business analysis."
    
    def scan_directory(self, dir_path, recursive=True):
        """Scan directory for new files"""
        print(f"📁 Scanning: {dir_path}")
        
        if not os.path.exists(dir_path):
            print(f"❌ Directory not found: {dir_path}")
            return []
        
        existing_files = self.get_existing_files()
        new_docs = []
        scanned = 0
        
        if recursive:
            for root, dirs, files in os.walk(dir_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    scanned += 1
                    
                    if file_path not in existing_files:
                        doc = self.create_doc_entry(file_path)
                        if doc:
                            new_docs.append(doc)
                            print(f"✅ Added: {file} ({doc['file_size']:,} bytes)")
                        else:
                            ext = Path(file).suffix.lower()
                            if ext not in self.supported_types:
                                print(f"⏭️  Skipped unsupported: {file}")
                    else:
                        print(f"⚠️  Already exists: {file}")
        else:
            for file in os.listdir(dir_path):
                file_path = os.path.join(dir_path, file)
                if os.path.isfile(file_path):
                    scanned += 1
                    
                    if file_path not in existing_files:
                        doc = self.create_doc_entry(file_path)
                        if doc:
                            new_docs.append(doc)
                            print(f"✅ Added: {file} ({doc['file_size']:,} bytes)")
                    else:
                        print(f"⚠️  Already exists: {file}")
        
        print(f"📊 Scanned {scanned} files, found {len(new_docs)} new documents")
        return new_docs
    
    def add_documents(self, docs):
        """Add documents to knowledge base"""
        if not docs:
            print("ℹ️  No new documents to add")
            return
        
        self.kb["documents"].extend(docs)
        
        # Update metadata
        self.kb["metadata"]["total_documents"] = len(self.kb["documents"])
        self.kb["metadata"]["last_updated"] = datetime.now().isoformat()
        
        # Update stats
        stats = self.kb["metadata"]["processing_stats"]
        stats["processed_files"] = len(self.kb["documents"])
        
        # Count formats
        formats = {}
        for doc in self.kb["documents"]:
            ext = doc.get("file_type", "unknown")
            formats[ext] = formats.get(ext, 0) + 1
        stats["formats"] = formats
        
        print(f"✨ Added {len(docs)} documents to knowledge base")
    
    def save(self):
        """Save knowledge base"""
        os.makedirs(os.path.dirname(self.kb_path) if os.path.dirname(self.kb_path) else '.', exist_ok=True)
        
        with open(self.kb_path, 'w', encoding='utf-8') as f:
            json.dump(self.kb, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Knowledge base saved: {self.kb_path}")
    
    def show_summary(self):
        """Show knowledge base summary"""
        docs = self.kb.get("documents", [])
        meta = self.kb.get("metadata", {})
        
        print("\n" + "="*60)
        print("📚 KNOWLEDGE BASE SUMMARY")
        print("="*60)
        print(f"Total Documents: {len(docs)}")
        print(f"Last Updated: {meta.get('last_updated', 'Unknown')}")
        
        formats = meta.get("processing_stats", {}).get("formats", {})
        if formats:
            print("\\n📊 File Types:")
            for ext, count in formats.items():
                print(f"   {ext}: {count} files")
        
        print("\\n📋 Documents:")
        for i, doc in enumerate(docs, 1):
            title = doc.get("title", "Unknown")
            size_mb = round(doc.get("file_size", 0) / (1024*1024), 2)
            print(f"   {i}. {title} ({size_mb} MB)")
        print("="*60)

def main():
    """Interactive knowledge base training"""
    print("🤖 Knowledge Base Training System")
    print("=" * 60)
    
    trainer = SimpleKBTrainer()
    
    while True:
        print("\\nOptions:")
        print("1. Scan directory for new files")
        print("2. Add single file") 
        print("3. View knowledge base summary")
        print("4. Exit")
        
        choice = input("\\nChoose (1-4): ").strip()
        
        if choice == '1':
            dir_path = input("Enter directory path: ").strip()
            if dir_path:
                recursive = input("Scan subdirectories? (y/n): ").lower().strip() == 'y'
                new_docs = trainer.scan_directory(dir_path, recursive)
                
                if new_docs:
                    if input(f"Add {len(new_docs)} new documents? (y/n): ").lower().strip() == 'y':
                        trainer.add_documents(new_docs)
                        trainer.save()
                        print("✅ Knowledge base updated!")
        
        elif choice == '2':
            file_path = input("Enter file path: ").strip()
            if file_path and os.path.exists(file_path):
                doc = trainer.create_doc_entry(file_path)
                if doc:
                    trainer.add_documents([doc])
                    trainer.save()
                    print("✅ File added!")
                else:
                    print("❌ Unsupported file type")
            else:
                print("❌ File not found")
        
        elif choice == '3':
            trainer.show_summary()
        
        elif choice == '4':
            print("👋 Training complete!")
            break
        
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()
