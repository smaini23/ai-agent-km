"""
Validator Agent

Runs factual consistency checks, attribution validation, and style guardrails.
Ensures answers are accurate and properly attributed to sources.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import asyncio
import logging
import re


@dataclass
class ValidationResult:
    """Result from validation operation"""
    is_valid: bool
    confidence: float
    attribution_score: float
    consistency_score: float
    style_score: float
    issues: List[str]
    suggestions: List[str]
    gaps: List[str]
    partial_answer: Optional[str] = None
    citations: Optional[List[str]] = None
    sources: Optional[List[str]] = None


@dataclass
class AttributionCheck:
    """Attribution validation result"""
    claim: str
    is_attributed: bool
    supporting_passages: List[str]
    confidence: float


class FactualConsistencyChecker:
    """Checks factual consistency between answer and sources"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def check_consistency(self, answer: Dict[str, Any], 
                              source_passages: List[Dict[str, Any]]) -> float:
        """Check if answer is consistent with source passages"""
        
        answer_text = answer.get('text', '')
        if not answer_text or not source_passages:
            return 0.0
        
        # Extract claims from answer
        claims = self._extract_claims(answer_text)
        
        if not claims:
            return 0.5  # Neutral score for no specific claims
        
        # Check each claim against sources
        consistency_scores = []
        
        for claim in claims:
            claim_score = await self._verify_claim_against_sources(claim, source_passages)
            consistency_scores.append(claim_score)
        
        # Return average consistency
        overall_consistency = sum(consistency_scores) / len(consistency_scores)
        
        self.logger.debug(f"Consistency check: {len(claims)} claims, avg score: {overall_consistency:.3f}")
        return overall_consistency
    
    def _extract_claims(self, text: str) -> List[str]:
        """Extract factual claims from text"""
        # Split into sentences and filter for factual claims
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        claims = []
        for sentence in sentences:
            # Skip questions, imperatives, and vague statements
            if (not sentence.endswith('?') and 
                not sentence.lower().startswith(('please', 'you should', 'consider')) and
                len(sentence.split()) > 3):
                claims.append(sentence)
        
        return claims
    
    async def _verify_claim_against_sources(self, claim: str, 
                                          source_passages: List[Dict[str, Any]]) -> float:
        """Verify a single claim against source passages"""
        
        claim_lower = claim.lower()
        claim_words = set(claim_lower.split())
        
        max_support = 0.0
        
        for passage in source_passages:
            content = passage.get('content', '').lower()
            content_words = set(content.split())
            
            # Simple word overlap measure
            overlap = len(claim_words.intersection(content_words))
            support_score = overlap / len(claim_words) if claim_words else 0
            
            # Boost score if claim appears directly in content
            if claim_lower in content:
                support_score = min(1.0, support_score + 0.5)
            
            max_support = max(max_support, support_score)
        
        return max_support


