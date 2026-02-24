"""
Simple Training Script for Document Intelligence Orchestrator
Run this script to train your models on your document collection
"""

import asyncio
import argparse
import logging
from pathlib import Path
import json
from datetime import datetime

from training.document_trainer import KnowledgeBaseTrainer, TrainingExample, EmbeddingTrainer


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('training.log'),
            logging.StreamHandler()
        ]
    )


def create_sample_training_config():
    """Create a sample training configuration file"""
    config = {
        "chunk_size": 512,
        "chunk_overlap": 50,
        "embedding_model": "all-MiniLM-L6-v2",
        "output_dir": "knowledge_base",
        "fine_tune": False,
        "supported_formats": [".pdf", ".docx", ".doc", ".txt", ".md", ".xlsx", ".csv", ".html", ".pptx"]
    }
    
    with open('training_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Sample training configuration created: training_config.json")
    print("   Edit this file to customize your training settings")


async def train_knowledge_base(document_dir: str, config_file: str = None):
    """Train the knowledge base from documents"""
    
    print("🚀 Starting Document Intelligence Orchestrator Training")
    print("=" * 60)
    
    # Validate document directory
    doc_path = Path(document_dir)
    if not doc_path.exists():
        print(f"❌ Document directory not found: {document_dir}")
        return False
    
    # Count documents
    supported_extensions = ['.pdf', '.docx', '.doc', '.txt', '.md', '.xlsx', '.csv', '.html', '.pptx']
    document_files = []
    for ext in supported_extensions:
        document_files.extend(doc_path.rglob(f"*{ext}"))
    
    if not document_files:
        print(f"❌ No supported documents found in {document_dir}")
        print(f"   Supported formats: {', '.join(supported_extensions)}")
        return False
    
    print(f"📁 Found {len(document_files)} documents to process:")
    for doc in document_files[:10]:  # Show first 10
        print(f"   📄 {doc.name}")
    if len(document_files) > 10:
        print(f"   ... and {len(document_files) - 10} more")
    
    try:
        # Initialize trainer
        trainer = KnowledgeBaseTrainer(config_file)
        
        # Start training
        start_time = datetime.now()
        print(f"\n🔧 Starting training at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        result = await trainer.train_from_documents(document_dir)
        
        # Training completed
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("\n🎉 Training Completed Successfully!")
        print("-" * 40)
        print(f"📊 Total Documents: {result['total_documents']}")
        print(f"📝 Total Chunks: {result['total_chunks']}")
        print(f"⏱️  Training Time: {duration:.2f} seconds")
        print(f"📁 Output Directory: {result['output_directory']}")
        print(f"🗂️  Index Path: {result['index_path']}")
        
        if result.get('model_path'):
            print(f"🤖 Fine-tuned Model: {result['model_path']}")
        
        print("\n✅ Your knowledge base is ready!")
        print("   You can now use the Document Intelligence Orchestrator to query your documents.")
        
        return True
        
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
        logging.error(f"Training error: {e}", exc_info=True)
        return False


async def test_retrieval(index_path: str, test_queries: list = None):
    """Test the trained retrieval system"""
    
    if test_queries is None:
        test_queries = [
            "What is our company policy?",
            "How do I submit a request?",
            "What are the requirements?",
            "Who should I contact for help?",
            "What is the process for approval?"
        ]
    
    print("\n🧪 Testing Retrieval System")
    print("=" * 40)
    
    try:
        # Load the trained model
        trainer = EmbeddingTrainer()
        trainer.load_index(index_path)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test {i}: {query}")
            print("-" * 30)
            
            results = trainer.search_similar_chunks(query, top_k=3)
            
            if results:
                for j, (chunk_id, similarity) in enumerate(results, 1):
                    print(f"   {j}. Chunk: {chunk_id[:12]}... (Score: {similarity:.3f})")
            else:
                print("   No results found")
        
        print("\n✅ Retrieval test completed!")
        
    except Exception as e:
        print(f"❌ Retrieval test failed: {str(e)}")
        logging.error(f"Retrieval test error: {e}", exc_info=True)


def main():
    """Main training script"""
    parser = argparse.ArgumentParser(
        description="Train Document Intelligence Orchestrator on your documents"
    )
    parser.add_argument(
        'documents', 
        help='Path to directory containing documents to train on'
    )
    parser.add_argument(
        '--config', '-c',
        help='Path to training configuration file',
        default=None
    )
    parser.add_argument(
        '--create-config',
        action='store_true',
        help='Create a sample training configuration file'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test retrieval system after training'
    )
    parser.add_argument(
        '--test-only',
        help='Test retrieval system using existing index (provide index path)'
    )
    
    args = parser.parse_args()
    
    setup_logging()
    
    # Create sample config if requested
    if args.create_config:
        create_sample_training_config()
        return
    
    # Test only mode
    if args.test_only:
        asyncio.run(test_retrieval(args.test_only))
        return
    
    # Run training
    success = asyncio.run(train_knowledge_base(args.documents, args.config))
    
    if success and args.test:
        # Test the trained system
        output_dir = "knowledge_base"  # Default from config
        if args.config:
            try:
                with open(args.config, 'r') as f:
                    config = json.load(f)
                    output_dir = config.get('output_dir', 'knowledge_base')
            except:
                pass
        
        index_path = f"{output_dir}/index"
        if Path(index_path).exists():
            asyncio.run(test_retrieval(index_path))


if __name__ == "__main__":
    main()
