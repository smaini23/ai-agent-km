"""
Compliance Guard Agent

Handles redaction policy, policy mapping, and response blocking when needed.
Ensures enterprise security and compliance requirements are met.
"""

from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging
import re


class ComplianceLevel(Enum):
    """Compliance classification levels"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    TOP_SECRET = "top_secret"


class Action(Enum):
    """Compliance actions"""
    ALLOW = "allow"
    REDACT = "redact"
    BLOCK = "block"
    WARN = "warn"


@dataclass
class ComplianceRule:
    """Individual compliance rule"""
    name: str
    pattern: str
    action: Action
    compliance_level: ComplianceLevel
    description: str
    replacement_text: Optional[str] = None


@dataclass
class ComplianceResult:
    """Result from compliance checking"""
    is_compliant: bool
    action_taken: Action
    blocked_content: List[str]
    redacted_content: str
    violations: List[str]
    warnings: List[str]
    confidence: float


class PIIDetector:
    """Detects Personally Identifiable Information"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # PII patterns
        self.pii_patterns = {
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b\d{3}-\d{3}-\d{4}\b|\(\d{3}\)\s*\d{3}-\d{4}',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'employee_id': r'\bEMP\d{6}\b|Employee ID:\s*\d+',
            'passport': r'\b[A-Z]{1,2}\d{7,9}\b'
        }
    
    def detect_pii(self, text: str) -> Dict[str, List[str]]:
        """Detect PII in text"""
        detected_pii = {}
        
        for pii_type, pattern in self.pii_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                detected_pii[pii_type] = matches
        
        return detected_pii
    
    def redact_pii(self, text: str) -> str:
        """Redact PII from text"""
        redacted_text = text
        
        for pii_type, pattern in self.pii_patterns.items():
            if pii_type == 'email':
                redacted_text = re.sub(pattern, '[REDACTED EMAIL]', redacted_text, flags=re.IGNORECASE)
            elif pii_type == 'ssn':
                redacted_text = re.sub(pattern, '[REDACTED SSN]', redacted_text)
            elif pii_type == 'phone':
                redacted_text = re.sub(pattern, '[REDACTED PHONE]', redacted_text)
            elif pii_type == 'credit_card':
                redacted_text = re.sub(pattern, '[REDACTED CREDIT CARD]', redacted_text)
            else:
                redacted_text = re.sub(pattern, f'[REDACTED {pii_type.upper()}]', redacted_text, flags=re.IGNORECASE)
        
        return redacted_text


