"""
Reranker Agent

Cross-encoder reranking service that returns top-k passages with scores.
Improves retrieval quality by understanding query-passage relationships.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import asyncio
import logging
import json


@dataclass
class RerankResult:
    """Result from reranking operation"""
    passage: Dict[str, Any]
    relevance_score: float
    rank: int
    explanation: Optional[str] = None


class CrossEncoderReranker:
    """Cross-encoder model for passage reranking"""
    
    def __init__(self, model_name: str = "ms-marco-MiniLM-L-12-v2"):
        self.model_name = model_name
        self.logger = logging.getLogger(__name__)
        
        # Initialize model (mock implementation)
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the cross-encoder model"""
        self.logger.info(f"Initializing cross-encoder model: {self.model_name}")
        # Mock model initialization
        self.model_loaded = True
    
    async def score_passages(self, query: str, passages: List[Dict[str, Any]]) -> List[float]:
        """Score passages against the query"""
        self.logger.info(f"Scoring {len(passages)} passages for query")
        
        # Simulate model inference
        await asyncio.sleep(0.1 * len(passages) / 10)  # Simulate processing time
        
        # Mock scoring logic - replace with actual model inference
        scores = []
        for i, passage in enumerate(passages):
            # Simple relevance scoring based on content overlap
            content = passage.get('content', '').lower()
            query_terms = query.lower().split()
            
            # Count query term matches
            term_matches = sum(1 for term in query_terms if term in content)
            base_score = min(term_matches / len(query_terms), 1.0)
            
            # Add some variation and existing score consideration
            existing_score = passage.get('score', 0.5)
            combined_score = (base_score * 0.7) + (existing_score * 0.3)
            
            # Add small random variation to break ties
            import random
            variation = (random.random() - 0.5) * 0.1
            final_score = max(0.0, min(1.0, combined_score + variation))
            
            scores.append(final_score)
        
        return scores


