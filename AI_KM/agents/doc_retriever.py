"""
Document Retriever Agent

Implements hybrid lexical+vector search over approved enterprise corpora
with support for filters and enterprise context.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from abc import ABC, abstractmethod
import asyncio
import logging


@dataclass
class SearchFilter:
    """Filters for document search"""
    repo: Optional[str] = None
    path: Optional[str] = None
    author: Optional[str] = None
    date_range: Optional[tuple] = None
    language: Optional[str] = None
    doc_type: Optional[str] = None
    version: Optional[str] = None


@dataclass
class DocumentChunk:
    """Represents a document chunk with metadata"""
    content: str
    title: str
    source: str
    path: str
    author: str
    created_date: str
    doc_type: str
    version: str
    confidence_score: float
    chunk_id: str


class SearchProvider(ABC):
    """Abstract base class for search providers"""
    
    @abstractmethod
    async def search(self, query: str, filters: SearchFilter, limit: int) -> List[DocumentChunk]:
        pass


class VectorSearchProvider(SearchProvider):
    """Vector-based semantic search provider"""
    
    def __init__(self, embedding_model: str = "text-embedding-ada-002"):
        self.embedding_model = embedding_model
        self.logger = logging.getLogger(__name__)
    
    async def search(self, query: str, filters: SearchFilter, limit: int) -> List[DocumentChunk]:
        """Perform vector search"""
        self.logger.info(f"Performing vector search for: {query[:100]}...")
        
        # Simulate vector search - replace with actual implementation
        await asyncio.sleep(0.1)  # Simulate API call
        
        # Mock results - replace with actual vector search
        mock_results = [
            DocumentChunk(
                content=f"Relevant content for query: {query}",
                title="Enterprise Knowledge Document",
                source="/enterprise/docs/knowledge.pdf",
                path="/docs/knowledge.pdf",
                author="Knowledge Team",
                created_date="2024-01-15",
                doc_type="PDF",
                version="v2.1",
                confidence_score=0.85,
                chunk_id="chunk_001"
            )
        ]
        
        return mock_results[:limit]


class LexicalSearchProvider(SearchProvider):
    """Traditional keyword-based search provider"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def search(self, query: str, filters: SearchFilter, limit: int) -> List[DocumentChunk]:
        """Perform lexical search"""
        self.logger.info(f"Performing lexical search for: {query[:100]}...")
        
        # Simulate lexical search - replace with actual implementation
        await asyncio.sleep(0.05)  # Simulate search
        
        # Mock results - replace with actual lexical search
        mock_results = [
            DocumentChunk(
                content=f"Keyword-matched content: {query}",
                title="Standard Operating Procedure",
                source="/enterprise/sop/procedure.docx",
                path="/sop/procedure.docx",
                author="Operations Team",
                created_date="2024-01-20",
                doc_type="DOCX",
                version="v1.3",
                confidence_score=0.78,
                chunk_id="chunk_002"
            )
        ]
        
        return mock_results[:limit]


