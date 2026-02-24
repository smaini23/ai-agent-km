"""
Configuration management for the Document Intelligence Orchestrator
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import os
import json
import logging


class LogLevel(Enum):
    """Logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class RetrieverConfig:
    """Configuration for document retriever"""
    min_candidates: int = 6
    vector_model: str = "text-embedding-ada-002"
    lexical_weight: float = 0.3
    vector_weight: float = 0.7
    max_tokens: int = 512
    similarity_threshold: float = 0.5
    approved_repositories: List[str] = None
    
    def __post_init__(self):
        if self.approved_repositories is None:
            self.approved_repositories = [
                "/enterprise/sharepoint",
                "/enterprise/docs",
                "/enterprise/sop",
                "/enterprise/policies",
                "/enterprise/procedures"
            ]


@dataclass
class RerankerConfig:
    """Configuration for reranker"""
    model_name: str = "ms-marco-MiniLM-L-12-v2"
    top_k: int = 5
    score_threshold: float = 0.1
    max_input_length: int = 512
    batch_size: int = 32
    explain_scores: bool = False


@dataclass
class SynthesizerConfig:
    """Configuration for QA synthesizer"""
    max_words: int = 180
    min_confidence: float = 0.6
    citation_style: str = "[{title} – {location}]"
    enable_conflict_detection: bool = True
    prefer_authoritative: bool = True
    dedup_similarity_threshold: float = 0.85


@dataclass
class ValidatorConfig:
    """Configuration for validator"""
    min_confidence_threshold: float = 0.7
    consistency_weight: float = 0.4
    attribution_weight: float = 0.3
    style_weight: float = 0.3
    require_citations: bool = True
    executive_tone: bool = True


@dataclass
class ComplianceConfig:
    """Configuration for compliance guard"""
    enable_pii_detection: bool = True
    enable_classification: bool = True
    enable_export_control: bool = True
    default_classification: str = "internal"
    audit_all_access: bool = True
    redaction_marker: str = "[REDACTED]"


@dataclass
class OrchestratorConfig:
    """Main orchestrator configuration"""
    # Core settings
    max_response_words: int = 180
    min_confidence_threshold: float = 0.7
    enable_compliance_check: bool = True
    processing_timeout: int = 30
    
    # Component configurations
    retriever: RetrieverConfig = None
    reranker: RerankerConfig = None
    synthesizer: SynthesizerConfig = None
    validator: ValidatorConfig = None
    compliance: ComplianceConfig = None
    
    # Logging
    log_level: LogLevel = LogLevel.INFO
    log_file: Optional[str] = None
    
    # Enterprise settings
    organization_name: str = "Enterprise"
    citation_format: str = "[{title} – {location}]"
    enable_audit_log: bool = True
    
    def __post_init__(self):
        if self.retriever is None:
            self.retriever = RetrieverConfig()
        if self.reranker is None:
            self.reranker = RerankerConfig()
        if self.synthesizer is None:
            self.synthesizer = SynthesizerConfig()
        if self.validator is None:
            self.validator = ValidatorConfig()
        if self.compliance is None:
            self.compliance = ComplianceConfig()