class AttributionValidator:
    """Validates attribution between claims and sources"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def validate_attribution(self, answer: Dict[str, Any], 
                                 source_passages: List[Dict[str, Any]]) -> List[AttributionCheck]:
        """Validate that claims are properly attributed to sources"""
        
        answer_text = answer.get('text', '')
        claims = self._extract_claims(answer_text)
        
        attribution_checks = []
        
        for claim in claims:
            supporting_passages, confidence = await self._find_supporting_passages(claim, source_passages)
            
            attribution_checks.append(AttributionCheck(
                claim=claim,
                is_attributed=confidence > 0.3,
                supporting_passages=supporting_passages,
                confidence=confidence
            ))
        
        return attribution_checks
    
    def _extract_claims(self, text: str) -> List[str]:
        """Extract claims that need attribution"""
        # Look for factual statements that should have citations
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        claims = []
        for sentence in sentences:
            # Skip meta-statements and questions
            if (not any(phrase in sentence.lower() for phrase in ['according to', 'as stated', 'the source']) and
                not sentence.endswith('?') and
                len(sentence.split()) > 4):
                claims.append(sentence)
        
        return claims
    
    async def _find_supporting_passages(self, claim: str, 
                                      source_passages: List[Dict[str, Any]]) -> tuple:
        """Find passages that support a claim"""
        
        supporting_passages = []
        max_confidence = 0.0
        
        claim_lower = claim.lower()
        claim_words = set(claim_lower.split())
        
        for passage in source_passages:
            content = passage.get('content', '').lower()
            title = passage.get('title', '')
            
            # Calculate support confidence
            content_words = set(content.split())
            overlap_ratio = len(claim_words.intersection(content_words)) / len(claim_words) if claim_words else 0
            
            # Check for direct appearance
            if claim_lower in content:
                confidence = min(1.0, overlap_ratio + 0.6)
            else:
                confidence = overlap_ratio
            
            if confidence > 0.3:  # Threshold for support
                supporting_passages.append(title or passage.get('source', 'Unknown'))
                max_confidence = max(max_confidence, confidence)
        
        return supporting_passages, max_confidence


class StyleValidator:
    """Validates response style and formatting"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Style configuration
        self.style_rules = {
            "max_words": 200,
            "min_words": 10,
            "require_citations": True,
            "executive_tone": True,
            "avoid_jargon": True,
            "clear_structure": True
        }
    
    def validate_style(self, answer: Dict[str, Any]) -> float:
        """Validate answer style and format"""
        
        answer_text = answer.get('text', '')
        citations = answer.get('citations', [])
        
        style_scores = []
        
        # Word count check
        word_count = len(answer_text.split())
        if self.style_rules["min_words"] <= word_count <= self.style_rules["max_words"]:
            style_scores.append(1.0)
        elif word_count < self.style_rules["min_words"]:
            style_scores.append(0.3)  # Too short
        else:
            style_scores.append(0.7)  # Too long but acceptable
        
        # Citation check
        if self.style_rules["require_citations"]:
            if citations:
                style_scores.append(1.0)
            else:
                # Check for inline citations in text
                if '[' in answer_text and ']' in answer_text:
                    style_scores.append(0.8)
                else:
                    style_scores.append(0.2)
        
        # Tone check
        if self.style_rules["executive_tone"]:
            tone_score = self._check_executive_tone(answer_text)
            style_scores.append(tone_score)
        
        # Jargon check
        if self.style_rules["avoid_jargon"]:
            jargon_score = self._check_jargon(answer_text)
            style_scores.append(jargon_score)
        
        # Structure check
        if self.style_rules["clear_structure"]:
            structure_score = self._check_structure(answer_text)
            style_scores.append(structure_score)
        
        return sum(style_scores) / len(style_scores) if style_scores else 0.5
    
    def _check_executive_tone(self, text: str) -> float:
        """Check for professional, executive tone"""
        
        # Positive indicators
        positive_patterns = [
            r'\b(recommend|suggest|indicate|demonstrate|evidence)\b',
            r'\b(according to|as per|based on)\b',
            r'\b(analysis|assessment|evaluation)\b'
        ]
        
        # Negative indicators
        negative_patterns = [
            r'\b(maybe|perhaps|might be|could be)\b',
            r'\b(i think|i believe|i feel)\b',
            r'\b(stuff|things|lots of)\b'
        ]
        
        positive_count = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in positive_patterns)
        negative_count = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in negative_patterns)
        
        # Score based on balance
        if positive_count > negative_count:
            return min(1.0, 0.7 + (positive_count - negative_count) * 0.1)
        else:
            return max(0.3, 0.7 - negative_count * 0.1)
    
    def _check_jargon(self, text: str) -> float:
        """Check for excessive jargon or technical terms"""
        
        # Common jargon terms that should be explained
        jargon_terms = [
            'leverage', 'synergy', 'paradigm', 'utilize', 'facilitate',
            'optimize', 'streamline', 'interface', 'bandwidth', 'scalable'
        ]
        
        words = text.lower().split()
        jargon_count = sum(1 for word in words if word.rstrip('.,!?') in jargon_terms)
        jargon_ratio = jargon_count / len(words) if words else 0
        
        # Lower jargon ratio is better
        if jargon_ratio < 0.05:  # Less than 5% jargon
            return 1.0
        elif jargon_ratio < 0.1:
            return 0.8
        elif jargon_ratio < 0.15:
            return 0.6
        else:
            return 0.3
    
    def _check_structure(self, text: str) -> float:
        """Check for clear structure and organization"""
        
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        if len(sentences) == 0:
            return 0.0
        elif len(sentences) == 1:
            return 0.6  # Single sentence can be clear but lacks structure
        elif len(sentences) <= 4:
            return 1.0  # Good length for clear structure
        else:
            return 0.8  # Many sentences can be less clear


