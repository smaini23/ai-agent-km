"""
Main application entry point for the Document Intelligence Orchestrator
"""

import asyncio
import logging
import sys
from typing import Dict, Any, Optional
import argparse
from datetime import datetime

from orchestrator.main import DocumentIntelligenceOrchestrator, OrchestratorConfig
from config.settings import ConfigManager, LogLevel


class OrchestrationApp:
    """Main application class for the Document Intelligence Orchestrator"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config(config_file)
        self.orchestrator = None
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize orchestrator
        self._initialize_orchestrator()
    
    def _setup_logging(self):
        """Setup logging configuration"""
        
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        # Configure root logger
        logging.basicConfig(
            level=getattr(logging, self.config.log_level.value),
            format=log_format,
            handlers=[
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Add file handler if specified
        if self.config.log_file:
            file_handler = logging.FileHandler(self.config.log_file)
            file_handler.setFormatter(logging.Formatter(log_format))
            logging.getLogger().addHandler(file_handler)
    
    def _initialize_orchestrator(self):
        """Initialize the document intelligence orchestrator"""
        
        try:
            # Validate configuration
            issues = self.config_manager.validate_config(self.config)
            if issues:
                self.logger.error(f"Configuration validation failed: {issues}")
                sys.exit(1)
            
            # Create orchestrator
            self.orchestrator = DocumentIntelligenceOrchestrator(self.config)
            self.logger.info("Document Intelligence Orchestrator initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize orchestrator: {e}")
            sys.exit(1)
    
    async def process_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a user query through the orchestrator"""
        
        if not self.orchestrator:
            raise RuntimeError("Orchestrator not initialized")
        
        self.logger.info(f"Processing query: {query[:100]}...")
        
        try:
            # Add timestamp to context
            if context is None:
                context = {}
            context['timestamp'] = datetime.now().isoformat()
            context['app_version'] = "1.0.0"
            
            # Process query
            response = await self.orchestrator.process_query(query, context)
            
            self.logger.info(f"Query processed successfully. Confidence: {response.confidence:.3f}")
            
            # Convert to dictionary for JSON serialization
            return {
                'answer': response.answer,
                'citations': response.citations,
                'confidence': response.confidence,
                'sources_used': response.sources_used,
                'notable_gaps': response.notable_gaps,
                'next_actions': response.next_actions,
                'intent_type': response.intent_type.value,
                'processing_time': response.processing_time,
                'timestamp': context['timestamp']
            }
            
        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            return {
                'answer': "I encountered an error while processing your request. Please try again or contact support.",
                'citations': [],
                'confidence': 0.0,
                'sources_used': [],
                'notable_gaps': [f"System error: {str(e)}"],
                'next_actions': [
                    "Retry the query",
                    "Contact technical support",
                    "Check system logs for details"
                ],
                'intent_type': "lookup",
                'processing_time': 0.0,
                'timestamp': datetime.now().isoformat(),
                'error': True
            }
    
    async def batch_process_queries(self, queries: list, context: Optional[Dict[str, Any]] = None) -> list:
        """Process multiple queries in batch"""
        
        self.logger.info(f"Processing batch of {len(queries)} queries")
        
        tasks = []
        for i, query in enumerate(queries):
            query_context = context.copy() if context else {}
            query_context['batch_index'] = i
            query_context['batch_size'] = len(queries)
            
            task = self.process_query(query, query_context)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions in batch results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"Error in batch query {i}: {result}")
                processed_results.append({
                    'answer': f"Error processing query {i+1}: {str(result)}",
                    'citations': [],
                    'confidence': 0.0,
                    'sources_used': [],
                    'notable_gaps': [f"Batch processing error: {str(result)}"],
                    'next_actions': ["Retry individual query", "Contact support"],
                    'intent_type': "lookup",
                    'processing_time': 0.0,
                    'timestamp': datetime.now().isoformat(),
                    'error': True,
                    'batch_index': i
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get system health status"""
        
        return {
            'status': 'healthy' if self.orchestrator else 'unhealthy',
            'timestamp': datetime.now().isoformat(),
            'version': "1.0.0",
            'config_valid': len(self.config_manager.validate_config(self.config)) == 0,
            'components': {
                'orchestrator': self.orchestrator is not None,
                'retriever': True,  # Would check actual component health
                'reranker': True,
                'synthesizer': True,
                'validator': True,
                'compliance_guard': self.config.enable_compliance_check,
                'citations': True
            },
            'configuration': {
                'max_response_words': self.config.max_response_words,
                'min_confidence_threshold': self.config.min_confidence_threshold,
                'compliance_enabled': self.config.enable_compliance_check,
                'log_level': self.config.log_level.value
            }
        }
    
    def update_config(self, config_updates: Dict[str, Any]) -> bool:
        """Update configuration at runtime"""
        
        try:
            # Apply updates to current config
            for key, value in config_updates.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                else:
                    self.logger.warning(f"Unknown configuration key: {key}")
            
            # Validate updated config
            issues = self.config_manager.validate_config(self.config)
            if issues:
                self.logger.error(f"Invalid configuration updates: {issues}")
                return False
            
            # Reinitialize orchestrator with new config
            self.orchestrator = DocumentIntelligenceOrchestrator(self.config)
            
            self.logger.info("Configuration updated successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update configuration: {e}")
            return False


async def interactive_mode(app: OrchestrationApp):
    """Run the application in interactive mode"""
    
    print(f"\n=== {app.config.organization_name} Document Intelligence Orchestrator ===")
    print("Interactive mode - Type 'quit' to exit, 'help' for commands\n")
    
    while True:
        try:
            query = input("Query: ").strip()
            
            if not query:
                continue
            
            if query.lower() == 'quit':
                print("Goodbye!")
                break
            
            if query.lower() == 'help':
                print("\nAvailable commands:")
                print("  help    - Show this help")
                print("  status  - Show system status")
                print("  config  - Show current configuration")
                print("  quit    - Exit the application")
                print("  <query> - Process a knowledge query\n")
                continue
            
            if query.lower() == 'status':
                status = app.get_health_status()
                print(f"\nSystem Status: {status['status']}")
                print(f"Components healthy: {all(status['components'].values())}")
                print(f"Configuration valid: {status['config_valid']}\n")
                continue
            
            if query.lower() == 'config':
                print(f"\nCurrent Configuration:")
                print(f"  Max response words: {app.config.max_response_words}")
                print(f"  Min confidence: {app.config.min_confidence_threshold}")
                print(f"  Compliance enabled: {app.config.enable_compliance_check}")
                print(f"  Log level: {app.config.log_level.value}\n")
                continue
            
            # Process the query
            print("Processing query...")
            result = await app.process_query(query)
            
            # Display results
            print(f"\n{'='*60}")
            print("ANSWER:")
            print(f"{result['answer']}")
            
            if result['citations']:
                print(f"\nCITATIONS:")
                for citation in result['citations']:
                    print(f"  {citation}")
            
            print(f"\nCONFIDENCE: {result['confidence']:.2f}")
            print(f"PROCESSING TIME: {result['processing_time']:.2f}s")
            print(f"INTENT: {result['intent_type']}")
            
            if result['next_actions']:
                print(f"\nNEXT BEST ACTIONS:")
                for action in result['next_actions']:
                    print(f"  • {action}")
            
            if result['notable_gaps']:
                print(f"\nNOTABLE GAPS:")
                for gap in result['notable_gaps']:
                    print(f"  • {gap}")
            
            print(f"{'='*60}\n")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


def main():
    """Main entry point"""
    
    parser = argparse.ArgumentParser(description='Document Intelligence Orchestrator')
    parser.add_argument('--config', '-c', help='Configuration file path')
    parser.add_argument('--query', '-q', help='Single query to process')
    parser.add_argument('--batch', '-b', help='File containing queries to process in batch')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    parser.add_argument('--dev', action='store_true', help='Use development configuration')
    parser.add_argument('--prod', action='store_true', help='Use production configuration')
    
    args = parser.parse_args()
    
    # Determine configuration
    config_file = None
    if args.dev:
        config_manager = ConfigManager()
        config = config_manager.create_development_config()
        config_manager.save_config(config, "dev_config.json")
        config_file = "dev_config.json"
    elif args.prod:
        config_manager = ConfigManager()
        config = config_manager.create_production_config()
        config_manager.save_config(config, "prod_config.json")
        config_file = "prod_config.json"
    else:
        config_file = args.config
    
    # Initialize application
    app = OrchestrationApp(config_file)
    
    async def run_app():
        if args.query:
            # Single query mode
            result = await app.process_query(args.query)
            print(f"Answer: {result['answer']}")
            print(f"Confidence: {result['confidence']:.3f}")
            if result['citations']:
                print(f"Citations: {', '.join(result['citations'])}")
        
        elif args.batch:
            # Batch processing mode
            try:
                with open(args.batch, 'r') as f:
                    queries = [line.strip() for line in f if line.strip()]
                
                results = await app.batch_process_queries(queries)
                
                print(f"Processed {len(results)} queries:")
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. {result['answer']} (confidence: {result['confidence']:.3f})")
            
            except FileNotFoundError:
                print(f"Batch file not found: {args.batch}")
            except Exception as e:
                print(f"Error processing batch: {e}")
        
        elif args.interactive:
            # Interactive mode
            await interactive_mode(app)
        
        else:
            # Default to interactive mode
            await interactive_mode(app)
    
    # Run the application
    try:
        asyncio.run(run_app())
    except KeyboardInterrupt:
        print("\nShutdown requested")
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
