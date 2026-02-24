#!/usr/bin/env python3
"""
Simplified Knowledge Base Training Script
Works with minimal dependencies when disk space is limited
"""
import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import glob

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SimpleDocumentProcessor:
    """Simplified document processor that works without heavy ML dependencies"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.supported_formats = ['.txt', '.md', '.py', '.js', '.json', '.csv']
        self.metadata_only_formats = ['.xlsx', '.pptx', '.docx', '.pdf']
        
    def process_documents(self) -> Dict[str, Any]:
        """Process documents and create a simple knowledge base"""
        
        if not self.data_dir.exists():
            raise FileNotFoundError(f"Directory not found: {self.data_dir}")
        
        logger.info(f"Processing documents from: {self.data_dir}")
        
        documents = []
        stats = {
            'total_files': 0,
            'processed_files': 0,
            'skipped_files': 0,
            'total_chunks': 0,
            'formats': {}
        }
        
        # Find all files (supported and metadata-only)
        all_files = []
        metadata_files = []
        
        # Supported formats
        for ext in self.supported_formats:
            pattern = f"**/*{ext}"
            files = list(self.data_dir.glob(pattern))
            all_files.extend(files)
            stats['formats'][ext] = len(files)
        
        # Metadata-only formats
        for ext in self.metadata_only_formats:
            pattern = f"**/*{ext}"
            files = list(self.data_dir.glob(pattern))
            metadata_files.extend(files)
            stats['formats'][ext] = len(files)
        
        stats['total_files'] = len(all_files) + len(metadata_files)
        logger.info(f"Found {len(all_files)} text files and {len(metadata_files)} binary files")
        
        # Process text files
        for file_path in all_files:
            try:
                content = self._read_file(file_path)
                if content:
                    chunks = self._chunk_content(content, file_path)
                    documents.extend(chunks)
                    stats['processed_files'] += 1
                    stats['total_chunks'] += len(chunks)
                else:
                    stats['skipped_files'] += 1
                    
            except Exception as e:
                logger.warning(f"Error processing {file_path}: {e}")
                stats['skipped_files'] += 1
        
        # Process binary files (metadata only)
        for file_path in metadata_files:
            try:
                metadata_doc = self._create_metadata_document(file_path)
                documents.append(metadata_doc)
                stats['processed_files'] += 1
                stats['total_chunks'] += 1
                    
            except Exception as e:
                logger.warning(f"Error processing metadata for {file_path}: {e}")
                stats['skipped_files'] += 1
        
        # Create knowledge base structure
        knowledge_base = {
            'metadata': {
                'source_directory': str(self.data_dir),
                'creation_time': str(Path().absolute()),
                'total_documents': len(documents),
                'processing_stats': stats
            },
            'documents': documents
        }
        
        return knowledge_base
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """Read file content safely"""
        try:
            # Try UTF-8 first
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                # Fallback to latin-1
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                logger.warning(f"Could not read {file_path}: {e}")
                return None
        except Exception as e:
            logger.warning(f"Error reading {file_path}: {e}")
            return None
    
    def _chunk_content(self, content: str, file_path: Path, chunk_size: int = 1000) -> List[Dict]:
        """Split content into chunks"""
        chunks = []
        
        # Simple chunking by lines
        lines = content.split('\n')
        current_chunk = ""
        chunk_num = 0
        
        for line in lines:
            if len(current_chunk) + len(line) > chunk_size and current_chunk:
                # Save current chunk
                chunk_data = {
                    'id': f"{file_path.stem}_{chunk_num}",
                    'content': current_chunk.strip(),
                    'source': str(file_path),
                    'chunk_number': chunk_num,
                    'file_type': file_path.suffix,
                    'metadata': {
                        'file_name': file_path.name,
                        'file_size': len(current_chunk),
                        'relative_path': str(file_path.relative_to(self.data_dir))
                    }
                }
                chunks.append(chunk_data)
                chunk_num += 1
                current_chunk = line
            else:
                current_chunk += "\n" + line
        
        # Add final chunk if not empty
        if current_chunk.strip():
            chunk_data = {
                'id': f"{file_path.stem}_{chunk_num}",
                'content': current_chunk.strip(),
                'source': str(file_path),
                'chunk_number': chunk_num,
                'file_type': file_path.suffix,
                'metadata': {
                    'file_name': file_path.name,
                    'file_size': len(current_chunk),
                    'relative_path': str(file_path.relative_to(self.data_dir))
                }
            }
            chunks.append(chunk_data)
        
        return chunks
    
    def _create_metadata_document(self, file_path: Path) -> Dict:
        """Create metadata-only document for binary files"""
        file_stat = file_path.stat()
        
        return {
            'id': f"metadata_{file_path.stem}",
            'content': f"File: {file_path.name}\nType: {file_path.suffix}\nSize: {file_stat.st_size} bytes\nPath: {file_path.relative_to(self.data_dir)}\n\nThis is a {file_path.suffix} file that requires specialized processing. Content extraction requires additional dependencies.",
            'source': str(file_path),
            'chunk_number': 0,
            'file_type': file_path.suffix,
            'is_metadata_only': True,
            'metadata': {
                'file_name': file_path.name,
                'file_size': file_stat.st_size,
                'relative_path': str(file_path.relative_to(self.data_dir)),
                'modified_time': str(file_stat.st_mtime),
                'requires_specialized_processing': True
            }
        }


def main():
    """Main training function"""
    print("🚀 Starting simple training script...")
    
    if len(sys.argv) != 2:
        print("Usage: python simple_train.py <documents_directory>")
        sys.exit(1)
    
    documents_dir = sys.argv[1]
    print(f"📁 Processing directory: {documents_dir}")
    
    try:
        # Process documents
        processor = SimpleDocumentProcessor(documents_dir)
        knowledge_base = processor.process_documents()
        
        # Create knowledge_base directory
        kb_dir = project_root / "knowledge_base"
        kb_dir.mkdir(exist_ok=True)
        
        # Save knowledge base
        output_file = kb_dir / "simple_knowledge_base.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, indent=2, ensure_ascii=False)
        
        # Print summary
        stats = knowledge_base['metadata']['processing_stats']
        print("\n" + "="*60)
        print("📚 KNOWLEDGE BASE CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"📁 Source Directory: {documents_dir}")
        print(f"💾 Knowledge Base: {output_file}")
        print(f"📊 Total Files Found: {stats['total_files']}")
        print(f"✅ Files Processed: {stats['processed_files']}")
        print(f"❌ Files Skipped: {stats['skipped_files']}")
        print(f"📄 Total Chunks: {stats['total_chunks']}")
        print(f"📋 Total Documents in KB: {knowledge_base['metadata']['total_documents']}")
        
        print("\n📈 File Format Breakdown:")
        for ext, count in stats['formats'].items():
            print(f"   {ext}: {count} files")
        
        print("\n🎯 Next Steps:")
        print("1. Install ML dependencies when you have disk space:")
        print("   pip install faiss-cpu PyPDF2 python-docx")
        print("2. Run full training with: python train_knowledge_base.py")
        print("3. Start web UI with: python web_app.py")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