class DocRetriever:
    """
    Hybrid lexical+vector search over approved enterprise corpora
    Supports trained knowledge bases and real-time document indexing.
    """
    
    def __init__(self, knowledge_base_path: Optional[str] = None):
        self.vector_provider = VectorSearchProvider()
        self.lexical_provider = LexicalSearchProvider()
        self.logger = logging.getLogger(__name__)
        
        # Load trained knowledge base if available
        self.knowledge_base_path = knowledge_base_path
        self.trained_index = None
        self.chunk_metadata = {}
        
        if knowledge_base_path and self._validate_knowledge_base(knowledge_base_path):
            self._load_trained_knowledge_base(knowledge_base_path)
        
        # Enterprise-approved repositories
        self.approved_repos = [
            "/enterprise/sharepoint",
            "/enterprise/docs", 
            "/enterprise/sop",
            "/enterprise/policies",
            "/enterprise/procedures"
        ]
    
    def _validate_knowledge_base(self, kb_path: str) -> bool:
        """Validate knowledge base path exists and contains required files"""
        from pathlib import Path
        
        kb_dir = Path(kb_path)
        required_files = ['vector.index', 'chunks.json', 'mappings.pkl']
        
        if not kb_dir.exists():
            self.logger.warning(f"Knowledge base directory not found: {kb_path}")
            return False
        
        for file_name in required_files:
            if not (kb_dir / file_name).exists():
                self.logger.warning(f"Required knowledge base file missing: {file_name}")
                return False
        
        return True
    
    def _load_trained_knowledge_base(self, kb_path: str):
        """Load pre-trained knowledge base index"""
        try:
            import json
            from pathlib import Path
            
            # Load chunk metadata
            chunks_file = Path(kb_path) / "chunks.json"
            with open(chunks_file, 'r') as f:
                chunks_data = json.load(f)
                self.chunk_metadata = {
                    chunk['chunk_id']: chunk for chunk in chunks_data
                }
            
            self.logger.info(f"Loaded trained knowledge base from {kb_path}")
            self.logger.info(f"Available chunks: {len(self.chunk_metadata)}")
            
            # Initialize trained index for similarity search
            self._init_trained_search()
            
        except Exception as e:
            self.logger.error(f"Failed to load knowledge base from {kb_path}: {e}")
            self.trained_index = None
    
    def _init_trained_search(self):
        """Initialize similarity search with trained embeddings"""
        try:
            from training.document_trainer import EmbeddingTrainer
            
            self.trained_index = EmbeddingTrainer()
            self.trained_index.load_index(self.knowledge_base_path)
            
            self.logger.info("Trained similarity search initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize trained search: {e}")
            self.trained_index = None
    
    async def search(self, query: str, min_candidates: int = 6, 
                    context: Optional[Dict[str, Any]] = None,
                    filters: Optional[SearchFilter] = None) -> List[Dict[str, Any]]:
        """
        Perform hybrid search across approved sources
        
        Args:
            query: Search query
            min_candidates: Minimum number of candidates to retrieve
            context: Additional context (user role, department, etc.)
            filters: Search filters
        
        Returns:
            List of candidate documents with metadata
        """
        
        if filters is None:
            filters = SearchFilter()
        
        # Apply enterprise context filters
        if context:
            filters = self._apply_enterprise_context(filters, context)
        
        # Validate against approved repositories
        if filters.repo and not self._is_approved_repo(filters.repo):
            self.logger.warning(f"Requested repo not in approved list: {filters.repo}")
            filters.repo = None
        
        # First try trained knowledge base if available
        trained_results = []
        if self.trained_index and self.chunk_metadata:
            trained_results = await self._search_trained_knowledge_base(query, min_candidates)
            
            # If we have good results from trained KB, use them
            if trained_results and len(trained_results) >= min_candidates:
                self.logger.info(f"Using trained knowledge base results: {len(trained_results)}")
                return self._format_trained_results(trained_results)
        
        # Fallback to traditional search providers
        vector_task = self.vector_provider.search(query, filters, min_candidates)
        lexical_task = self.lexical_provider.search(query, filters, min_candidates)
        
        vector_results, lexical_results = await asyncio.gather(vector_task, lexical_task)
        
        # Merge traditional results with trained results
        all_results = trained_results + list(vector_results) + list(lexical_results)
        merged_results = self._merge_results(all_results)
        
        # Convert to expected format
        candidates = []
        for result in merged_results[:min_candidates]:
            if hasattr(result, 'content'):
                # Traditional result format
                candidates.append({
                    'content': result.content,
                    'title': result.title,
                    'source': result.source,
                    'score': result.confidence_score,
                    'metadata': {
                        'path': result.path,
                        'author': result.author,
                        'created_date': result.created_date,
                        'doc_type': result.doc_type,
                        'chunk_id': result.chunk_id
                    }
                })
            else:
                # Trained result format (already properly formatted)
                candidates.append(result)
        
        return candidates
    
    async def _search_trained_knowledge_base(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Search using trained knowledge base"""
        try:
            if not self.trained_index:
                return []
            
            # Get similar chunks
            similar_chunks = self.trained_index.search_similar_chunks(query, top_k)
            
            results = []
            for chunk_id, similarity_score in similar_chunks:
                if chunk_id in self.chunk_metadata:
                    chunk_data = self.chunk_metadata[chunk_id]
                    result = {
                        'content': chunk_data['content'],
                        'title': chunk_data['title'],
                        'source': chunk_data['source_path'],
                        'score': similarity_score,
                        'metadata': {
                            'chunk_id': chunk_id,
                            'chunk_index': chunk_data.get('chunk_index', 0),
                            'total_chunks': chunk_data.get('total_chunks', 1),
                            'created_date': chunk_data.get('created_at'),
                            'doc_type': chunk_data.get('metadata', {}).get('document_type'),
                            'author': chunk_data.get('metadata', {}).get('author'),
                            'page_number': chunk_data.get('page_number'),
                            'section': chunk_data.get('section')
                        }
                    }
                    results.append(result)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error searching trained knowledge base: {e}")
            return []
    
    def _format_trained_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format trained results to match expected output"""
        return results
    
    def _merge_results(self, all_results: List[Any]) -> List[Any]:
        """Merge and deduplicate results from different sources"""
        # Simple deduplication by content similarity
        unique_results = []
        seen_content = set()
        
        for result in all_results:
            content = result.get('content', '') if isinstance(result, dict) else getattr(result, 'content', '')
            content_hash = hash(content[:100])  # Use first 100 chars for dedup
            
            if content_hash not in seen_content:
                seen_content.add(content_hash)
                unique_results.append(result)
        
        # Sort by score/confidence
        def get_score(item):
            if isinstance(item, dict):
                return item.get('score', 0)
            return getattr(item, 'confidence_score', 0)
        
        unique_results.sort(key=get_score, reverse=True)
        return unique_results
    
    def _apply_enterprise_context(self, filters: SearchFilter, context: Dict[str, Any]) -> SearchFilter:
        """Apply enterprise context to search filters"""
        
        # Apply department-specific filtering
        if 'department' in context:
            dept = context['department'].lower()
            if dept in ['hr', 'human resources']:
                if not filters.path:
                    filters.path = '/hr/'
            elif dept in ['finance', 'accounting']:
                if not filters.path:
                    filters.path = '/finance/'
            elif dept in ['legal', 'compliance']:
                if not filters.path:
                    filters.path = '/legal/'
        
        # Apply role-based access
        if 'role' in context:
            role = context['role'].lower()
            if 'executive' not in role and 'manager' not in role:
                # Restrict to general access documents
                if not filters.doc_type:
                    filters.doc_type = 'general'
        
        return filters
    
    def _is_approved_repo(self, repo: str) -> bool:
        """Check if repository is in approved list"""
        return any(repo.startswith(approved) for approved in self.approved_repos)
    
    def _merge_results(self, vector_results: List[DocumentChunk], 
                      lexical_results: List[DocumentChunk]) -> List[DocumentChunk]:
        """Merge and deduplicate search results"""
        
        # Create a map to track seen documents
        seen_chunks = {}
        merged = []
        
        # Add vector results first (typically higher quality)
        for result in vector_results:
            if result.chunk_id not in seen_chunks:
                seen_chunks[result.chunk_id] = result
                merged.append(result)
        
        # Add lexical results, avoiding duplicates
        for result in lexical_results:
            if result.chunk_id not in seen_chunks:
                seen_chunks[result.chunk_id] = result
                merged.append(result)
        
        # Sort by confidence score
        merged.sort(key=lambda x: x.confidence_score, reverse=True)
        
        return merged
    
    async def get_document_metadata(self, doc_path: str) -> Optional[Dict[str, Any]]:
        """Retrieve metadata for a specific document"""
        # Implementation for getting document metadata
        pass
    
    async def validate_source_authority(self, source: str) -> bool:
        """Validate if source is authoritative"""
        # Check against approved repository list
        return self._is_approved_repo(source)


# Example usage
async def example_usage():
    """Example of how to use the DocRetriever"""
    retriever = DocRetriever()
    
    # Basic search
    results = await retriever.search("employee benefits policy", min_candidates=5)
    
    # Search with filters
    filters = SearchFilter(
        doc_type="PDF",
        date_range=("2024-01-01", "2024-12-31")
    )
    
    context = {
        "department": "HR",
        "role": "manager"
    }
    
    filtered_results = await retriever.search(
        "vacation policy",
        min_candidates=8,
        context=context,
        filters=filters
    )
    
    print(f"Found {len(filtered_results)} results")


if __name__ == "__main__":
    asyncio.run(example_usage())
