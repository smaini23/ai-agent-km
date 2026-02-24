# Document Intelligence Orchestrator

A comprehensive enterprise AI system for knowledge management that provides accurate, cited, and compliant responses from approved organizational sources.

## 🚀 Quick Start

### Web UI (Recommended)
Launch the interactive chat interface:

```bash
# Windows
start_web_ui.bat

# Or using Python
python launch_web_ui.py

# Or manually
python -m uvicorn web_app:app --host 127.0.0.1 --port 8081 --reload
```

Then open your browser to: **http://127.0.0.1:8081**

### Command Line Interface
```bash
# Single query
python app.py --query "What is our remote work policy?"

# Interactive mode
python app.py --interactive

# Batch processing
python app.py --batch queries.txt
```

## 💻 Web UI Features

### Modern Chat Interface
- **Real-time Communication** - WebSocket-based instant messaging
- **Rich Responses** - Citations, confidence scores, and next actions
- **Quick Actions** - Pre-built queries for common tasks
- **Document Upload** - Attach files for context-specific queries
- **Chat History** - Persistent conversation management
- **Export Functionality** - Download chat sessions for records

### Enterprise Security
- **Session Management** - Secure user sessions
- **Access Control** - Role-based content filtering
- **Compliance Monitoring** - Real-time policy enforcement
- **Audit Logging** - Complete interaction tracking

## Overview

The Document Intelligence Orchestrator implements a multi-agent architecture that coordinates specialist services to deliver reliable, grounded answers from enterprise repositories. It follows strict grounding-first principles, ensuring all responses are backed by authoritative sources and meet enterprise compliance requirements.

## Key Features

### 🎯 **Grounding-First Approach**
- Never answers from parametric memory alone
- Always attempts retrieval from approved sources
- Provides confidence scores and source attribution

### 🏢 **Enterprise-Ready**
- Supports SharePoint, document repositories, SOPs, and policies
- Maintains organizational terminology and context
- Implements role-based access control and compliance checking

### 🔍 **Multi-Agent Architecture**
- **DocRetriever**: Hybrid lexical+vector search with enterprise filters
- **Reranker**: Cross-encoder reranking for improved relevance
- **QASynthesizer**: Hierarchical summarization with conflict resolution
- **Validator**: Factual consistency and attribution checking
- **ComplianceGuard**: PII detection, classification, and policy enforcement
- **Citations**: Professional citation formatting with page references

### 📊 **Decision Support**
- Intent classification (lookup, compare, procedure, policy, how-to, decision support)
- Structured responses with next best actions
- Confidence scoring with gap identification

### 🔒 **Security & Compliance**
- PII detection and redaction
- Data classification (Public, Internal, Confidential, Restricted, Top Secret)
- Export control validation
- Audit logging and access controls

## Architecture

```mermaid
graph TD
    A[User Query] --> B[Document Intelligence Orchestrator]
    B --> C[Intent Classification]
    B --> D[DocRetriever]
    B --> E[Reranker]
    B --> F[QASynthesizer]
    B --> G[Validator]
    B --> H[ComplianceGuard]
    B --> I[Citations]
    
    D --> J[Vector Search]
    D --> K[Lexical Search]
    D --> L[Enterprise Repositories]
    
    L --> M[SharePoint]
    L --> N[SOPs]
    L --> O[Policies]
    L --> P[Procedures]
    
    B --> Q[Structured Response]
    Q --> R[Answer + Citations]
    Q --> S[Confidence Score]
    Q --> T[Next Actions]
    Q --> U[Compliance Status]
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI_KM
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the system**
   ```bash
   # Create development configuration
   python app.py --dev
   
   # Or create production configuration
   python app.py --prod
   ```

## Quick Start

### Interactive Mode
```bash
python app.py --interactive
```

### Single Query
```bash
python app.py --query "What is the vacation policy for new employees?"
```

### Batch Processing
```bash
# Create a file with queries (one per line)
echo "What is the vacation policy?" > queries.txt
echo "How do I submit expenses?" >> queries.txt

python app.py --batch queries.txt
```

## Configuration

The system uses a hierarchical configuration approach:

### Development Configuration
```python
# Optimized for testing and debugging
config = {
    "max_response_words": 300,
    "min_confidence_threshold": 0.5,
    "enable_compliance_check": False,
    "log_level": "DEBUG"
}
```

### Production Configuration
```python
# Optimized for enterprise deployment
config = {
    "max_response_words": 180,
    "min_confidence_threshold": 0.75,
    "enable_compliance_check": True,
    "log_level": "INFO"
}
```

## Usage Examples

### Basic Query Processing
```python
from app import OrchestrationApp

app = OrchestrationApp()
result = await app.process_query("What is our remote work policy?")

print(f"Answer: {result['answer']}")
print(f"Confidence: {result['confidence']}")
print(f"Citations: {result['citations']}")
```

### With Context
```python
context = {
    "user_role": "manager",
    "department": "engineering",
    "security_clearance": "confidential"
}

result = await app.process_query("What are the security procedures?", context)
```

### Batch Processing
```python
queries = [
    "What is the vacation policy?",
    "How do I submit expenses?",
    "What are the security requirements?"
]

