"""
Configuration management for Document Intelligence Orchestrator
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
import os


@dataclass
class OrchestratorConfig:
    """Configuration settings for the orchestrator"""
    
    # Retrieval settings
    min_retrieval_candidates: int = 6
    top_passages: int = 5
    max_response_words: int = 180
    min_confidence_threshold: float = 0.6
    
    # Search settings
    use_hybrid_search: bool = True
    lexical_weight: float = 0.3
    vector_weight: float = 0.7
    
    # Reranking settings
    enable_reranking: bool = True
    rerank_model: str = "ms-marco-MiniLM-L-12-v2"
    max_rerank_candidates: int = 20
    
    # Synthesis settings
    max_context_tokens: int = 4000
    temperature: float = 0.1
    enable_citation_validation: bool = True
    
    # Compliance settings
    enable_compliance_checking: bool = True
    strict_mode: bool = False
    allowed_classification_levels: List[str] = field(default_factory=lambda: [
        "public", "internal", "confidential"
    ])
    
    # Repository settings
    approved_repositories: List[str] = field(default_factory=list)
    repository_weights: Dict[str, float] = field(default_factory=dict)
    
    # Caching settings
    enable_caching: bool = True
    cache_ttl_seconds: int = 3600
    max_cache_size: int = 1000
    
    # Logging settings
    log_level: str = "INFO"
    log_queries: bool = True
    log_responses: bool = True
    
    # API settings
    api_timeout_seconds: int = 30
    max_concurrent_requests: int = 10
    rate_limit_per_minute: int = 60
    
    @classmethod
    def from_file(cls, config_path: Path) -> 'OrchestratorConfig':
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                config_data = json.load(f)
            return cls(**config_data)
        except FileNotFoundError:
            # Return default config if file doesn't exist
            return cls()
        except Exception as e:
            raise ValueError(f"Error loading config from {config_path}: {e}")
    
    def to_file(self, config_path: Path) -> None:
        """Save configuration to JSON file"""
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert to dict and handle non-serializable types
        config_dict = {}
        for key, value in self.__dict__.items():
            if isinstance(value, Path):
                config_dict[key] = str(value)
            else:
                config_dict[key] = value
        
        try:
            with open(config_path, 'w') as f:
                json.dump(config_dict, f, indent=2)
        except Exception as e:
            # Silently fail if can't write config
            pass
    
    @classmethod
    def from_env(cls) -> 'OrchestratorConfig':
        """Load configuration from environment variables"""
        config = cls()
        
        # Override with environment variables if present
        env_mappings = {
            'MIN_RETRIEVAL_CANDIDATES': 'min_retrieval_candidates',
            'TOP_PASSAGES': 'top_passages',
            'MAX_RESPONSE_WORDS': 'max_response_words',
            'MIN_CONFIDENCE_THRESHOLD': 'min_confidence_threshold',
            'ENABLE_COMPLIANCE_CHECKING': 'enable_compliance_checking',
            'LOG_LEVEL': 'log_level',
            'API_TIMEOUT_SECONDS': 'api_timeout_seconds',
        }
        
        for env_var, attr_name in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                # Convert types appropriately
                if attr_name in ['min_retrieval_candidates', 'top_passages', 'max_response_words', 'api_timeout_seconds']:
                    setattr(config, attr_name, int(env_value))
                elif attr_name == 'min_confidence_threshold':
                    setattr(config, attr_name, float(env_value))
                elif attr_name == 'enable_compliance_checking':
                    setattr(config, attr_name, env_value.lower() in ['true', '1', 'yes'])
                else:
                    setattr(config, attr_name, env_value)
        
        return config
    
    def validate(self) -> List[str]:
        """Validate configuration settings"""
        errors = []
        
        if self.min_retrieval_candidates < 1:
            errors.append("min_retrieval_candidates must be at least 1")
        
        if self.top_passages < 1:
            errors.append("top_passages must be at least 1")
        
        if self.max_response_words < 10:
            errors.append("max_response_words must be at least 10")
        
        if not 0 <= self.min_confidence_threshold <= 1:
            errors.append("min_confidence_threshold must be between 0 and 1")
        
        if not 0 <= self.lexical_weight <= 1:
            errors.append("lexical_weight must be between 0 and 1")
        
        if not 0 <= self.vector_weight <= 1:
            errors.append("vector_weight must be between 0 and 1")
        
        if abs(self.lexical_weight + self.vector_weight - 1.0) > 0.01:
            errors.append("lexical_weight + vector_weight must equal 1.0")
        
        return errors


def get_default_config() -> OrchestratorConfig:
    """Get default configuration"""
    return OrchestratorConfig()


def load_config(config_path: Optional[Path] = None) -> OrchestratorConfig:
    """Load configuration from file, environment, or defaults"""
    
    if config_path and config_path.exists():
        return OrchestratorConfig.from_file(config_path)
    
    # Try environment variables
    config = OrchestratorConfig.from_env()
    
    # Validate configuration
    errors = config.validate()
    if errors:
        raise ValueError(f"Invalid configuration: {'; '.join(errors)}")
    
    return config