class ConfigManager:
    """Manages configuration loading and validation"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        self.config_path = config_path or self._get_default_config_path()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path"""
        return os.path.join(os.path.dirname(__file__), "orchestrator_config.json")
    
    def load_config(self, config_file: Optional[str] = None) -> OrchestratorConfig:
        """Load configuration from file or create default"""
        
        config_file = config_file or self.config_path
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config_dict = json.load(f)
                
                config = self._dict_to_config(config_dict)
                self.logger.info(f"Loaded configuration from {config_file}")
                return config
                
            except Exception as e:
                self.logger.error(f"Error loading config from {config_file}: {e}")
                self.logger.info("Using default configuration")
                return OrchestratorConfig()
        else:
            self.logger.info(f"Config file {config_file} not found, using defaults")
            return OrchestratorConfig()
    
    def save_config(self, config: OrchestratorConfig, config_file: Optional[str] = None) -> bool:
        """Save configuration to file"""
        
        config_file = config_file or self.config_path
        
        try:
            config_dict = self._config_to_dict(config)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(config_file), exist_ok=True)
            
            with open(config_file, 'w') as f:
                json.dump(config_dict, f, indent=2, default=str)
            
            self.logger.info(f"Saved configuration to {config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving config to {config_file}: {e}")
            return False
    
    def _config_to_dict(self, config: OrchestratorConfig) -> Dict[str, Any]:
        """Convert configuration object to dictionary"""
        
        config_dict = {}
        
        # Main config fields
        config_dict.update({
            'max_response_words': config.max_response_words,
            'min_confidence_threshold': config.min_confidence_threshold,
            'enable_compliance_check': config.enable_compliance_check,
            'processing_timeout': config.processing_timeout,
            'log_level': config.log_level.value,
            'log_file': config.log_file,
            'organization_name': config.organization_name,
            'citation_format': config.citation_format,
            'enable_audit_log': config.enable_audit_log
        })
        
        # Component configurations
        config_dict['retriever'] = asdict(config.retriever)
        config_dict['reranker'] = asdict(config.reranker)
        config_dict['synthesizer'] = asdict(config.synthesizer)
        config_dict['validator'] = asdict(config.validator)
        config_dict['compliance'] = asdict(config.compliance)
        
        return config_dict
    
    def _dict_to_config(self, config_dict: Dict[str, Any]) -> OrchestratorConfig:
        """Convert dictionary to configuration object"""
        
        # Extract component configs
        retriever_dict = config_dict.pop('retriever', {})
        reranker_dict = config_dict.pop('reranker', {})
        synthesizer_dict = config_dict.pop('synthesizer', {})
        validator_dict = config_dict.pop('validator', {})
        compliance_dict = config_dict.pop('compliance', {})
        
        # Convert log level
        if 'log_level' in config_dict:
            config_dict['log_level'] = LogLevel(config_dict['log_level'])
        
        # Create component configurations
        retriever_config = RetrieverConfig(**retriever_dict)
        reranker_config = RerankerConfig(**reranker_dict)
        synthesizer_config = SynthesizerConfig(**synthesizer_dict)
        validator_config = ValidatorConfig(**validator_dict)
        compliance_config = ComplianceConfig(**compliance_dict)
        
        # Create main configuration
        config = OrchestratorConfig(
            retriever=retriever_config,
            reranker=reranker_config,
            synthesizer=synthesizer_config,
            validator=validator_config,
            compliance=compliance_config,
            **config_dict
        )
        
        return config
    
    def validate_config(self, config: OrchestratorConfig) -> List[str]:
        """Validate configuration and return list of issues"""
        
        issues = []
        
        # Validate main config
        if config.max_response_words <= 0:
            issues.append("max_response_words must be positive")
        
        if not 0 <= config.min_confidence_threshold <= 1:
            issues.append("min_confidence_threshold must be between 0 and 1")
        
        if config.processing_timeout <= 0:
            issues.append("processing_timeout must be positive")
        
        # Validate retriever config
        if config.retriever.min_candidates <= 0:
            issues.append("retriever.min_candidates must be positive")
        
        if not 0 <= config.retriever.similarity_threshold <= 1:
            issues.append("retriever.similarity_threshold must be between 0 and 1")
        
        if not config.retriever.approved_repositories:
            issues.append("retriever.approved_repositories cannot be empty")
        
        # Validate reranker config
        if config.reranker.top_k <= 0:
            issues.append("reranker.top_k must be positive")
        
        if config.reranker.max_input_length <= 0:
            issues.append("reranker.max_input_length must be positive")
        
        # Validate synthesizer config
        if config.synthesizer.max_words <= 0:
            issues.append("synthesizer.max_words must be positive")
        
        if not 0 <= config.synthesizer.min_confidence <= 1:
            issues.append("synthesizer.min_confidence must be between 0 and 1")
        
        # Validate validator config
        if not 0 <= config.validator.min_confidence_threshold <= 1:
            issues.append("validator.min_confidence_threshold must be between 0 and 1")
        
        weights_sum = (config.validator.consistency_weight + 
                      config.validator.attribution_weight + 
                      config.validator.style_weight)
        if abs(weights_sum - 1.0) > 0.01:
            issues.append("validator weights must sum to 1.0")
        
        return issues
    
    def create_development_config(self) -> OrchestratorConfig:
        """Create configuration optimized for development"""
        
        return OrchestratorConfig(
            max_response_words=300,  # Longer responses for debugging
            min_confidence_threshold=0.5,  # Lower threshold for testing
            enable_compliance_check=False,  # Disable for faster iteration
            processing_timeout=60,  # Longer timeout for debugging
            
            retriever=RetrieverConfig(
                min_candidates=3,  # Fewer candidates for faster testing
                similarity_threshold=0.3  # Lower threshold for more results
            ),
            
            reranker=RerankerConfig(
                top_k=3,
                explain_scores=True  # Enable explanations for debugging
            ),
            
            synthesizer=SynthesizerConfig(
                max_words=300,
                min_confidence=0.4,
                enable_conflict_detection=False  # Disable for simpler testing
            ),
            
            validator=ValidatorConfig(
                min_confidence_threshold=0.5
            ),
            
            compliance=ComplianceConfig(
                enable_pii_detection=False,  # Disable for development
                enable_classification=False,
                enable_export_control=False
            ),
            
            log_level=LogLevel.DEBUG,
            enable_audit_log=False  # Disable audit logging for development
        )
    
    def create_production_config(self) -> OrchestratorConfig:
        """Create configuration optimized for production"""
        
        return OrchestratorConfig(
            max_response_words=180,
            min_confidence_threshold=0.75,
            enable_compliance_check=True,
            processing_timeout=30,
            
            retriever=RetrieverConfig(
                min_candidates=8,  # More candidates for better quality
                similarity_threshold=0.6  # Higher threshold for precision
            ),
            
            reranker=RerankerConfig(
                top_k=5,
                explain_scores=False  # Disable for performance
            ),
            
            synthesizer=SynthesizerConfig(
                max_words=180,
                min_confidence=0.7,
                enable_conflict_detection=True
            ),
            
            validator=ValidatorConfig(
                min_confidence_threshold=0.7,
                require_citations=True
            ),
            
            compliance=ComplianceConfig(
                enable_pii_detection=True,
                enable_classification=True,
                enable_export_control=True,
                audit_all_access=True
            ),
            
            log_level=LogLevel.INFO,
            log_file="/var/log/orchestrator.log",
            enable_audit_log=True
        )


# Global configuration instance
_config_manager = None

def get_config_manager() -> ConfigManager:
    """Get global configuration manager instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager

def load_config(config_file: Optional[str] = None) -> OrchestratorConfig:
    """Load configuration (convenience function)"""
    return get_config_manager().load_config(config_file)

def save_config(config: OrchestratorConfig, config_file: Optional[str] = None) -> bool:
    """Save configuration (convenience function)"""
    return get_config_manager().save_config(config, config_file)


# Example usage
if __name__ == "__main__":
    # Create and save a development configuration
    manager = ConfigManager()
    
    dev_config = manager.create_development_config()
    manager.save_config(dev_config, "dev_config.json")
    print("Created development configuration")
    
    prod_config = manager.create_production_config()
    manager.save_config(prod_config, "prod_config.json")
    print("Created production configuration")
    
    # Validate configuration
    issues = manager.validate_config(dev_config)
    if issues:
        print(f"Configuration issues: {issues}")
    else:
        print("Configuration is valid")