results = await app.batch_process_queries(queries, context)
```

## Core Procedure

The orchestrator follows a structured 6-step process for every query:

1. **Interpretation** → Classify intent (lookup, compare, procedure, policy, how-to, decision support)
2. **Plan** → Decide which agents to call and in what order
3. **Ground** → Retrieve ≥6 candidates; rerank to top 3–5 passages
4. **Synthesize** → Generate answer with organizational context and citations
5. **Validate** → Run consistency and safety checks
6. **Respond** → Return final answer with diagnostics

## Response Format

```json
{
  "answer": "Employees are entitled to 15 days of annual vacation...",
  "citations": ["[HR Policy Manual – page 15]"],
  "confidence": 0.85,
  "sources_used": ["/policies/hr/handbook.pdf"],
  "notable_gaps": [],
  "next_actions": [
    "Review cited sources for additional context",
    "Validate findings with subject matter experts"
  ],
  "intent_type": "policy",
  "processing_time": 1.23
}
```

## Agent Configuration

### DocRetriever
- Hybrid search combining vector and lexical approaches
- Supports filters by repository, author, date, document type
- Enterprise repository whitelisting

### Reranker
- Cross-encoder model for improved relevance
- Configurable score thresholds and explanation generation
- Batch processing support

### QASynthesizer
- Intent-aware answer generation
- Conflict detection and resolution
- Hierarchical summarization with deduplication

### Validator
- Factual consistency checking against sources
- Attribution validation for claims
- Style and tone validation for enterprise context

### ComplianceGuard
- PII detection and redaction
- Data classification and access control
- Export control validation
- Audit trail generation

## Compliance Features

### Data Classification Levels
- **Public**: No restrictions
- **Internal**: Employee access only
- **Confidential**: Requires authorization
- **Restricted**: Senior approval required
- **Top Secret**: Executive approval and audit

### PII Protection
- Email addresses → `[REDACTED EMAIL]`
- SSNs → `[REDACTED SSN]`
- Phone numbers → `[REDACTED PHONE]`
- Credit cards → `[REDACTED CREDIT CARD]`

### Access Control
Role-based filtering ensures users only access authorized information based on:
- Security clearance level
- Department affiliation
- Management hierarchy
- Need-to-know basis

## Monitoring & Logging

### Health Status
```bash
# Check system health
curl http://localhost:8000/health
```

### Audit Logging
All queries, responses, and access attempts are logged for compliance:
- User context and timestamp
- Sources accessed and citations generated
- Confidence scores and validation results
- Compliance actions taken

### Performance Metrics
- Query processing time
- Retrieval success rates
- Confidence score distributions
- Compliance violation rates

## Development

### Project Structure
```
AI_KM/
├── orchestrator/          # Main orchestrator logic
│   └── main.py
├── agents/               # Specialist agents
│   ├── doc_retriever.py
│   ├── reranker.py
│   ├── qa_synthesizer.py
│   ├── validator.py
│   ├── compliance_guard.py
│   └── citations.py
├── config/              # Configuration management
│   └── settings.py
├── tests/               # Unit and integration tests
├── app.py              # Main application entry point
└── requirements.txt    # Python dependencies
```

### Testing
```bash
# Run unit tests
python -m pytest tests/

# Run integration tests
python -m pytest tests/integration/

# Run with coverage
python -m pytest --cov=orchestrator --cov=agents tests/
```

### Adding New Agents
1. Create agent class inheriting from base patterns
2. Implement async methods for processing
3. Add configuration parameters to `config/settings.py`
4. Register agent in orchestrator initialization
5. Add tests for agent functionality

## Deployment

### Environment Variables
```bash
export ORCHESTRATOR_CONFIG_FILE="/path/to/config.json"
export ORCHESTRATOR_LOG_LEVEL="INFO"
export ORCHESTRATOR_LOG_FILE="/var/log/orchestrator.log"
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["python", "app.py", "--prod", "--interactive"]
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: document-intelligence-orchestrator
spec:
  replicas: 3
  selector:
    matchLabels:
      app: orchestrator
  template:
    metadata:
      labels:
        app: orchestrator
    spec:
      containers:
      - name: orchestrator
        image: orchestrator:latest
        ports:
        - containerPort: 8000
```

## Best Practices

### Query Formulation
- Be specific about the information needed
- Include relevant context (department, role, timeframe)
- Use organizational terminology when known

### Source Management
- Maintain current document versions
- Implement proper access controls
- Regular audit of approved repositories

### Response Validation
- Always review citations for accuracy
- Validate confidence scores against actual relevance
- Test edge cases and boundary conditions

### Security Considerations
- Regular updates to PII detection patterns
- Monitor and audit access patterns
- Implement proper data retention policies

## Troubleshooting

### Common Issues

**Low Confidence Scores**
- Check source document quality and relevance
- Verify search terms and query formulation
- Review retrieval parameters and thresholds

**Missing Citations**
- Ensure source documents have proper metadata
- Check citation formatting configuration
- Verify passage extraction and attribution logic

**Compliance Violations**
- Review data classification rules
- Update PII detection patterns
- Check user access permissions

**Performance Issues**
- Monitor query processing times
- Optimize retrieval parameters
- Consider caching frequently accessed documents

### Logs Analysis
```bash
# View recent errors
grep "ERROR" /var/log/orchestrator.log | tail -20

# Monitor query processing
grep "Processing query" /var/log/orchestrator.log | tail -10

# Check compliance actions
grep "Compliance" /var/log/orchestrator.log | tail -10
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes following the coding standards
4. Add tests for new functionality
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Code Standards
- Follow PEP 8 style guidelines
- Include docstrings for all public methods
- Add type hints for function parameters and returns
- Write unit tests for new functionality
- Update documentation for user-facing changes

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Review the troubleshooting guide
- Check the system health status

---

**Document Intelligence Orchestrator** - Transforming enterprise knowledge into actionable insights with confidence, compliance, and citations.
