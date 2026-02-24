"""
QA Synthesizer Agent

Hierarchical summarization over passages with deduplication and conflict resolution.
Generates coherent answers from multiple source passages.
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging
from datetime import datetime


class IntentType(Enum):
    """Classification of user intent for synthesis"""
    LOOKUP = "lookup"
    COMPARE = "compare"
    PROCEDURE = "procedure"
    POLICY = "policy"
    HOW_TO = "how_to"
    DECISION_SUPPORT = "decision_support"


@dataclass
class SynthesisResult:
    """Result from synthesis operation"""
    text: str
    citations: List[str]
    sources: List[str]
    confidence: float
    conflicts: List[Dict[str, Any]]
    gaps: List[str]


@dataclass
class ConflictAnalysis:
    """Analysis of conflicts between sources"""
    conflicting_claims: List[Tuple[str, str, List[str]]]  # (claim1, claim2, sources)
    resolution_strategy: str
    authoritative_source: Optional[str]
    confidence_impact: float


class QASynthesizer:
    """
    Hierarchical summarization and answer synthesis from multiple passages
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Synthesis configuration
        self.config = {
            "max_words": 180,
            "min_confidence": 0.6,
            "citation_style": "[{title} – {location}]",
            "enable_conflict_detection": True,
            "prefer_authoritative": True,
            "dedup_similarity_threshold": 0.85
        }
        
        # Authority hierarchy for conflict resolution
        self.source_authority = {
            "/policies/": 10,
            "/sop/": 9,
            "/procedures/": 8,
            "/guidelines/": 7,
            "/docs/": 6,
            "/sharepoint/": 5,
            "/wiki/": 3,
            "/draft/": 1
        }
    
    async def synthesize(self, query: str, passages: List[Dict[str, Any]], 
                        intent_type: IntentType, max_words: int = None) -> Dict[str, Any]:
        """
        Synthesize answer from passages based on intent type
        
        Args:
            query: Original user query
            passages: List of relevant passages
            intent_type: Type of user intent
            max_words: Maximum words in response
        
        Returns:
            Synthesized answer with citations and metadata
        """
        
        if not passages:
            return self._empty_result()
        
        max_words = max_words or self.config["max_words"]
        
        self.logger.info(f"Synthesizing answer for {intent_type.value} query with {len(passages)} passages")
        
        # Step 1: Deduplicate similar content
        deduplicated_passages = self._deduplicate_passages(passages)
        
        # Step 2: Detect conflicts
        conflicts = self._detect_conflicts(deduplicated_passages) if self.config["enable_conflict_detection"] else []
        
        # Step 3: Resolve conflicts and rank sources
        ranked_passages = self._rank_sources_by_authority(deduplicated_passages, conflicts)
        
        # Step 4: Generate answer based on intent type
        if intent_type == IntentType.COMPARE:
            synthesis = await self._synthesize_comparison(query, ranked_passages, max_words)
        elif intent_type == IntentType.PROCEDURE:
            synthesis = await self._synthesize_procedure(query, ranked_passages, max_words)
        elif intent_type == IntentType.POLICY:
            synthesis = await self._synthesize_policy(query, ranked_passages, max_words)
        elif intent_type == IntentType.HOW_TO:
            synthesis = await self._synthesize_how_to(query, ranked_passages, max_words)
        elif intent_type == IntentType.DECISION_SUPPORT:
            synthesis = await self._synthesize_decision_support(query, ranked_passages, max_words)
        else:  # LOOKUP
            synthesis = await self._synthesize_lookup(query, ranked_passages, max_words)
        
        # Step 5: Generate citations
        citations = self._generate_citations(ranked_passages)
        
        # Step 6: Calculate confidence
        confidence = self._calculate_confidence(synthesis.text, ranked_passages, conflicts)
        
        return {
            "text": synthesis.text,
            "citations": citations,
            "sources": [p.get('source', '') for p in ranked_passages],
            "confidence": confidence,
            "conflicts": conflicts,
            "gaps": synthesis.gaps if hasattr(synthesis, 'gaps') else []
        }
    
    def _deduplicate_passages(self, passages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate or highly similar passages"""
        if len(passages) <= 1:
            return passages
        
        unique_passages = []
        seen_content = []
        
        for passage in passages:
            content = passage.get('content', '').lower()
            
            # Check for similarity with existing content
            is_duplicate = False
            for existing_content in seen_content:
                similarity = self._calculate_similarity(content, existing_content)
                if similarity > self.config["dedup_similarity_threshold"]:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_passages.append(passage)
                seen_content.append(content)
        
        self.logger.info(f"Deduplicated from {len(passages)} to {len(unique_passages)} passages")
        return unique_passages
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts (simple implementation)"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def _detect_conflicts(self, passages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect conflicts between passages"""
        conflicts = []
        
        # Simple conflict detection based on contradictory statements
        # This is a simplified implementation - real systems would use more sophisticated methods
        
        for i, passage1 in enumerate(passages):
            for j, passage2 in enumerate(passages[i+1:], i+1):
                content1 = passage1.get('content', '').lower()
                content2 = passage2.get('content', '').lower()
                
                # Look for contradictory patterns
                contradictions = self._find_contradictions(content1, content2)
                
                if contradictions:
                    conflicts.append({
                        'passage1': passage1,
                        'passage2': passage2,
                        'contradictions': contradictions,
                        'severity': self._assess_conflict_severity(contradictions)
                    })
        
        return conflicts
    
    def _find_contradictions(self, content1: str, content2: str) -> List[str]:
        """Find potential contradictions between two pieces of content"""
        contradictions = []
        
        # Define contradiction patterns
        contradiction_patterns = [
            (['is', 'allowed', 'permitted'], ['not allowed', 'prohibited', 'forbidden']),
            (['required', 'mandatory', 'must'], ['optional', 'not required', 'may']),
            (['always', 'all'], ['never', 'none']),
            (['increase', 'more', 'higher'], ['decrease', 'less', 'lower']),
        ]
        
        for positive_terms, negative_terms in contradiction_patterns:
            has_positive = any(term in content1 for term in positive_terms)
            has_negative = any(term in content2 for term in negative_terms)
            
            if has_positive and has_negative:
                contradictions.append(f"Contradiction between positive ({positive_terms[0]}) and negative ({negative_terms[0]}) statements")
        
        return contradictions
    
    def _assess_conflict_severity(self, contradictions: List[str]) -> str:
        """Assess the severity of conflicts"""
        if len(contradictions) > 2:
            return "high"
        elif len(contradictions) > 1:
            return "medium"
        elif len(contradictions) > 0:
            return "low"
        else:
            return "none"
    
    def _rank_sources_by_authority(self, passages: List[Dict[str, Any]], 
                                  conflicts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank sources by authority and handle conflicts"""
        
        # Assign authority scores
        for passage in passages:
            source = passage.get('source', '')
            authority_score = 0
            
            for path_prefix, score in self.source_authority.items():
                if path_prefix in source:
                    authority_score = max(authority_score, score)
            
            passage['authority_score'] = authority_score
        
        # Sort by authority and then by rerank score
        ranked_passages = sorted(passages, key=lambda x: (
            x.get('authority_score', 0),
            x.get('rerank_score', x.get('score', 0))
        ), reverse=True)
        
        return ranked_passages
    
    async def _synthesize_lookup(self, query: str, passages: List[Dict[str, Any]], 
                               max_words: int) -> SynthesisResult:
        """Synthesize answer for lookup queries"""
        
        # Extract key information from top passages
        key_info = []
        for passage in passages[:3]:  # Use top 3 passages
            content = passage.get('content', '')
            # Extract relevant sentences (simplified)
            sentences = content.split('.')
            relevant_sentences = [s.strip() for s in sentences if any(term in s.lower() for term in query.lower().split())]
            key_info.extend(relevant_sentences[:2])  # Max 2 sentences per passage
        
        # Combine information
        answer = '. '.join(key_info[:max_words//15])  # Rough word count estimate
        
        return SynthesisResult(
            text=answer,
            citations=[],
            sources=[],
            confidence=0.8,
            conflicts=[],
            gaps=[]
        )
    
    async def _synthesize_comparison(self, query: str, passages: List[Dict[str, Any]], 
                                   max_words: int) -> SynthesisResult:
        """Synthesize comparison answer"""
        
        answer_parts = []
        
        # Group passages by topic/aspect
        grouped_passages = self._group_passages_for_comparison(passages)
        
        for aspect, aspect_passages in grouped_passages.items():
            if len(aspect_passages) > 1:
                comparison = f"Regarding {aspect}: "
                for i, passage in enumerate(aspect_passages[:2]):
                    source_name = passage.get('title', f"Source {i+1}")
                    key_point = self._extract_key_point(passage.get('content', ''))
                    comparison += f"{source_name} indicates {key_point}. "
                answer_parts.append(comparison.strip())
        
        answer = ' '.join(answer_parts)
        
        return SynthesisResult(
            text=answer,
            citations=[],
            sources=[],
            confidence=0.75,
            conflicts=[],
            gaps=[]
        )
    
    async def _synthesize_procedure(self, query: str, passages: List[Dict[str, Any]], 
                                  max_words: int) -> SynthesisResult:
        """Synthesize procedural answer"""
        
        # Extract steps from passages
        all_steps = []
        for passage in passages:
            content = passage.get('content', '')
            steps = self._extract_steps(content)
            all_steps.extend(steps)
        
        # Deduplicate and order steps
        unique_steps = []
        for step in all_steps:
            if step not in unique_steps:
                unique_steps.append(step)
        
        # Format as numbered list
        if unique_steps:
            answer = "The procedure involves the following steps: "
            for i, step in enumerate(unique_steps[:5], 1):  # Max 5 steps
                answer += f"{i}. {step}. "
        else:
            answer = "The specific procedure steps were not clearly defined in the available sources."
        
        return SynthesisResult(
            text=answer,
            citations=[],
            sources=[],
            confidence=0.8,
            conflicts=[],
            gaps=[]
        )
    
    async def _synthesize_policy(self, query: str, passages: List[Dict[str, Any]], 
                               max_words: int) -> SynthesisResult:
        """Synthesize policy answer"""
        
        # Focus on authoritative sources for policies
        policy_sources = [p for p in passages if 'policy' in p.get('source', '').lower() or 'sop' in p.get('source', '').lower()]
        
        if policy_sources:
            # Use the most authoritative source
            primary_source = policy_sources[0]
            content = primary_source.get('content', '')
            
            # Extract policy statement
            policy_statement = self._extract_policy_statement(content, query)
            answer = f"According to the current policy: {policy_statement}"
        else:
            answer = "No specific policy information was found in the authoritative sources."
        
        return SynthesisResult(
            text=answer,
            citations=[],
            sources=[],
            confidence=0.85,
            conflicts=[],
            gaps=[]
        )
    
    async def _synthesize_how_to(self, query: str, passages: List[Dict[str, Any]], 
                               max_words: int) -> SynthesisResult:
        """Synthesize how-to answer"""
        
        # Similar to procedure but more instructional
        instructions = []
        for passage in passages:
            content = passage.get('content', '')
            passage_instructions = self._extract_instructions(content)
            instructions.extend(passage_instructions)
        
        if instructions:
            answer = f"To {query.lower().replace('how to ', '')}: "
            for instruction in instructions[:3]:  # Max 3 instructions
                answer += f"{instruction}. "
        else:
            answer = "Specific instructions were not found in the available sources."
        
        return SynthesisResult(
            text=answer,
            citations=[],
            sources=[],
            confidence=0.75,
            conflicts=[],
            gaps=[]
        )
    
    async def _synthesize_decision_support(self, query: str, passages: List[Dict[str, Any]], 
                                         max_words: int) -> SynthesisResult:
        """Synthesize decision support answer"""
        
        # Extract recommendations and considerations
        recommendations = []
        considerations = []
        
        for passage in passages:
            content = passage.get('content', '')
            recommendations.extend(self._extract_recommendations(content))
            considerations.extend(self._extract_considerations(content))
        
        answer_parts = []
        
        if recommendations:
            answer_parts.append(f"Recommendations: {'. '.join(recommendations[:2])}")
        
        if considerations:
            answer_parts.append(f"Key considerations: {'. '.join(considerations[:2])}")
        
        if not answer_parts:
            answer = "Insufficient information for decision support was found in the sources."
        else:
            answer = '. '.join(answer_parts) + "."
        
        return SynthesisResult(
            text=answer,
            citations=[],
            sources=[],
            confidence=0.7,
            conflicts=[],
            gaps=[]
        )
    
    # Helper methods for content extraction
    
    def _group_passages_for_comparison(self, passages: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group passages by aspect for comparison"""
        # Simplified grouping - in practice would use more sophisticated topic modeling
        grouped = {"general": passages}
        return grouped
    
    def _extract_key_point(self, content: str) -> str:
        """Extract key point from content"""
        sentences = content.split('.')
        return sentences[0].strip() if sentences else content[:100]
    
    def _extract_steps(self, content: str) -> List[str]:
        """Extract procedural steps from content"""
        steps = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            # Look for numbered steps or bullet points
            if any(line.startswith(prefix) for prefix in ['1.', '2.', '3.', '•', '-', 'Step']):
                # Clean up the step
                step = line
                for prefix in ['1.', '2.', '3.', '•', '-', 'Step 1:', 'Step 2:', 'Step 3:']:
                    step = step.replace(prefix, '').strip()
                if step:
                    steps.append(step)
        
        return steps
    
    def _extract_policy_statement(self, content: str, query: str) -> str:
        """Extract relevant policy statement"""
        sentences = content.split('.')
        query_terms = query.lower().split()
        
        # Find sentences that contain query terms
        relevant_sentences = []
        for sentence in sentences:
            if any(term in sentence.lower() for term in query_terms):
                relevant_sentences.append(sentence.strip())
        
        if relevant_sentences:
            return relevant_sentences[0]
        else:
            return content[:200] + "..." if len(content) > 200 else content
    
    def _extract_instructions(self, content: str) -> List[str]:
        """Extract instructions from content"""
        # Similar to steps but looking for imperative mood
        instructions = []
        sentences = content.split('.')
        
        instruction_starters = ['to ', 'first ', 'then ', 'next ', 'finally ', 'ensure ', 'make sure ', 'verify ']
        
        for sentence in sentences:
            sentence = sentence.strip()
            if any(sentence.lower().startswith(starter) for starter in instruction_starters):
                instructions.append(sentence)
        
        return instructions
    
    def _extract_recommendations(self, content: str) -> List[str]:
        """Extract recommendations from content"""
        recommendations = []
        sentences = content.split('.')
        
        recommendation_keywords = ['recommend', 'suggest', 'advise', 'should', 'best practice']
        
        for sentence in sentences:
            sentence = sentence.strip()
            if any(keyword in sentence.lower() for keyword in recommendation_keywords):
                recommendations.append(sentence)
        
        return recommendations
    
    def _extract_considerations(self, content: str) -> List[str]:
        """Extract considerations from content"""
        considerations = []
        sentences = content.split('.')
        
        consideration_keywords = ['consider', 'important', 'note that', 'bear in mind', 'take into account']
        
        for sentence in sentences:
            sentence = sentence.strip()
            if any(keyword in sentence.lower() for keyword in consideration_keywords):
                considerations.append(sentence)
        
        return considerations
    
    def _generate_citations(self, passages: List[Dict[str, Any]]) -> List[str]:
        """Generate formatted citations"""
        citations = []
        
        for passage in passages:
            title = passage.get('title', 'Document')
            source = passage.get('source', '')
            
            # Extract page/section info if available
            location = "content"  # Default location
            if 'page' in passage:
                location = f"page {passage['page']}"
            elif 'section' in passage:
                location = passage['section']
            
            citation = self.config["citation_style"].format(
                title=title,
                location=location
            )
            citations.append(citation)
        
        return list(set(citations))  # Remove duplicates
    
    def _calculate_confidence(self, answer: str, passages: List[Dict[str, Any]], 
                            conflicts: List[Dict[str, Any]]) -> float:
        """Calculate confidence score for the synthesized answer"""
        
        base_confidence = 0.8
        
        # Reduce confidence for conflicts
        if conflicts:
            high_severity_conflicts = [c for c in conflicts if c.get('severity') == 'high']
            confidence_reduction = len(high_severity_conflicts) * 0.2 + len(conflicts) * 0.1
            base_confidence -= min(confidence_reduction, 0.5)
        
        # Adjust for source quality
        if passages:
            avg_authority = sum(p.get('authority_score', 0) for p in passages) / len(passages)
            authority_boost = (avg_authority / 10) * 0.1  # Max 0.1 boost
            base_confidence += authority_boost
        
        # Adjust for answer completeness
        if len(answer.split()) < 20:  # Very short answers get reduced confidence
            base_confidence -= 0.1
        
        return max(0.0, min(1.0, base_confidence))
    
    def _empty_result(self) -> Dict[str, Any]:
        """Return empty result when no passages available"""
        return {
            "text": "No information found in the approved sources.",
            "citations": [],
            "sources": [],
            "confidence": 0.0,
            "conflicts": [],
            "gaps": ["No source passages available"]
        }


# Example usage
async def example_usage():
    """Example of how to use the QASynthesizer"""
    synthesizer = QASynthesizer()
    
    # Mock passages
    passages = [
        {
            'content': 'Employees are entitled to 15 days of annual vacation leave per year.',
            'title': 'HR Policy Manual',
            'source': '/policies/hr/vacation.pdf',
            'authority_score': 10,
            'rerank_score': 0.9
        },
        {
            'content': 'Vacation requests must be submitted 30 days in advance.',
            'title': 'Leave Procedures',
            'source': '/procedures/leave.docx',
            'authority_score': 8,
            'rerank_score': 0.8
        }
    ]
    
    # Synthesize answer
    result = await synthesizer.synthesize(
        query="vacation policy entitlement",
        passages=passages,
        intent_type=IntentType.POLICY
    )
    
    print(f"Synthesized answer: {result['text']}")
    print(f"Confidence: {result['confidence']:.3f}")
    print(f"Citations: {result['citations']}")


if __name__ == "__main__":
    asyncio.run(example_usage())
