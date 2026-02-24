"""
Quick Start Training Demo
Simple demonstration of how to train your Document Intelligence Orchestrator
"""

import asyncio
import sys
import logging
from pathlib import Path

# Add the project root to Python path
sys.path.append(str(Path(__file__).parent))

from training.document_trainer import KnowledgeBaseTrainer, EmbeddingTrainer


async def demo_training():
    """Demonstrate the training process with sample documents"""
    
    print("🎯 Document Intelligence Orchestrator - Training Demo")
    print("=" * 55)
    
    # Step 1: Setup
    print("\n📁 Setting up training configuration...")
    config = {
        "chunk_size": 300,  # Smaller chunks for demo
        "chunk_overlap": 30,
        "embedding_model": "all-MiniLM-L6-v2",  # Lightweight model
        "output_dir": "demo_knowledge_base",
        "fine_tune": False
    }
    
    # Create trainer
    trainer = KnowledgeBaseTrainer()
    trainer.config = config
    
    # Step 2: Check for sample documents
    sample_dir = Path("sample_documents")
    if not sample_dir.exists() or not list(sample_dir.glob("*.md")):
        print("❌ Sample documents not found!")
        print("   Creating sample documents...")
        sample_dir.mkdir(exist_ok=True)
        
        # Create a simple demo document
        demo_doc = sample_dir / "demo_policy.md"
        demo_doc.write_text("""
# Demo Company Policies

## Remote Work
Employees can work from home with manager approval.
Equipment is provided by the company.

## Vacation Policy
Employees get 15-20 vacation days per year.
Requests must be submitted 2 weeks in advance.

## Benefits
We offer health insurance, 401k matching, and flexible hours.
""")
        print("✅ Created demo document")
    
    # Step 3: Start training
    print(f"\n🔧 Training on documents in {sample_dir}...")
    
    try:
        result = await trainer.train_from_documents(str(sample_dir))
        
        print("\n🎉 Training completed successfully!")
        print(f"📊 Processed {result['total_documents']} documents")
        print(f"📝 Created {result['total_chunks']} chunks")
        print(f"💾 Knowledge base saved to: {result['output_directory']}")
        
        # Step 4: Test the trained system
        print("\n🧪 Testing retrieval system...")
        await test_retrieval(result['index_path'])
        
        return True
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        return False


async def test_retrieval(index_path: str):
    """Test the trained retrieval system"""
    
    test_queries = [
        "What is the remote work policy?",
        "How many vacation days do employees get?",
        "What benefits are offered?",
        "How do I request time off?",
        "What equipment does the company provide?"
    ]
    
    try:
        # Load the trained system
        trainer = EmbeddingTrainer()
        trainer.load_index(index_path)
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            results = trainer.search_similar_chunks(query, top_k=2)
            
            if results:
                chunk_id, score = results[0]
                print(f"   📄 Best match: {chunk_id[:12]}... (Score: {score:.3f})")
            else:
                print("   ❌ No results found")
                
    except Exception as e:
        print(f"❌ Retrieval test failed: {e}")


def setup_logging():
    """Setup basic logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(levelname)s: %(message)s'
    )


def main():
    """Run the demo"""
    setup_logging()
    
    print("Welcome to the Document Intelligence Orchestrator Training Demo!")
    print("\nThis demo will show you how to:")
    print("1. 📄 Process your documents into searchable chunks")
    print("2. 🧠 Generate embeddings for semantic search")
    print("3. 🗂️  Build a vector index for fast retrieval")
    print("4. 🔍 Test the trained system with queries")
    
    input("\nPress Enter to start the demo...")
    
    # Run the demo
    success = asyncio.run(demo_training())
    
    if success:
        print("\n" + "="*55)
        print("✅ Demo completed successfully!")
        print("\n📚 Next steps:")
        print("1. Replace sample documents with your actual documents")
        print("2. Adjust training_config.json for your needs")
        print("3. Run: python train_knowledge_base.py your_documents/")
        print("4. Update your web app to use the trained knowledge base")
        print("\n💡 Tip: The more documents you train on, the better the results!")
    else:
        print("\n❌ Demo failed. Check the error messages above.")


if __name__ == "__main__":
    main()