class Reranker:
    """
    Cross-encoder reranking service for improving retrieval quality
    """
    
    def __init__(self, model_name: str = "ms-marco-MiniLM-L-12-v2"):
        self.cross_encoder = CrossEncoderReranker(model_name)
        self.logger = logging.getLogger(__name__)
        
        # Reranking configuration
        self.config = {
            "score_threshold": 0.1,  # Minimum score to include
            "max_input_length": 512,  # Maximum input tokens
            "batch_size": 32,  # Batch size for processing
            "explain_scores": False  # Whether to provide explanations
        }
    
    async def rerank(self, query: str, passages: List[Dict[str, Any]], 
                    top_k: int = 5, explain: bool = False) -> List[Dict[str, Any]]:
        """
        Rerank passages based on query relevance
        
        Args:
            query: The search query
            passages: List of candidate passages
            top_k: Number of top passages to return
            explain: Whether to include ranking explanations
        
        Returns:
            List of reranked passages with scores
        """
        
        if not passages:
            return []
        
        self.logger.info(f"Reranking {len(passages)} passages, returning top {top_k}")
        
        # Preprocess passages
        processed_passages = self._preprocess_passages(passages)
        
        # Get relevance scores
        scores = await self.cross_encoder.score_passages(query, processed_passages)
        
        # Create rerank results
        rerank_results = []
        for i, (passage, score) in enumerate(zip(processed_passages, scores)):
            if score >= self.config["score_threshold"]:
                explanation = self._generate_explanation(query, passage, score) if explain else None
                
                rerank_results.append(RerankResult(
                    passage=passage,
                    relevance_score=score,
                    rank=i + 1,
                    explanation=explanation
                ))
        
        # Sort by relevance score (descending)
        rerank_results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        # Return top-k results in expected format
        top_results = []
        for i, result in enumerate(rerank_results[:top_k]):
            passage = result.passage.copy()
            passage['rerank_score'] = result.relevance_score
            passage['rerank_position'] = i + 1
            passage['original_rank'] = result.rank
            
            if result.explanation:
                passage['rerank_explanation'] = result.explanation
            
            top_results.append(passage)
        
        self.logger.info(f"Reranking complete. Top score: {top_results[0]['rerank_score']:.3f}" if top_results else "No results passed threshold")
        
        return top_results
    
    def _preprocess_passages(self, passages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Preprocess passages for reranking"""
        processed = []
        
        for passage in passages:
            # Truncate content if too long
            content = passage.get('content', '')
            if len(content.split()) > self.config["max_input_length"]:
                words = content.split()[:self.config["max_input_length"]]
                content = ' '.join(words) + '...'
            
            # Create processed passage
            processed_passage = passage.copy()
            processed_passage['content'] = content
            
            # Ensure required fields exist
            if 'score' not in processed_passage:
                processed_passage['score'] = 0.5  # Default score
            
            processed.append(processed_passage)
        
        return processed
    
    def _generate_explanation(self, query: str, passage: Dict[str, Any], score: float) -> str:
        """Generate explanation for ranking score"""
        content = passage.get('content', '')
        title = passage.get('title', 'Document')
        
        # Analyze relevance factors
        query_terms = set(query.lower().split())
        content_words = set(content.lower().split())
        title_words = set(title.lower().split())
        
        content_overlap = len(query_terms.intersection(content_words))
        title_overlap = len(query_terms.intersection(title_words))
        
        explanation_parts = []
        
        if title_overlap > 0:
            explanation_parts.append(f"Title matches {title_overlap} query terms")
        
        if content_overlap > 0:
            explanation_parts.append(f"Content matches {content_overlap} query terms")
        
        if score > 0.8:
            explanation_parts.append("High semantic similarity")
        elif score > 0.6:
            explanation_parts.append("Good semantic similarity")
        elif score > 0.4:
            explanation_parts.append("Moderate relevance")
        else:
            explanation_parts.append("Low relevance")
        
        # Add source authority factor
        source = passage.get('source', '')
        if '/policies/' in source or '/sop/' in source:
            explanation_parts.append("Authoritative source")
        
        return "; ".join(explanation_parts)
    
    async def batch_rerank(self, queries: List[str], passage_lists: List[List[Dict[str, Any]]], 
                          top_k: int = 5) -> List[List[Dict[str, Any]]]:
        """Rerank multiple query-passage pairs in batch"""
        self.logger.info(f"Batch reranking {len(queries)} queries")
        
        tasks = []
        for query, passages in zip(queries, passage_lists):
            task = self.rerank(query, passages, top_k)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results
    
    def get_reranking_stats(self, original_passages: List[Dict[str, Any]], 
                           reranked_passages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about the reranking operation"""
        if not original_passages or not reranked_passages:
            return {}
        
        # Calculate rank changes
        original_ids = [p.get('chunk_id') for p in original_passages]
        reranked_ids = [p.get('chunk_id') for p in reranked_passages]
        
        # Track position changes
        position_changes = []
        for i, chunk_id in enumerate(reranked_ids):
            if chunk_id in original_ids:
                original_pos = original_ids.index(chunk_id)
                position_change = original_pos - i
                position_changes.append(position_change)
        
        # Calculate score improvements
        score_improvements = []
        for reranked in reranked_passages:
            chunk_id = reranked.get('chunk_id')
            original = next((p for p in original_passages if p.get('chunk_id') == chunk_id), None)
            if original:
                original_score = original.get('score', 0)
                rerank_score = reranked.get('rerank_score', 0)
                improvement = rerank_score - original_score
                score_improvements.append(improvement)
        
        return {
            'total_reranked': len(reranked_passages),
            'avg_position_change': sum(position_changes) / len(position_changes) if position_changes else 0,
            'max_position_change': max(position_changes) if position_changes else 0,
            'avg_score_improvement': sum(score_improvements) / len(score_improvements) if score_improvements else 0,
            'passages_promoted': sum(1 for change in position_changes if change > 0),
            'passages_demoted': sum(1 for change in position_changes if change < 0)
        }


# Example usage
async def example_usage():
    """Example of how to use the Reranker"""
    reranker = Reranker()
    
    # Mock passages
    passages = [
        {
            'content': 'Employee vacation policy allows 15 days per year',
            'title': 'HR Policies',
            'chunk_id': 'chunk_001',
            'score': 0.7
        },
        {
            'content': 'Project management procedures for software development',
            'title': 'Development Guidelines',
            'chunk_id': 'chunk_002',
            'score': 0.6
        },
        {
            'content': 'Annual leave entitlement and vacation scheduling rules',
            'title': 'Leave Management',
            'chunk_id': 'chunk_003',
            'score': 0.5
        }
    ]
    
    # Rerank for vacation policy query
    query = "vacation policy entitlement"
    reranked = await reranker.rerank(query, passages, top_k=3, explain=True)
    
    print(f"Reranked {len(reranked)} passages:")
    for i, passage in enumerate(reranked):
        print(f"{i+1}. {passage['title']} (score: {passage['rerank_score']:.3f})")
        if 'rerank_explanation' in passage:
            print(f"   Explanation: {passage['rerank_explanation']}")
    
    # Get reranking statistics
    stats = reranker.get_reranking_stats(passages, reranked)
    print(f"\nReranking stats: {stats}")


if __name__ == "__main__":
    asyncio.run(example_usage())
