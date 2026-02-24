"""
Document Training and Indexing System
Handles document ingestion, embedding generation, and model training for enterprise knowledge base
"""

import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import json
import hashlib
import pickle
from datetime import datetime
from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader
import torch
import faiss
from sklearn.metrics.pairwise import cosine_similarity

from agents.doc_retriever import DocRetriever
from agents.citations import Citations


@dataclass
class DocumentChunk:
    """Represents a processed document chunk"""
    chunk_id: str
    content: str
    title: str
    source_path: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    chunk_index: int = 0
    total_chunks: int = 1
    metadata: Dict[str, Any] = None
    embedding: Optional[np.ndarray] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.metadata is None:
            self.metadata = {}


@dataclass
class TrainingExample:
    """Training example for fine-tuning retrieval models"""
    query: str
    positive_chunks: List[str]  # Relevant chunk IDs
    negative_chunks: List[str]  # Irrelevant chunk IDs
    difficulty: str = "medium"  # easy, medium, hard


class DocumentProcessor:
    """Processes various document formats into searchable chunks"""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.logger = logging.getLogger(__name__)
        
        # Initialize document parsers
        self.parsers = {
            '.pdf': self._parse_pdf,
            '.docx': self._parse_docx,
            '.doc': self._parse_docx,
            '.txt': self._parse_text,
            '.md': self._parse_markdown,
            '.xlsx': self._parse_excel,
            '.csv': self._parse_csv,
            '.html': self._parse_html,
            '.pptx': self._parse_powerpoint
        }
    
    async def process_documents(self, document_paths: List[Path]) -> List[DocumentChunk]:
        """Process multiple documents into chunks"""
        all_chunks = []
        
        for doc_path in document_paths:
            try:
                self.logger.info(f"Processing document: {doc_path}")
                chunks = await self._process_single_document(doc_path)
                all_chunks.extend(chunks)
                self.logger.info(f"Created {len(chunks)} chunks from {doc_path.name}")
            except Exception as e:
                self.logger.error(f"Error processing {doc_path}: {e}")
                continue
        
        return all_chunks
    
    async def _process_single_document(self, doc_path: Path) -> List[DocumentChunk]:
        """Process a single document into chunks"""
        extension = doc_path.suffix.lower()
        
        if extension not in self.parsers:
            raise ValueError(f"Unsupported file type: {extension}")
        
        # Parse document content
        parser = self.parsers[extension]
        document_data = await parser(doc_path)
        
        # Create chunks
        chunks = []
        text_chunks = self._create_text_chunks(
            document_data['content'], 
            self.chunk_size, 
            self.chunk_overlap
        )
        
        for i, chunk_text in enumerate(text_chunks):
            chunk_id = self._generate_chunk_id(doc_path, i)
            
            chunk = DocumentChunk(
                chunk_id=chunk_id,
                content=chunk_text.strip(),
                title=document_data.get('title', doc_path.stem),
                source_path=str(doc_path),
                page_number=document_data.get('page_number'),
                section=document_data.get('section'),
                chunk_index=i,
                total_chunks=len(text_chunks),
                metadata={
                    'file_size': doc_path.stat().st_size,
                    'file_modified': datetime.fromtimestamp(doc_path.stat().st_mtime),
                    'document_type': extension[1:],
                    'author': document_data.get('author'),
                    'created_date': document_data.get('created_date')
                }
            )
            chunks.append(chunk)
        
        return chunks
    
    def _create_text_chunks(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + chunk_size, len(text))
            
            # Try to break at sentence boundary
            if end < len(text):
                for i in range(end, max(start + chunk_size // 2, start), -1):
                    if text[i] in '.!?\n':
                        end = i + 1
                        break
            
            chunk = text[start:end]
            if chunk.strip():
                chunks.append(chunk)
            
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def _generate_chunk_id(self, doc_path: Path, chunk_index: int) -> str:
        """Generate unique chunk ID"""
        content = f"{doc_path}_{chunk_index}"
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    async def _parse_pdf(self, pdf_path: Path) -> Dict[str, Any]:
        """Parse PDF document"""
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(str(pdf_path))
            content = ""
            
            for page_num, page in enumerate(reader.pages):
                content += f"\n\n--- Page {page_num + 1} ---\n"
                content += page.extract_text()
            
            metadata = reader.metadata or {}
            
            return {
                'content': content,
                'title': metadata.get('/Title', pdf_path.stem),
                'author': metadata.get('/Author'),
                'created_date': metadata.get('/CreationDate')
            }
        except Exception as e:
            self.logger.error(f"Error parsing PDF {pdf_path}: {e}")
            raise
    
    async def _parse_docx(self, docx_path: Path) -> Dict[str, Any]:
        """Parse DOCX document"""
        try:
            from docx import Document
            
            doc = Document(str(docx_path))
            content = ""
            
            for para in doc.paragraphs:
                content += para.text + "\n"
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = "\t".join([cell.text for cell in row.cells])
                    content += row_text + "\n"
            
            return {
                'content': content,
                'title': docx_path.stem,
                'author': doc.core_properties.author,
                'created_date': doc.core_properties.created
            }
        except Exception as e:
            self.logger.error(f"Error parsing DOCX {docx_path}: {e}")
            raise
    
    async def _parse_text(self, txt_path: Path) -> Dict[str, Any]:
        """Parse plain text file"""
        try:
            with open(txt_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                'content': content,
                'title': txt_path.stem
            }
        except Exception as e:
            self.logger.error(f"Error parsing text file {txt_path}: {e}")
            raise
    
    async def _parse_markdown(self, md_path: Path) -> Dict[str, Any]:
        """Parse Markdown file"""
        try:
            import markdown
            
            with open(md_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # Convert to HTML then extract text
            html = markdown.markdown(md_content)
            
            # Simple HTML tag removal for plain text
            import re
            text = re.sub(r'<[^>]+>', '', html)
            
            return {
                'content': text,
                'title': md_path.stem
            }
        except Exception as e:
            self.logger.error(f"Error parsing Markdown {md_path}: {e}")
            raise
    
    async def _parse_excel(self, excel_path: Path) -> Dict[str, Any]:
        """Parse Excel file"""
        try:
            import pandas as pd
            
            # Read all sheets
            xls = pd.ExcelFile(str(excel_path))
            content = ""
            
            for sheet_name in xls.sheet_names:
                df = pd.read_excel(xls, sheet_name=sheet_name)
                content += f"\n\n--- Sheet: {sheet_name} ---\n"
                content += df.to_string(index=False)
            
            return {
                'content': content,
                'title': excel_path.stem
            }
        except Exception as e:
            self.logger.error(f"Error parsing Excel {excel_path}: {e}")
            raise
    
    async def _parse_csv(self, csv_path: Path) -> Dict[str, Any]:
        """Parse CSV file"""
        try:
            import pandas as pd
            
            df = pd.read_csv(str(csv_path))
            content = df.to_string(index=False)
            
            return {
                'content': content,
                'title': csv_path.stem
            }
        except Exception as e:
            self.logger.error(f"Error parsing CSV {csv_path}: {e}")
            raise
    
    async def _parse_html(self, html_path: Path) -> Dict[str, Any]:
        """Parse HTML file"""
        try:
            from bs4 import BeautifulSoup
            
            with open(html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract title
            title_tag = soup.find('title')
            title = title_tag.text if title_tag else html_path.stem
            
            # Extract text content
            content = soup.get_text()
            
            return {
                'content': content,
                'title': title
            }
        except Exception as e:
            self.logger.error(f"Error parsing HTML {html_path}: {e}")
            raise
    
    async def _parse_powerpoint(self, ppt_path: Path) -> Dict[str, Any]:
        """Parse PowerPoint file"""
        try:
            from pptx import Presentation
            
            prs = Presentation(str(ppt_path))
            content = ""
            
            for slide_num, slide in enumerate(prs.slides):
                content += f"\n\n--- Slide {slide_num + 1} ---\n"
                
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content += shape.text + "\n"
            
            return {
                'content': content,
                'title': ppt_path.stem
            }
        except Exception as e:
            self.logger.error(f"Error parsing PowerPoint {ppt_path}: {e}")
            raise


class EmbeddingTrainer:
    """Handles embedding generation and model fine-tuning"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.logger = logging.getLogger(__name__)
        
        # Initialize FAISS index
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.faiss_index = None
        self.chunk_id_to_idx = {}
        self.idx_to_chunk_id = {}
    
    def generate_embeddings(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        """Generate embeddings for document chunks"""
        self.logger.info(f"Generating embeddings for {len(chunks)} chunks...")
        
        # Extract text content
        texts = [chunk.content for chunk in chunks]
        
        # Generate embeddings in batches
        embeddings = self.model.encode(
            texts, 
            batch_size=32, 
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        # Assign embeddings to chunks
        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding
        
        self.logger.info("Embeddings generated successfully")
        return chunks
    
    def build_faiss_index(self, chunks: List[DocumentChunk]):
        """Build FAISS index for fast similarity search"""
        self.logger.info("Building FAISS index...")
        
        # Extract embeddings
        embeddings = np.array([chunk.embedding for chunk in chunks])
        
        # Normalize for cosine similarity
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        
        # Create FAISS index
        self.faiss_index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        self.faiss_index.add(embeddings)
        
        # Create mapping
        self.chunk_id_to_idx = {chunk.chunk_id: i for i, chunk in enumerate(chunks)}
        self.idx_to_chunk_id = {i: chunk.chunk_id for i, chunk in enumerate(chunks)}
        
        self.logger.info(f"FAISS index built with {len(chunks)} vectors")
    
    def search_similar_chunks(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Search for similar chunks using FAISS"""
        if self.faiss_index is None:
            raise ValueError("FAISS index not built. Call build_faiss_index first.")
        
        # Generate query embedding
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        query_embedding = query_embedding / np.linalg.norm(query_embedding)
        
        # Search
        similarities, indices = self.faiss_index.search(query_embedding, top_k)
        
        # Convert to chunk IDs with scores
        results = []
        for sim, idx in zip(similarities[0], indices[0]):
            if idx != -1:  # Valid index
                chunk_id = self.idx_to_chunk_id[idx]
                results.append((chunk_id, float(sim)))
        
        return results
    
    def fine_tune_model(self, training_examples: List[TrainingExample], 
                       output_path: str = "models/fine_tuned_retriever"):
        """Fine-tune the sentence transformer model"""
        self.logger.info(f"Fine-tuning model with {len(training_examples)} examples...")
        
        # Convert to InputExamples
        input_examples = []
        
        for example in training_examples:
            # Create positive pairs
            for pos_chunk_id in example.positive_chunks:
                input_examples.append(InputExample(
                    texts=[example.query, pos_chunk_id], 
                    label=1.0
                ))
            
            # Create negative pairs
            for neg_chunk_id in example.negative_chunks:
                input_examples.append(InputExample(
                    texts=[example.query, neg_chunk_id], 
                    label=0.0
                ))
        
        # Create DataLoader
        train_dataloader = DataLoader(input_examples, shuffle=True, batch_size=16)
        
        # Define loss function
        train_loss = losses.CosineSimilarityLoss(self.model)
        
        # Fine-tune
        self.model.fit(
            train_objectives=[(train_dataloader, train_loss)],
            epochs=3,
            warmup_steps=100,
            output_path=output_path
        )
        
        self.logger.info(f"Model fine-tuned and saved to {output_path}")
    
    def save_index(self, index_path: str, chunks: List[DocumentChunk]):
        """Save FAISS index and chunk data"""
        index_dir = Path(index_path)
        index_dir.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.faiss_index, str(index_dir / "vector.index"))
        
        # Save chunk metadata
        chunks_data = []
        for chunk in chunks:
            chunk_dict = asdict(chunk)
            # Convert numpy array to list for JSON serialization
            if chunk_dict['embedding'] is not None:
                chunk_dict['embedding'] = chunk_dict['embedding'].tolist()
            chunk_dict['created_at'] = chunk_dict['created_at'].isoformat()
            chunks_data.append(chunk_dict)
        
        with open(index_dir / "chunks.json", 'w') as f:
            json.dump(chunks_data, f, indent=2)
        
        # Save mappings
        with open(index_dir / "mappings.pkl", 'wb') as f:
            pickle.dump({
                'chunk_id_to_idx': self.chunk_id_to_idx,
                'idx_to_chunk_id': self.idx_to_chunk_id
            }, f)
        
        self.logger.info(f"Index and data saved to {index_path}")
    
    def load_index(self, index_path: str):
        """Load FAISS index and chunk data"""
        index_dir = Path(index_path)
        
        # Load FAISS index
        self.faiss_index = faiss.read_index(str(index_dir / "vector.index"))
        
        # Load mappings
        with open(index_dir / "mappings.pkl", 'rb') as f:
            mappings = pickle.load(f)
            self.chunk_id_to_idx = mappings['chunk_id_to_idx']
            self.idx_to_chunk_id = mappings['idx_to_chunk_id']
        
        self.logger.info(f"Index loaded from {index_path}")


class KnowledgeBaseTrainer:
    """Main class for training the knowledge base"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.processor = DocumentProcessor(
            chunk_size=self.config.get('chunk_size', 512),
            chunk_overlap=self.config.get('chunk_overlap', 50)
        )
        self.trainer = EmbeddingTrainer(
            model_name=self.config.get('embedding_model', 'all-MiniLM-L6-v2')
        )
        self.logger = logging.getLogger(__name__)
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load training configuration"""
        default_config = {
            'chunk_size': 512,
            'chunk_overlap': 50,
            'embedding_model': 'all-MiniLM-L6-v2',
            'output_dir': 'knowledge_base',
            'fine_tune': False
        }
        
        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                config = json.load(f)
                default_config.update(config)
        
        return default_config
    
    async def train_from_documents(self, document_dir: str, 
                                 training_examples: Optional[List[TrainingExample]] = None):
        """Complete training pipeline from documents"""
        document_path = Path(document_dir)
        
        if not document_path.exists():
            raise ValueError(f"Document directory does not exist: {document_dir}")
        
        # Find all supported documents
        supported_extensions = ['.pdf', '.docx', '.doc', '.txt', '.md', '.xlsx', '.csv', '.html', '.pptx']
        document_files = []
        
        for ext in supported_extensions:
            document_files.extend(document_path.rglob(f"*{ext}"))
        
        if not document_files:
            raise ValueError(f"No supported documents found in {document_dir}")
        
        self.logger.info(f"Found {len(document_files)} documents to process")
        
        # Step 1: Process documents into chunks
        chunks = await self.processor.process_documents(document_files)
        self.logger.info(f"Created {len(chunks)} total chunks")
        
        # Step 2: Generate embeddings
        chunks = self.trainer.generate_embeddings(chunks)
        
        # Step 3: Build FAISS index
        self.trainer.build_faiss_index(chunks)
        
        # Step 4: Fine-tune model (optional)
        if self.config.get('fine_tune', False) and training_examples:
            self.trainer.fine_tune_model(
                training_examples,
                output_path=f"{self.config['output_dir']}/fine_tuned_model"
            )
        
        # Step 5: Save everything
        output_dir = self.config['output_dir']
        self.trainer.save_index(f"{output_dir}/index", chunks)
        
        # Save configuration
        with open(f"{output_dir}/config.json", 'w') as f:
            json.dump(self.config, f, indent=2)
        
        self.logger.info(f"Knowledge base training completed. Output saved to {output_dir}")
        
        return {
            'total_chunks': len(chunks),
            'total_documents': len(document_files),
            'output_directory': output_dir,
            'index_path': f"{output_dir}/index",
            'model_path': f"{output_dir}/fine_tuned_model" if self.config.get('fine_tune') else None
        }


# Example usage functions
async def example_training():
    """Example of how to train the knowledge base"""
    
    # Initialize trainer
    trainer = KnowledgeBaseTrainer()
    
    # Create some training examples (optional, for fine-tuning)
    training_examples = [
        TrainingExample(
            query="What is our remote work policy?",
            positive_chunks=["chunk_id_1", "chunk_id_2"],  # IDs of relevant chunks
            negative_chunks=["chunk_id_3", "chunk_id_4"]   # IDs of irrelevant chunks
        ),
        TrainingExample(
            query="How do I submit expenses?",
            positive_chunks=["chunk_id_5", "chunk_id_6"],
            negative_chunks=["chunk_id_7", "chunk_id_8"]
        )
    ]
    
    # Train from documents
    result = await trainer.train_from_documents(
        document_dir="documents/",
        training_examples=training_examples
    )
    
    print(f"Training completed: {result}")


if __name__ == "__main__":
    asyncio.run(example_training())
