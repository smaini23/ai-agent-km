"""
Unit tests for the Document Intelligence Orchestrator
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from orchestrator.main import DocumentIntelligenceOrchestrator, OrchestratorConfig, IntentType
from agents.doc_retriever import DocRetriever
from agents.reranker import Reranker
from agents.qa_synthesizer import QASynthesizer
from agents.validator import Validator
from agents.compliance_guard import ComplianceGuard
from agents.citations import Citations


class TestDocumentIntelligenceOrchestrator:
    """Test cases for the main orchestrator"""
    
    @pytest.fixture
    def config(self):
        """Create test configuration"""
        return OrchestratorConfig(
            min_retrieval_candidates=3,
            top_passages=2,
            max_response_words=100,
            min_confidence_threshold=0.5
        )
    
    @pytest.fixture
    def orchestrator(self, config):
        """Create orchestrator instance for testing"""
        return DocumentIntelligenceOrchestrator(config)
    
    def test_orchestrator_initialization(self, orchestrator):
        """Test that orchestrator initializes correctly"""
        assert orchestrator.config is not None
        assert orchestrator.doc_retriever is not None
        assert orchestrator.reranker is not None
        assert orchestrator.qa_synthesizer is not None
        assert orchestrator.validator is not None
        assert orchestrator.compliance_guard is not None
        assert orchestrator.citations is not None
    
    def test_intent_classification(self, orchestrator):
        """Test intent classification logic"""
        
        # Test comparison intent
        assert orchestrator._classify_intent("compare vacation policies") == IntentType.COMPARE
        assert orchestrator._classify_intent("what's the difference between plans") == IntentType.COMPARE
        
        # Test how-to intent
        assert orchestrator._classify_intent("how to submit expenses") == IntentType.HOW_TO
        assert orchestrator._classify_intent("steps to complete training") == IntentType.HOW_TO
        
        # Test policy intent
        assert orchestrator._classify_intent("what is the security policy") == IntentType.POLICY
        assert orchestrator._classify_intent("compliance rules for data") == IntentType.POLICY
        
        # Test decision support intent
        assert orchestrator._classify_intent("should I approve this request") == IntentType.DECISION_SUPPORT
        assert orchestrator._classify_intent("which option do you recommend") == IntentType.DECISION_SUPPORT
        
        # Test procedure intent
        assert orchestrator._classify_intent("procedure for handling complaints") == IntentType.PROCEDURE
        assert orchestrator._classify_intent("workflow for new employees") == IntentType.PROCEDURE
        
        # Test default lookup intent
        assert orchestrator._classify_intent("what is the company address") == IntentType.LOOKUP
    
    @pytest.mark.asyncio
    async def test_process_query_success(self, orchestrator):
        """Test successful query processing"""
        
        # Mock the agent responses
        with patch.object(orchestrator, '_retrieve_candidates') as mock_retrieve, \
             patch.object(orchestrator, '_rerank_passages') as mock_rerank, \
             patch.object(orchestrator, '_synthesize_answer') as mock_synthesize, \
             patch.object(orchestrator, '_validate_response') as mock_validate:
            
            # Setup mock returns
            mock_retrieve.return_value = [
                {'content': 'Test content', 'title': 'Test Doc', 'score': 0.8}
            ] * 3
            
            mock_rerank.return_value = [
                {'content': 'Test content', 'title': 'Test Doc', 'rerank_score': 0.9}
            ] * 2
            
            mock_synthesize.return_value = {
                'text': 'Test answer',
                'citations': ['[Test Doc – page 1]'],
                'sources': ['/test/doc.pdf']
            }
            
            mock_validate.return_value = Mock(
                confidence=0.8,
                gaps=[],
                citations=['[Test Doc – page 1]'],
                sources=['/test/doc.pdf']
            )
            
            # Process query
            result = await orchestrator.process_query("test query")
            
            # Verify result
            assert result.answer == 'Test answer'
            assert result.confidence == 0.8
            assert len(result.citations) > 0
            assert result.intent_type == IntentType.LOOKUP
    
    @pytest.mark.asyncio
    async def test_process_query_insufficient_candidates(self, orchestrator):
        """Test handling of insufficient retrieval candidates"""
        
        with patch.object(orchestrator, '_retrieve_candidates') as mock_retrieve:
            # Return insufficient candidates
            mock_retrieve.return_value = [
                {'content': 'Test content', 'title': 'Test Doc', 'score': 0.8}
            ]  # Only 1 candidate, need min_retrieval_candidates (3)
            
            result = await orchestrator.process_query("test query")
            
            # Should return insufficient evidence response
            assert "couldn't find sufficient evidence" in result.answer.lower()
            assert result.confidence == 0.0
            assert "Insufficient source coverage" in result.notable_gaps
    
    @pytest.mark.asyncio
    async def test_process_query_low_confidence(self, orchestrator):
        """Test handling of low confidence responses"""
        
        with patch.object(orchestrator, '_retrieve_candidates') as mock_retrieve, \
             patch.object(orchestrator, '_rerank_passages') as mock_rerank, \
             patch.object(orchestrator, '_synthesize_answer') as mock_synthesize, \
             patch.object(orchestrator, '_validate_response') as mock_validate:
            
            # Setup mocks for low confidence scenario
            mock_retrieve.return_value = [{'content': 'Test', 'title': 'Test'}] * 3
            mock_rerank.return_value = [{'content': 'Test', 'title': 'Test'}] * 2
            mock_synthesize.return_value = {'text': 'Uncertain answer', 'citations': [], 'sources': []}
            mock_validate.return_value = Mock(confidence=0.3, gaps=['Low quality sources'])  # Below threshold
            
            result = await orchestrator.process_query("test query")
            
            # Should return low confidence response
            assert "low confidence" in result.answer.lower()
            assert result.confidence == 0.3
    
    def test_execution_plan_creation(self, orchestrator):
        """Test execution plan creation for different intent types"""
        
        # Test comparison plan
        plan = orchestrator._create_execution_plan(IntentType.COMPARE, "compare policies")
        assert plan['comparison_analysis'] == True
        assert plan['conflict_resolution'] == True
        
        # Test procedure plan
        plan = orchestrator._create_execution_plan(IntentType.PROCEDURE, "process workflow")
        assert plan['step_validation'] == True
        assert plan['sequence_check'] == True
        
        # Test policy plan
        plan = orchestrator._create_execution_plan(IntentType.POLICY, "security policy")
        assert plan['authority_check'] == True
        assert plan['version_validation'] == True
    
    def test_next_actions_generation(self, orchestrator):
        """Test next actions generation based on intent"""
        
        answer = {'text': 'Test answer', 'sources': []}
        
        # Test decision support actions
        actions = orchestrator._generate_next_actions(IntentType.DECISION_SUPPORT, answer)
        assert any('stakeholders' in action for action in actions)
        assert any('risk assessment' in action for action in actions)
        
        # Test procedure actions
        actions = orchestrator._generate_next_actions(IntentType.PROCEDURE, answer)
        assert any('process version' in action for action in actions)
        assert any('updates' in action for action in actions)
        
        # Test policy actions
        actions = orchestrator._generate_next_actions(IntentType.POLICY, answer)
        assert any('effective date' in action for action in actions)
        assert any('compliance' in action for action in actions)


class TestDocRetriever:
    """Test cases for document retriever"""
    
    @pytest.fixture
    def retriever(self):
        return DocRetriever()
    
    @pytest.mark.asyncio
    async def test_search_basic(self, retriever):
        """Test basic search functionality"""
        
        with patch.object(retriever.vector_provider, 'search') as mock_vector, \
             patch.object(retriever.lexical_provider, 'search') as mock_lexical:
            
            # Mock search results
            mock_vector.return_value = [Mock(content="Vector result", confidence_score=0.9, chunk_id="v1")]
            mock_lexical.return_value = [Mock(content="Lexical result", confidence_score=0.8, chunk_id="l1")]
            
            results = await retriever.search("test query", min_candidates=2)
            
            assert len(results) >= 1
            assert all('content' in result for result in results)
            assert all('score' in result for result in results)
    
    def test_approved_repo_validation(self, retriever):
        """Test approved repository validation"""
        
        assert retriever._is_approved_repo("/enterprise/docs/test.pdf")
        assert retriever._is_approved_repo("/enterprise/sharepoint/file.docx")
        assert not retriever._is_approved_repo("/unauthorized/secret.pdf")
        assert not retriever._is_approved_repo("/tmp/file.txt")
    
    def test_enterprise_context_application(self, retriever):
        """Test enterprise context filtering"""
        
        from agents.doc_retriever import SearchFilter
        
        filters = SearchFilter()
        context = {'department': 'hr', 'role': 'employee'}
        
        updated_filters = retriever._apply_enterprise_context(filters, context)
        
        assert '/hr/' in updated_filters.path
        
        # Test executive role
        context = {'role': 'executive manager'}
        updated_filters = retriever._apply_enterprise_context(filters, context)
        # Should not restrict doc_type for executives


class TestValidator:
    """Test cases for validator"""
    
    @pytest.fixture
    def validator(self):
        return Validator()
    
    @pytest.mark.asyncio
    async def test_validation_success(self, validator):
        """Test successful validation"""
        
        answer = {
            'text': 'Employees get 15 days vacation according to policy.',
            'citations': ['[HR Manual – page 5]']
        }
        
        source_passages = [
            {
                'content': 'All employees receive 15 days of annual vacation leave.',
                'title': 'HR Manual',
                'source': '/policies/hr.pdf'
            }
        ]
        
        with patch.object(validator.consistency_checker, 'check_consistency') as mock_consistency, \
             patch.object(validator.attribution_validator, 'validate_attribution') as mock_attribution:
            
            mock_consistency.return_value = 0.9
            mock_attribution.return_value = [Mock(is_attributed=True, confidence=0.8)]
            
            result = await validator.validate(answer, source_passages)
            
            assert result.is_valid == True
            assert result.confidence > 0.6
            assert result.consistency_score == 0.9
    
    @pytest.mark.asyncio
    async def test_validation_failure(self, validator):
        """Test validation failure scenarios"""
        
        answer = {
            'text': 'Employees get 30 days vacation.',  # Inconsistent with source
            'citations': []
        }
        
        source_passages = [
            {
                'content': 'All employees receive 15 days of annual vacation leave.',
                'title': 'HR Manual',
                'source': '/policies/hr.pdf'
            }
        ]
        
        with patch.object(validator.consistency_checker, 'check_consistency') as mock_consistency, \
             patch.object(validator.attribution_validator, 'validate_attribution') as mock_attribution:
            
            mock_consistency.return_value = 0.3  # Low consistency
            mock_attribution.return_value = [Mock(is_attributed=False, confidence=0.2)]
            
            result = await validator.validate(answer, source_passages)
            
            assert result.is_valid == False
            assert result.confidence < 0.6
            assert len(result.issues) > 0


class TestComplianceGuard:
    """Test cases for compliance guard"""
    
    @pytest.fixture
    def guard(self):
        return ComplianceGuard()
    
    @pytest.mark.asyncio
    async def test_pii_detection(self, guard):
        """Test PII detection and redaction"""
        
        answer = {
            'text': 'Contact john.doe@company.com or call 555-123-4567 for more info.'
        }
        
        result = await guard.check_compliance(answer, [])
        
        assert result.action_taken.value in ['redact', 'warn']
        assert 'EMAIL' in result.redacted_content or '[REDACTED EMAIL]' in result.redacted_content
    
    @pytest.mark.asyncio
    async def test_user_access_control(self, guard):
        """Test user access control"""
        
        from agents.compliance_guard import ComplianceLevel
        
        # Test insufficient clearance
        user_context = {
            'role': 'employee',
            'department': 'marketing',
            'security_clearance': 'none'
        }
        
        has_access = guard._check_user_access(user_context, ComplianceLevel.CONFIDENTIAL)
        assert has_access == False
        
        # Test sufficient clearance
        user_context = {
            'role': 'senior manager',
            'department': 'hr', 
            'security_clearance': 'confidential'
        }
        
        has_access = guard._check_user_access(user_context, ComplianceLevel.CONFIDENTIAL)
        assert has_access == True
    
    def test_conflict_detection(self, guard):
        """Test conflict detection in content"""
        
        content1 = "Remote work is allowed for all employees."
        content2 = "Remote work is not permitted under current policy."
        
        conflicts = guard._find_contradictions(content1, content2)
        assert len(conflicts) > 0
        assert any('contradiction' in conflict.lower() for conflict in conflicts)


class TestCitations:
    """Test cases for citations service"""
    
    @pytest.fixture
    def citations_service(self):
        return Citations()
    
    def test_citation_creation(self, citations_service):
        """Test citation creation from passages"""
        
        passages = [
            {
                'title': 'Employee Handbook',
                'author': 'HR Department',
                'source': '/policies/hr/handbook.pdf',
                'page': '15'
            }
        ]
        
        from agents.citations import CitationStyle
        
        citations = citations_service.create_citations(passages, CitationStyle.ENTERPRISE)
        
        assert len(citations) == 1
        assert 'Employee Handbook' in citations[0]
        assert 'page 15' in citations[0]
        assert citations[0].startswith('[') and citations[0].endswith(']')
    
    def test_title_extraction(self, citations_service):
        """Test title extraction from file paths"""
        
        title = citations_service._extract_title_from_path('/docs/hr/employee_benefits_guide.pdf')
        assert 'Employee Benefits Guide' in title
        
        title = citations_service._extract_title_from_path('/policies/security/access_control.docx')
        assert 'Security - Access Control' in title or 'Access Control' in title
    
    def test_citation_validation(self, citations_service):
        """Test citation format validation"""
        
        valid_citations = [
            '[HR Policy Manual – page 15]',
            '[Security Guidelines – section 3.2]'
        ]
        
        invalid_citations = [
            'HR Policy Manual page 15',  # Missing brackets
            '[HR Policy Manual]',        # Missing location separator
            '[ – page 15]'              # Missing title
        ]
        
        # Test valid citations
        result = citations_service.validate_citations(valid_citations)
        assert result['valid_citations'] == 2
        assert result['invalid_citations'] == 0
        
        # Test invalid citations
        result = citations_service.validate_citations(invalid_citations)
        assert result['invalid_citations'] == 3
        assert len(result['format_issues']) > 0


# Integration tests
class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.mark.asyncio
    async def test_end_to_end_query_processing(self):
        """Test complete query processing pipeline"""
        
        config = OrchestratorConfig(
            min_retrieval_candidates=2,
            top_passages=2,
            max_response_words=50,
            min_confidence_threshold=0.5
        )
        
        orchestrator = DocumentIntelligenceOrchestrator(config)
        
        # Mock all external dependencies
        with patch.multiple(
            orchestrator,
            _retrieve_candidates=AsyncMock(return_value=[
                {'content': 'Vacation policy allows 15 days annually', 
                 'title': 'HR Policy', 'score': 0.8, 'source': '/hr/policy.pdf'}
            ] * 2),
            _rerank_passages=AsyncMock(return_value=[
                {'content': 'Vacation policy allows 15 days annually',
                 'title': 'HR Policy', 'rerank_score': 0.9, 'source': '/hr/policy.pdf'}
            ]),
            _synthesize_answer=AsyncMock(return_value={
                'text': 'Employees receive 15 days of vacation annually.',
                'citations': ['[HR Policy – content]'],
                'sources': ['/hr/policy.pdf']
            }),
            _validate_response=AsyncMock(return_value=Mock(
                confidence=0.8, gaps=[], citations=['[HR Policy – content]']
            ))
        ):
            
            result = await orchestrator.process_query("What is the vacation policy?")
            
            assert result.answer is not None
            assert result.confidence > 0.5
            assert len(result.citations) > 0
            assert result.intent_type == IntentType.POLICY  # "vacation policy" contains "policy"
            assert len(result.next_actions) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
