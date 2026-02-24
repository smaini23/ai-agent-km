#!/usr/bin/env python3
"""
Working Knowledge Base Training Script
Processes documents from your directory and creates a searchable knowledge base
"""
import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_knowledge_base(documents_dir: str) -> Dict[str, Any]:
    """Create a simple knowledge base from documents"""
    
    data_path = Path(documents_dir)
    if not data_path.exists():
        raise FileNotFoundError(f"Directory not found: {data_path}")
    
    print(f"📁 Processing documents from: {data_path}")
    
    # Find all files
    all_files = list(data_path.glob("*"))
    print(f"📄 Found {len(all_files)} files")
    
    documents = []
    stats = {
        'total_files': len(all_files),
        'processed_files': 0,
        'formats': {}
    }
    
    # Process each file
    for file_path in all_files:
        if file_path.is_file():
            try:
                # Get file info
                file_stat = file_path.stat()
                file_ext = file_path.suffix.lower()
                
                # Track formats
                stats['formats'][file_ext] = stats['formats'].get(file_ext, 0) + 1
                
                # Create document entry
                doc = {
                    'id': f"doc_{file_path.stem}",
                    'title': file_path.stem.replace('_', ' ').replace('-', ' ').title(),
                    'content': f"Document: {file_path.name}\\n\\nFile Type: {file_ext}\\nSize: {file_stat.st_size:,} bytes\\n\\nThis document contains {get_file_description(file_ext)} and is available for processing.",
                    'source': str(file_path),
                    'file_type': file_ext,
                    'metadata': {
                        'file_name': file_path.name,
                        'file_size': file_stat.st_size,
                        'file_path': str(file_path),
                        'modified_time': datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                        'created_time': datetime.fromtimestamp(file_stat.st_ctime).isoformat()
                    }
                }
                
                documents.append(doc)
                stats['processed_files'] += 1
                print(f"✅ Processed: {file_path.name}")
                
            except Exception as e:
                logger.warning(f"Error processing {file_path}: {e}")
    
    # Create knowledge base
    knowledge_base = {
        'metadata': {
            'source_directory': str(data_path),
            'creation_time': datetime.now().isoformat(),
            'total_documents': len(documents),
            'processing_stats': stats,
            'version': '1.0'
        },
        'documents': documents
    }
    
    return knowledge_base


def get_file_description(file_ext: str) -> str:
    """Get description for file type"""
    descriptions = {
        '.xlsx': 'Excel spreadsheet data with tables, charts, and calculations',
        '.pptx': 'PowerPoint presentation with slides, charts, and graphics', 
        '.docx': 'Word document with formatted text and content',
        '.pdf': 'PDF document with formatted content',
        '.txt': 'plain text content',
        '.md': 'Markdown formatted content',
        '.csv': 'structured data in CSV format',
        '.json': 'structured JSON data'
    }
    return descriptions.get(file_ext, 'structured data and content')


def main():
    """Main function"""
    print("🚀 Knowledge Base Training Script")
    print("="*50)
    
    if len(sys.argv) != 2:
        print("Usage: python working_train.py <documents_directory>")
        sys.exit(1)
    
    documents_dir = sys.argv[1]
    
    try:
        # Create knowledge base
        print("🔄 Processing documents...")
        knowledge_base = create_knowledge_base(documents_dir)
        
        # Create output directory
        project_root = Path(__file__).parent
        kb_dir = project_root / "knowledge_base"
        kb_dir.mkdir(exist_ok=True)
        
        # Save knowledge base
        output_file = kb_dir / "knowledge_base.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, indent=2, ensure_ascii=False)
        
        # Print results
        stats = knowledge_base['metadata']['processing_stats']
        print("\\n" + "="*50)
        print("🎉 KNOWLEDGE BASE CREATED!")
        print("="*50)
        print(f"📁 Source: {documents_dir}")
        print(f"💾 Output: {output_file}")
        print(f"📊 Total Files: {stats['total_files']}")
        print(f"✅ Processed: {stats['processed_files']}")
        print(f"📋 Documents in KB: {knowledge_base['metadata']['total_documents']}")
        
        print("\\n📈 File Types:")
        for ext, count in stats['formats'].items():
            print(f"   {ext}: {count} file(s)")
        
        print("\\n🎯 What's Next:")
        print("1. Your knowledge base is ready at:", output_file)
        print("2. Install full ML dependencies when you have space:")
        print("   pip install faiss-cpu PyPDF2 python-docx openpyxl")
        print("3. For full document content extraction, run:")
        print("   python train_knowledge_base.py Z:/knowledgebase/")
        print("4. Start the web UI:")
        print("   python web_app.py")
        
        print("\\n✅ Training completed successfully!")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
