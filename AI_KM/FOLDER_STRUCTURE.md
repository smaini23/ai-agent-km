# 📁 AI_KM - Folder Structure

**Last Updated:** February 17, 2026  
**Status:** ✅ Clean and Organized

---

## Root Directory (Clean)

```
AI_KM/
├── web_app.py                       # Main web application
├── launch_web_ui.py                 # Web UI launcher
├── app.py                           # CLI application
├── requirements.txt                 # Dependencies
├── README.md                        # Project overview
├── training_config.json             # Training configuration
│
├── Main Application Files:
│   ├── enterprise_chatbot.py        # Enterprise chatbot implementation
│   ├── intelligent_analyzer.py      # Query analysis
│   ├── simple_chatbot.py           # Simple chatbot version
│   ├── kb_trainer.py               # Knowledge base trainer
│   └── train_knowledge_base.py     # Training script
│
├── Launcher Scripts:
│   ├── start_web_ui.bat            # Windows launcher
│   └── start_web_ui.ps1            # PowerShell launcher
│
├── Core Folders:
│   ├── orchestrator/               # Main orchestration logic
│   ├── agents/                     # Specialist agents
│   ├── config/                     # Configuration files
│   ├── static/                     # Web UI static files
│   ├── templates/                  # Web UI templates
│   ├── training/                   # Training modules
│   └── .github/                    # GitHub configuration
│
├── Data Folders:
│   ├── knowledge_base/             # Vector store and indexes
│   ├── knowledgbase/               # Legacy knowledge base
│   ├── sample_documents/           # Sample docs for testing
│   └── extracted_images/           # Extracted images
│
└── Organized Documentation:
    ├── docs/                       # All documentation
    ├── tests/                      # Test files
    ├── scripts/                    # Utility scripts
    └── backups/                    # Backup versions
```

---

## Documentation Structure

### docs/fixes/
Bug fixes and improvements:
- Image extraction fixes
- Content extraction enhancements
- Formatting improvements
- Query handling fixes

### docs/features/
Feature documentation:
- Feature parity tracking
- Chatbot comparisons
- New capabilities

### docs/architecture/
System design:
- Generative AI architecture
- Intelligent analyzer documentation
- System design patterns

### docs/guides/
User guides:
- Quick start guide
- Testing guide
- Training guide
- Delivery summary

### docs/
General documentation:
- Prompts and system prompts
- Enterprise documentation
- Compliance guides

---

## Scripts Structure

### scripts/demos/
Demo and quick test scripts:
- demo_training.py
- demo_web_ui.py
- quick_test.py
- quick_train.py
- formatting_showcase.py

### scripts/utilities/
Utility scripts:
- document_extractor.py
- image_extractor.py
- simple_extractor.py
- new_format_response.py
- fix_chatbot.py

---

## Tests Structure

### tests/
Comprehensive test suite:
- test_enterprise_chatbot.py
- test_fixes.py
- test_formatting.py
- test_image_integration.py
- test_inventory_query.py
- And more...

---

## Backups Structure

### backups/old_versions/
Legacy and broken versions:
- Old chatbot implementations
- Deprecated apps
- Test HTML files

---

## Key Application Files (Root)

### Main Applications
- `web_app.py` - FastAPI-based web application with WebSocket chat
- `launch_web_ui.py` - Launcher script with auto-browser opening
- `app.py` - Command-line interface
- `enterprise_chatbot.py` - Enterprise chatbot core logic
- `intelligent_analyzer.py` - Query analysis and intent detection

### Training & Knowledge Base
- `train_knowledge_base.py` - Main training script
- `kb_trainer.py` - Knowledge base trainer
- `training_config.json` - Training configuration

### Core Modules
- `orchestrator/` - Document intelligence orchestrator
- `agents/` - Specialized AI agents (retriever, reranker, etc.)
- `config/` - Configuration management

---

## Benefits of This Organization

✅ **Clean Root** - Only essential application files and launchers  
✅ **Organized Docs** - All documentation categorized by type  
✅ **Separated Tests** - Clear separation of test files  
✅ **Utility Scripts** - Easy to find demos and utilities  
✅ **Backup Safety** - Old versions preserved but out of the way  
✅ **Easy Navigation** - Clear structure for new developers  

---

## Migration Notes

All files have been moved while preserving:
- ✅ Functionality intact
- ✅ Import paths preserved (where applicable)
- ✅ Configuration references maintained
- ✅ No breaking changes to core application

The reorganization improves maintainability without affecting runtime behavior.