class DataClassificationEngine:
    """Classifies data sensitivity levels"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Classification keywords
        self.classification_keywords = {
            ComplianceLevel.TOP_SECRET: [
                'classified', 'top secret', 'confidential and proprietary',
                'national security', 'classified information'
            ],
            ComplianceLevel.RESTRICTED: [
                'restricted', 'internal only', 'do not distribute',
                'confidential', 'proprietary', 'trade secret'
            ],
            ComplianceLevel.CONFIDENTIAL: [
                'confidential', 'private', 'sensitive',
                'financial information', 'personal data'
            ],
            ComplianceLevel.INTERNAL: [
                'internal use', 'company only', 'employees only',
                'internal memo', 'staff only'
            ]
        }
    
    def classify_content(self, text: str, source_path: str = None) -> ComplianceLevel:
        """Classify content sensitivity level"""
        
        text_lower = text.lower()
        
        # Check source path for classification hints
        if source_path:
            path_lower = source_path.lower()
            if any(indicator in path_lower for indicator in ['classified', 'secret', 'restricted']):
                return ComplianceLevel.RESTRICTED
            elif any(indicator in path_lower for indicator in ['confidential', 'private']):
                return ComplianceLevel.CONFIDENTIAL
        
        # Check content for classification keywords
        for level, keywords in self.classification_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return level
        
        # Default classification
        return ComplianceLevel.INTERNAL
    
    def get_access_requirements(self, level: ComplianceLevel) -> Dict[str, Any]:
        """Get access requirements for classification level"""
        
        requirements = {
            ComplianceLevel.PUBLIC: {
                'clearance_required': False,
                'need_to_know': False,
                'audit_access': False
            },
            ComplianceLevel.INTERNAL: {
                'clearance_required': False,
                'need_to_know': True,
                'audit_access': True,
                'employee_only': True
            },
            ComplianceLevel.CONFIDENTIAL: {
                'clearance_required': True,
                'need_to_know': True,
                'audit_access': True,
                'manager_approval': True
            },
            ComplianceLevel.RESTRICTED: {
                'clearance_required': True,
                'need_to_know': True,
                'audit_access': True,
                'senior_approval': True,
                'encrypted_storage': True
            },
            ComplianceLevel.TOP_SECRET: {
                'clearance_required': True,
                'need_to_know': True,
                'audit_access': True,
                'executive_approval': True,
                'encrypted_storage': True,
                'offline_only': True
            }
        }
        
        return requirements.get(level, requirements[ComplianceLevel.INTERNAL])


class ComplianceGuard:
    """
    Main compliance guard that enforces enterprise security policies
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.pii_detector = PIIDetector()
        self.data_classifier = DataClassificationEngine()
        
        # Load compliance rules
        self.compliance_rules = self._load_compliance_rules()
        
        # Export control patterns
        self.export_control_patterns = [
            r'\bEAR\b',  # Export Administration Regulations
            r'\bITAR\b',  # International Traffic in Arms Regulations
            r'export controlled?',
            r'dual.use',
            r'munitions list'
        ]
    
    def _load_compliance_rules(self) -> List[ComplianceRule]:
        """Load compliance rules configuration"""
        
        rules = [
            ComplianceRule(
                name="PII_EMAIL",
                pattern=r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                action=Action.REDACT,
                compliance_level=ComplianceLevel.CONFIDENTIAL,
                description="Email addresses must be redacted",
                replacement_text="[REDACTED EMAIL]"
            ),
            ComplianceRule(
                name="PII_SSN",
                pattern=r'\b\d{3}-\d{2}-\d{4}\b',
                action=Action.REDACT,
                compliance_level=ComplianceLevel.RESTRICTED,
                description="Social Security Numbers must be redacted",
                replacement_text="[REDACTED SSN]"
            ),
            ComplianceRule(
                name="FINANCIAL_DATA",
                pattern=r'salary|compensation|budget|revenue|profit|financial',
                action=Action.WARN,
                compliance_level=ComplianceLevel.CONFIDENTIAL,
                description="Financial information requires careful handling"
            ),
            ComplianceRule(
                name="LEGAL_PRIVILEGED",
                pattern=r'attorney.client|legal advice|privileged|litigation',
                action=Action.BLOCK,
                compliance_level=ComplianceLevel.RESTRICTED,
                description="Attorney-client privileged information cannot be shared"
            ),
            ComplianceRule(
                name="EXPORT_CONTROL",
                pattern=r'\b(EAR|ITAR)\b|export controlled?|dual.use',
                action=Action.BLOCK,
                compliance_level=ComplianceLevel.RESTRICTED,
                description="Export controlled information cannot be shared"
            ),
            ComplianceRule(
                name="MEDICAL_INFO",
                pattern=r'PHI|medical record|health information|HIPAA',
                action=Action.BLOCK,
                compliance_level=ComplianceLevel.RESTRICTED,
                description="Protected Health Information (PHI) cannot be shared"
            )
        ]
        
        return rules
    
    async def check_compliance(self, answer: Dict[str, Any], 
                             source_passages: List[Dict[str, Any]],
                             user_context: Dict[str, Any] = None) -> ComplianceResult:
        """
        Check answer and sources for compliance violations
        
        Args:
            answer: Generated answer to check
            source_passages: Source passages used
            user_context: User context (role, clearance, department)
        
        Returns:
            ComplianceResult with action recommendations
        """
        
        self.logger.info("Running compliance check")
        
        answer_text = answer.get('text', '')
        violations = []
        warnings = []
        blocked_content = []
        action = Action.ALLOW
        
        # Check answer text against compliance rules
        for rule in self.compliance_rules:
            matches = re.findall(rule.pattern, answer_text, re.IGNORECASE)
            
            if matches:
                if rule.action == Action.BLOCK:
                    violations.append(f"{rule.name}: {rule.description}")
                    blocked_content.extend(matches)
                    action = Action.BLOCK
                elif rule.action == Action.WARN:
                    warnings.append(f"{rule.name}: {rule.description}")
                elif rule.action == Action.REDACT:
                    violations.append(f"{rule.name}: Content redacted")
                    if action != Action.BLOCK:
                        action = Action.REDACT
        
        # Check source classification levels
        max_classification = ComplianceLevel.PUBLIC
        for passage in source_passages:
            source_path = passage.get('source', '')
            content = passage.get('content', '')
            
            classification = self.data_classifier.classify_content(content, source_path)
            if classification.value > max_classification.value:
                max_classification = classification
        
        # Check user access against classification
        if user_context:
            access_allowed = self._check_user_access(user_context, max_classification)
            if not access_allowed:
                violations.append(f"User lacks clearance for {max_classification.value} content")
                action = Action.BLOCK
        
        # Generate redacted content if needed
        redacted_content = answer_text
        if action == Action.REDACT:
            redacted_content = self._apply_redactions(answer_text)
        
        # Calculate compliance confidence
        confidence = self._calculate_compliance_confidence(violations, warnings, answer_text)
        
        is_compliant = action in [Action.ALLOW, Action.WARN, Action.REDACT]
        
        return ComplianceResult(
            is_compliant=is_compliant,
            action_taken=action,
            blocked_content=blocked_content,
            redacted_content=redacted_content,
            violations=violations,
            warnings=warnings,
            confidence=confidence
        )
    
    def _check_user_access(self, user_context: Dict[str, Any], 
                          classification: ComplianceLevel) -> bool:
        """Check if user has access to classified content"""
        
        user_role = user_context.get('role', '').lower()
        user_department = user_context.get('department', '').lower()
        user_clearance = user_context.get('security_clearance', '').lower()
        
        requirements = self.data_classifier.get_access_requirements(classification)
        
        # Check clearance requirement
        if requirements.get('clearance_required', False):
            required_clearances = ['confidential', 'secret', 'top secret']
            if not any(clearance in user_clearance for clearance in required_clearances):
                return False
        
        # Check role-based access
        if requirements.get('manager_approval', False):
            if 'manager' not in user_role and 'director' not in user_role:
                return False
        
        if requirements.get('senior_approval', False):
            if not any(role in user_role for role in ['senior', 'director', 'vp', 'executive']):
                return False
        
        if requirements.get('executive_approval', False):
            if not any(role in user_role for role in ['executive', 'vp', 'ceo', 'president']):
                return False
        
        return True
    
    def _find_contradictions(self, content1: str, content2: str) -> List[str]:
        """Find contradictions between two pieces of content"""
        conflicts = []
        
        # Simple keyword-based contradiction detection
        contradictory_pairs = [
            (["allow", "permitted", "can"], ["not allow", "not permitted", "cannot", "forbidden"]),
            (["required", "must", "mandatory"], ["optional", "not required", "may"]),
            (["yes", "true", "positive"], ["no", "false", "negative"]),
        ]
        
        content1_lower = content1.lower()
        content2_lower = content2.lower()
        
        for positive_terms, negative_terms in contradictory_pairs:
            has_positive_1 = any(term in content1_lower for term in positive_terms)
            has_negative_1 = any(term in content1_lower for term in negative_terms)
            has_positive_2 = any(term in content2_lower for term in positive_terms)
            has_negative_2 = any(term in content2_lower for term in negative_terms)
            
            if (has_positive_1 and has_negative_2) or (has_negative_1 and has_positive_2):
                conflicts.append(f"Contradiction detected between sources")
        
        return conflicts
    
    def _apply_redactions(self, text: str) -> str:
        """Apply redactions based on compliance rules"""
        
        redacted_text = text
        
        # Apply PII redactions
        redacted_text = self.pii_detector.redact_pii(redacted_text)
        
        # Apply other redactions
        for rule in self.compliance_rules:
            if rule.action == Action.REDACT and rule.replacement_text:
                redacted_text = re.sub(
                    rule.pattern, 
                    rule.replacement_text, 
                    redacted_text, 
                    flags=re.IGNORECASE
                )
        
        return redacted_text
    
    def _calculate_compliance_confidence(self, violations: List[str], 
                                       warnings: List[str], text: str) -> float:
        """Calculate compliance confidence score"""
        
        base_confidence = 0.9
        
        # Reduce confidence for violations
        confidence_reduction = len(violations) * 0.3 + len(warnings) * 0.1
        confidence = max(0.0, base_confidence - confidence_reduction)
        
        # Boost confidence for explicit compliance markers
        compliance_markers = ['confidential', 'internal use only', 'proprietary']
        if any(marker in text.lower() for marker in compliance_markers):
            confidence = min(1.0, confidence + 0.1)
        
        return confidence
    
    async def check_export_controls(self, content: str) -> bool:
        """Check for export control restrictions"""
        
        content_lower = content.lower()
        
        for pattern in self.export_control_patterns:
            if re.search(pattern, content_lower):
                self.logger.warning(f"Export control pattern detected: {pattern}")
                return False
        
        return True
    
    async def validate_source_authority(self, source_path: str, 
                                      user_context: Dict[str, Any]) -> bool:
        """Validate if user can access this source"""
        
        # Check if source is in restricted paths
        restricted_paths = ['/legal/privileged/', '/hr/confidential/', '/finance/restricted/']
        
        if any(restricted in source_path for restricted in restricted_paths):
            user_role = user_context.get('role', '').lower()
            user_dept = user_context.get('department', '').lower()
            
            # Only certain roles can access restricted paths
            if '/legal/' in source_path and user_dept != 'legal':
                return False
            if '/hr/confidential/' in source_path and user_dept != 'hr' and 'manager' not in user_role:
                return False
            if '/finance/restricted/' in source_path and user_dept != 'finance' and 'director' not in user_role:
                return False
        
        return True
    
    def get_safe_alternative(self, blocked_content: str, 
                           violation_type: str) -> str:
        """Provide safe alternative when content is blocked"""
        
        alternatives = {
            'PII': "I cannot provide specific personal information. Please contact HR for personal data requests.",
            'FINANCIAL': "Financial information is restricted. Please contact Finance department for authorized access.",
            'LEGAL': "Legal matters require attorney consultation. Please contact Legal department.",
            'MEDICAL': "Medical information is protected by privacy laws. Please contact appropriate healthcare provider.",
            'EXPORT': "Export controlled information cannot be shared. Please contact Compliance for guidance.",
            'CLASSIFIED': "This information is classified. Please contact Security for proper channels."
        }
        
        return alternatives.get(violation_type, 
                              "This information is restricted due to security policies. Please contact your manager for guidance.")


# Example usage
async def example_usage():
    """Example of how to use the ComplianceGuard"""
    guard = ComplianceGuard()
    
    # Mock answer with potential PII
    answer = {
        'text': 'Contact John Doe at john.doe@company.com or call 555-123-4567 for more information.'
    }
    
    # Mock source passages
    source_passages = [
        {
            'content': 'Employee directory contains contact information for staff.',
            'source': '/hr/directory.pdf'
        }
    ]
    
    # User context
    user_context = {
        'role': 'employee',
        'department': 'marketing',
        'security_clearance': 'none'
    }
    
    # Check compliance
    result = await guard.check_compliance(answer, source_passages, user_context)
    
    print(f"Compliance check: {'PASS' if result.is_compliant else 'FAIL'}")
    print(f"Action: {result.action_taken.value}")
    print(f"Redacted content: {result.redacted_content}")
    if result.violations:
        print(f"Violations: {result.violations}")


if __name__ == "__main__":
    asyncio.run(example_usage())