class Validator:
    """
    Main validator that orchestrates all validation checks
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.consistency_checker = FactualConsistencyChecker()
        self.attribution_validator = AttributionValidator()
        self.style_validator = StyleValidator()
        
        # Validation weights
        self.weights = {
            'consistency': 0.4,
            'attribution': 0.3,
            'style': 0.3
        }
    
    async def validate(self, answer: Dict[str, Any], source_passages: List[Dict[str, Any]],
                      check_attribution: bool = True, check_consistency: bool = True) -> ValidationResult:
        """
        Comprehensive validation of answer
        
        Args:
            answer: Generated answer with metadata
            source_passages: Source passages used for answer
            check_attribution: Whether to check attribution
            check_consistency: Whether to check factual consistency
        
        Returns:
            ValidationResult with scores and feedback
        """
        
        self.logger.info(f"Validating answer with {len(source_passages)} source passages")
        
        # Initialize scores
        consistency_score = 0.5
        attribution_score = 0.5
        style_score = 0.5
        
        issues = []
        suggestions = []
        gaps = []
        
        # Factual consistency check
        if check_consistency and source_passages:
            consistency_score = await self.consistency_checker.check_consistency(answer, source_passages)
            if consistency_score < 0.6:
                issues.append(f"Low factual consistency score: {consistency_score:.2f}")
                suggestions.append("Review answer against source passages for accuracy")
        
        # Attribution validation
        if check_attribution and source_passages:
            attribution_checks = await self.attribution_validator.validate_attribution(answer, source_passages)
            
            attributed_claims = [check for check in attribution_checks if check.is_attributed]
            attribution_score = len(attributed_claims) / len(attribution_checks) if attribution_checks else 0.5
            
            unattributed_claims = [check for check in attribution_checks if not check.is_attributed]
            if unattributed_claims:
                issues.append(f"{len(unattributed_claims)} claims lack proper attribution")
                suggestions.append("Add citations for unsupported claims")
        
        # Style validation
        style_score = self.style_validator.validate_style(answer)
        if style_score < 0.7:
            issues.append(f"Style issues detected (score: {style_score:.2f})")
            suggestions.append("Improve professional tone and structure")
        
        # Calculate overall confidence
        confidence = (
            consistency_score * self.weights['consistency'] +
            attribution_score * self.weights['attribution'] +
            style_score * self.weights['style']
        )
        
        # Check for critical issues
        is_valid = confidence >= 0.6 and consistency_score >= 0.5
        
        # Identify gaps
        if not source_passages:
            gaps.append("No source passages provided for validation")
        elif len(source_passages) < 3:
            gaps.append("Limited source diversity for validation")
        
        if len(answer.get('text', '').split()) < 20:
            gaps.append("Answer may be too brief for comprehensive validation")
        
        return ValidationResult(
            is_valid=is_valid,
            confidence=confidence,
            attribution_score=attribution_score,
            consistency_score=consistency_score,
            style_score=style_score,
            issues=issues,
            suggestions=suggestions,
            gaps=gaps,
            partial_answer=answer.get('text') if not is_valid else None,
            citations=answer.get('citations', []),
            sources=[p.get('source', '') for p in source_passages]
        )
    
    def get_validation_summary(self, result: ValidationResult) -> str:
        """Generate human-readable validation summary"""
        
        summary_parts = [
            f"Overall confidence: {result.confidence:.2f}",
            f"Consistency: {result.consistency_score:.2f}",
            f"Attribution: {result.attribution_score:.2f}",
            f"Style: {result.style_score:.2f}"
        ]
        
        if result.issues:
            summary_parts.append(f"Issues: {', '.join(result.issues[:2])}")
        
        if result.suggestions:
            summary_parts.append(f"Suggestions: {', '.join(result.suggestions[:2])}")
        
        return "; ".join(summary_parts)


# Example usage
async def example_usage():
    """Example of how to use the Validator"""
    validator = Validator()
    
    # Mock answer
    answer = {
        'text': 'Employees are entitled to 15 days of annual vacation leave. This must be requested 30 days in advance.',
        'citations': ['[HR Policy Manual – page 15]']
    }
    
    # Mock source passages
    source_passages = [
        {
            'content': 'All employees receive 15 days of paid vacation annually. Requests must be submitted at least 30 days prior to desired dates.',
            'title': 'HR Policy Manual',
            'source': '/policies/hr.pdf'
        }
    ]
    
    # Validate
    result = await validator.validate(answer, source_passages)
    
    print(f"Validation result: Valid={result.is_valid}, Confidence={result.confidence:.3f}")
    print(f"Summary: {validator.get_validation_summary(result)}")


if __name__ == "__main__":
    asyncio.run(example_usage())
