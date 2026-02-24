"""
Principal AI Engineer — Document Intelligence Orchestrator

This module implements the main orchestrator that coordinates specialist agents
to provide accurate, cited, and compliant responses from enterprise knowledge sources.
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import logging
from datetime import datetime

from agents.doc_retriever import DocRetriever
from agents.reranker import Reranker
from agents.qa_synthesizer import QASynthesizer
from agents.validator import Validator
from agents.compliance_guard import ComplianceGuard
from agents.citations import Citations


class IntentType(Enum):
    """Classification of user intent"""
    LOOKUP = "lookup"
    COMPARE = "compare"
    PROCEDURE = "procedure"
    POLICY = "policy"
    HOW_TO = "how_to"
    DECISION_SUPPORT = "decision_support"


@dataclass
class OrchestratorResponse:
    """Structured response from the orchestrator"""
    answer: str
    citations: List[str]
    confidence: float
    sources_used: List[str]
    notable_gaps: List[str]
    next_actions: List[str]
    intent_type: IntentType
    processing_time: float


@dataclass
class OrchestratorConfig:
    """Configuration for the orchestrator"""
    min_retrieval_candidates: int = 6
    top_passages: int = 5
    max_response_words: int = 180
    min_confidence_threshold: float = 0.7
    citation_format: str = "[{title} – {location}]"
    enable_compliance_check: bool = True


class DocumentIntelligenceOrchestrator:
    """
    Principal AI Engineer — Document Intelligence Orchestrator
    
    Coordinates specialist agents to provide grounded, cited, and compliant
    responses from enterprise knowledge sources.
    """
    
    def __init__(self, config: OrchestratorConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize specialist agents
        self.doc_retriever = DocRetriever()
        self.reranker = Reranker()
        self.qa_synthesizer = QASynthesizer()
        self.validator = Validator()
        self.compliance_guard = ComplianceGuard()
        self.citations = Citations()
        
        # Operating principles
        self.principles = {
            "grounding_first": True,
            "enterprise_context": True,
            "faithful_summarization": True,
            "verifiable_output": True,
            "safety_compliance": True
        }
    
    async def process_query(self, user_query: str, context: Dict[str, Any] = None) -> OrchestratorResponse:
        """
        Core procedure for processing user queries
        
        Args:
            user_query: The user's question or request
            context: Additional context (user role, department, etc.)
        
        Returns:
            OrchestratorResponse with answer, citations, and metadata
        """
        start_time = datetime.now()
        
        try:
            # Step 1: Interpretation
            intent_type = self._classify_intent(user_query)
            self.logger.info(f"Classified intent: {intent_type.value}")
            
            # Step 2: Plan (internal chain-of-thought)
            execution_plan = self._create_execution_plan(intent_type, user_query)
            self.logger.debug(f"Execution plan: {execution_plan}")
            
            # Step 3: Ground - Retrieve and rerank
            candidates = await self._retrieve_candidates(user_query, context)
            if len(candidates) < self.config.min_retrieval_candidates:
                return self._handle_insufficient_evidence(user_query)
            
            top_passages = await self._rerank_passages(user_query, candidates)
            
            # Step 4: Synthesize
            synthesized_answer = await self._synthesize_answer(
                user_query, top_passages, intent_type
            )
            
            # Step 5: Validate
            validation_result = await self._validate_response(
                synthesized_answer, top_passages
            )
            
            if validation_result.confidence < self.config.min_confidence_threshold:
                return self._handle_low_confidence(user_query, validation_result)
            
            # Step 6: Format response
            response = self._format_final_response(
                synthesized_answer, validation_result, intent_type, start_time
            )
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error processing query: {str(e)}")
            return self._handle_error(user_query, str(e))
    
    def _classify_intent(self, query: str) -> IntentType:
        """Classify user intent based on query patterns"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["compare", "versus", "vs", "difference"]):
            return IntentType.COMPARE
        elif "procedure for" in query_lower or "procedure to" in query_lower:
            return IntentType.PROCEDURE
        elif any(word in query_lower for word in ["how to", "steps", "process"]):
            return IntentType.HOW_TO
        elif any(word in query_lower for word in ["policy", "rule", "regulation", "compliance"]):
            return IntentType.POLICY
        elif any(word in query_lower for word in ["should i", "recommend", "decide", "choose"]):
            return IntentType.DECISION_SUPPORT
        elif any(word in query_lower for word in ["procedure", "workflow", "step-by-step"]):
            return IntentType.PROCEDURE
        else:
            return IntentType.LOOKUP
    
    def _create_execution_plan(self, intent_type: IntentType, query: str) -> Dict[str, Any]:
        """Create execution plan based on intent type"""
        base_plan = {
            "retrieve_candidates": True,
            "rerank_passages": True,
            "synthesize_answer": True,
            "validate_response": True,
            "check_compliance": self.config.enable_compliance_checking
        }
        
        # Customize plan based on intent
        if intent_type == IntentType.COMPARE:
            base_plan["comparison_analysis"] = True
            base_plan["conflict_resolution"] = True
        elif intent_type == IntentType.PROCEDURE:
            base_plan["step_validation"] = True
            base_plan["sequence_check"] = True
        elif intent_type == IntentType.POLICY:
            base_plan["authority_check"] = True
            base_plan["version_validation"] = True
        
        return base_plan
    
    async def _retrieve_candidates(self, query: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Retrieve candidate passages from approved sources"""
        return await self.doc_retriever.search(
            query=query,
            min_candidates=self.config.min_retrieval_candidates,
            context=context
        )
    
    async def _rerank_passages(self, query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rerank passages using cross-encoder"""
        return await self.reranker.rerank(
            query=query,
            passages=candidates,
            top_k=self.config.top_passages
        )
    
    async def _synthesize_answer(self, query: str, passages: List[Dict[str, Any]], intent_type: IntentType) -> Dict[str, Any]:
        """Synthesize answer from top passages"""
        return await self.qa_synthesizer.synthesize(
            query=query,
            passages=passages,
            intent_type=intent_type,
            max_words=self.config.max_response_words
        )
    
    async def _validate_response(self, answer: Dict[str, Any], passages: List[Dict[str, Any]]) -> Any:
        """Validate response for consistency and safety"""
        return await self.validator.validate(
            answer=answer,
            source_passages=passages,
            check_attribution=True,
            check_consistency=True
        )
    
    def _format_final_response(self, answer: Dict[str, Any], validation: Any, 
                             intent_type: IntentType, start_time: datetime) -> OrchestratorResponse:
        """Format the final response with all required components"""
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Generate next best actions based on intent
        next_actions = self._generate_next_actions(intent_type, answer)
        
        return OrchestratorResponse(
            answer=answer["text"],
            citations=answer["citations"],
            confidence=validation.confidence,
            sources_used=answer["sources"],
            notable_gaps=validation.gaps,
            next_actions=next_actions,
            intent_type=intent_type,
            processing_time=processing_time
        )
    
    def _generate_next_actions(self, intent_type: IntentType, answer: Dict[str, Any]) -> List[str]:
        """Generate context-appropriate next actions"""
        base_actions = [
            "Review cited sources for additional context",
            "Validate findings with subject matter experts"
        ]
        
        if intent_type == IntentType.DECISION_SUPPORT:
            base_actions.extend([
                "Consult with stakeholders before implementation",
                "Consider risk assessment requirements"
            ])
        elif intent_type == IntentType.PROCEDURE:
            base_actions.extend([
                "Verify current process version",
                "Check for recent updates or exceptions"
            ])
        elif intent_type == IntentType.POLICY:
            base_actions.extend([
                "Confirm policy effective date",
                "Review related compliance requirements"
            ])
        
        return base_actions[:4]  # Limit to 4 actions
    
    def _handle_insufficient_evidence(self, query: str) -> OrchestratorResponse:
        """Handle cases where retrieval fails"""
        return OrchestratorResponse(
            answer="I couldn't find sufficient evidence in the approved sources to answer your question.",
            citations=[],
            confidence=0.0,
            sources_used=[],
            notable_gaps=["Insufficient source coverage"],
            next_actions=[
                "Broaden search to additional repositories",
                "Upload relevant documents if available",
                "Refine query with specific keywords",
                "Contact knowledge manager for source expansion"
            ],
            intent_type=IntentType.LOOKUP,
            processing_time=0.0
        )
    
    def _handle_low_confidence(self, query: str, validation: Any) -> OrchestratorResponse:
        """Handle low confidence responses"""
        return OrchestratorResponse(
            answer=f"I found some information but have low confidence in the completeness. {validation.partial_answer or ''}",
            citations=validation.citations or [],
            confidence=validation.confidence,
            sources_used=validation.sources or [],
            notable_gaps=validation.gaps,
            next_actions=[
                "Request more specific context",
                "Validate with authoritative sources",
                "Consider manual expert consultation",
                "Refine search parameters"
            ],
            intent_type=IntentType.LOOKUP,
            processing_time=0.0
        )
    
    def _handle_error(self, query: str, error_msg: str) -> OrchestratorResponse:
        """Handle system errors gracefully"""
        return OrchestratorResponse(
            answer="I encountered a system error while processing your request. Please try again or contact support.",
            citations=[],
            confidence=0.0,
            sources_used=[],
            notable_gaps=[f"System error: {error_msg}"],
            next_actions=[
                "Retry the query",
                "Simplify the question",
                "Contact technical support",
                "Try alternative search terms"
            ],
            intent_type=IntentType.LOOKUP,
            processing_time=0.0
        )


# Example usage and configuration
def create_default_orchestrator() -> DocumentIntelligenceOrchestrator:
    """Create orchestrator with default enterprise configuration"""
    config = OrchestratorConfig(
        min_retrieval_candidates=8,
        top_passages=5,
        max_response_words=180,
        min_confidence_threshold=0.75,
        enable_compliance_check=True
    )
    return DocumentIntelligenceOrchestrator(config)
