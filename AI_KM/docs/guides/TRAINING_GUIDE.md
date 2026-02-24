# 🧠 Training Your Document Intelligence Orchestrator

## Overview

To train the models to retrieve information from your specific set of documents, you need to:

1. **Process documents** into searchable chunks
2. **Generate embeddings** for semantic understanding  
3. **Build vector indices** for fast retrieval
4. **Optionally fine-tune** models on your domain

## 🚀 Quick Start

### 1. Prepare Your Documents

Place your documents in a folder. Supported formats:
- `.pdf` - PDF documents
- `.docx/.doc` - Word documents  
- `.txt` - Plain text files
- `.md` - Markdown files
- `.xlsx/.csv` - Spreadsheets
- `.html` - Web pages
- `.pptx` - PowerPoint presentations

```bash
your_documents/
├── policies/
│   ├── hr_handbook.pdf
│   ├── security_policy.docx
│   └── remote_work.md
├── procedures/
│   ├── onboarding.pdf
│   └── expense_process.docx
└── manuals/
    ├── user_guide.pdf
    └── api_docs.md
```

### 2. Run Basic Training

```bash
# Simple training (recommended for first time)
python demo_training.py

# Train on your documents
python train_knowledge_base.py your_documents/

# Create custom configuration first
python train_knowledge_base.py --create-config
python train_knowledge_base.py your_documents/ --config training_config.json

# Test the trained system
python train_knowledge_base.py --test-only knowledge_base/index
```

### 3. Use Trained Model

Update your web app or orchestrator to use the trained knowledge base:

```python
from agents.doc_retriever import DocRetriever

# Initialize with trained knowledge base
retriever = DocRetriever(knowledge_base_path="knowledge_base/index")
```

## 📖 Detailed Training Process

### Step 1: Document Processing

The system automatically:
- **Extracts text** from various file formats
- **Splits into chunks** (default: 512 characters with 50 character overlap)
- **Preserves metadata** (title, author, page numbers, sections)
- **Handles tables and images** (configurable)

### Step 2: Embedding Generation

- Uses **Sentence Transformers** (default: `all-MiniLM-L6-v2`)
- Generates **384-dimensional vectors** for each chunk
- **Normalizes embeddings** for cosine similarity
- **Batches processing** for efficiency

### Step 3: Index Building

- Creates **FAISS index** for fast similarity search
- Builds **metadata mappings** for chunk lookup
- **Optimizes for memory** and search speed
- Saves **serialized index** to disk

## ⚙️ Configuration Options

### Training Configuration (`training_config.json`)

```json
{
  "chunk_size": 512,              // Characters per chunk
  "chunk_overlap": 50,            // Overlap between chunks
  "embedding_model": "all-MiniLM-L6-v2",  // Model name
  "output_dir": "knowledge_base", // Output directory
  "fine_tune": false,            // Enable fine-tuning
  
  "training_settings": {
    "batch_size": 32,
    "epochs": 3,
    "learning_rate": 2e-5
  },
  
  "retrieval_settings": {
    "top_k_candidates": 20,
    "similarity_threshold": 0.3,
    "rerank_top_k": 5
  }
}
```

### Recommended Settings

**Small Document Set (< 100 docs):**
```json
{
  "chunk_size": 300,
  "chunk_overlap": 30,
  "embedding_model": "all-MiniLM-L6-v2"
}
```

**Large Document Set (1000+ docs):**
```json
{
  "chunk_size": 512,
  "chunk_overlap": 50, 
  "embedding_model": "all-mpnet-base-v2"
}
```

**Technical Documentation:**
```json
{
  "chunk_size": 600,
  "chunk_overlap": 100,
  "embedding_model": "sentence-transformers/multi-qa-mpnet-base-dot-v1"
}
```

## 🎯 Advanced Fine-Tuning

### Creating Training Examples

For better domain-specific performance, create training examples:

```python
from training.document_trainer import TrainingExample

training_examples = [
    TrainingExample(
        query="What is our remote work policy?",
        positive_chunks=["chunk_id_1", "chunk_id_2"],  # Relevant chunks
        negative_chunks=["chunk_id_3", "chunk_id_4"]   # Irrelevant chunks
    ),
    # Add more examples...
]
```

### Fine-Tuning Process

```python
# Enable fine-tuning in config
config = {
    "fine_tune": True,
    "training_settings": {
        "batch_size": 16,
        "epochs": 3,
        "learning_rate": 2e-5,
        "warmup_steps": 100
    }
}

# Run training with examples
trainer = KnowledgeBaseTrainer()
result = await trainer.train_from_documents(
    "your_documents/",
    training_examples=training_examples
)
```

## 📊 Monitoring and Evaluation

### Training Metrics

The system tracks:
- **Processing time** per document
- **Chunk distribution** across documents  
- **Embedding quality** metrics
- **Index building** performance

### Testing Retrieval Quality

```python
# Test queries
test_queries = [
    "How do I submit expenses?",
    "What is the vacation policy?", 
    "Who do I contact for IT support?"
]

# Run evaluation
for query in test_queries:
    results = trained_retriever.search(query, top_k=5)
    print(f"Query: {query}")
    for result in results:
        print(f"  - {result['title']}: {result['score']:.3f}")
```

### Quality Indicators

Good retrieval should show:
- **High similarity scores** (> 0.6) for relevant documents
- **Diverse sources** in top results
- **Semantic understanding** (finding relevant docs even without exact keyword matches)

## 🔧 Troubleshooting

### Common Issues

**"No results found"**
- Reduce `similarity_threshold` in config
- Check if documents were processed correctly
- Try different embedding models

**"Poor retrieval quality"**
- Increase `chunk_overlap` for better context
- Use larger embedding models
- Add more training examples for fine-tuning

**"Out of memory errors"**
- Reduce `batch_size` in training settings
- Use smaller embedding models
- Process documents in smaller batches

**"Slow search performance"**
- Ensure FAISS index is properly built
- Consider using GPU for embedding generation
- Optimize chunk size and index parameters

### Performance Optimization

**For Large Document Sets:**
```python
# Use hierarchical indexing
config = {
    "use_hierarchical_index": True,
    "index_type": "IVF",  # Inverted File index
    "nlist": 100,         # Number of clusters
}
```

**For Real-time Updates:**
```python
# Incremental indexing
trainer.add_documents(new_documents)
trainer.update_index()
```

## 🎯 Best Practices

### Document Preparation
- ✅ Use consistent naming conventions
- ✅ Include metadata in document properties
- ✅ Remove duplicates and outdated versions
- ✅ Organize by topic/department

### Training Strategy  
- ✅ Start with a small, high-quality document set
- ✅ Test retrieval quality before scaling up
- ✅ Create domain-specific training examples
- ✅ Monitor and retrain periodically

### Deployment
- ✅ Version your trained models
- ✅ A/B test different configurations
- ✅ Monitor retrieval performance in production
- ✅ Set up automated retraining pipelines

## 📈 Scaling Up

### Enterprise Deployment

```bash
# Distributed training
python train_knowledge_base.py \
  --distributed \
  --gpu-count 4 \
  --batch-size 128 \
  large_document_collection/

# Multi-domain training
python train_knowledge_base.py \
  --domains "hr,legal,technical,sales" \
  --separate-indices \
  enterprise_docs/
```

### Continuous Learning

Set up pipelines for:
- **Automatic document ingestion** from SharePoint, file shares
- **Incremental model updates** as new documents arrive
- **A/B testing** of different model configurations
- **Performance monitoring** and alerting

---

**🚀 Ready to start?** Run `python demo_training.py` to see the system in action!
