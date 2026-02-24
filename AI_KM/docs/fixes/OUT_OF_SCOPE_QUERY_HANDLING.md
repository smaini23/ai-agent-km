# Out-of-Scope Query Handling

## Problem Statement

The current chatbot returns generic/non-contextual responses when users ask questions that are outside the knowledge base scope.

### Example Query:
```
"Are there center-level policies that differ by brand regarding minimum acceptable 
viability or authorization steps (fax-back equivalents), and how does that influence 
your product preference in time-sensitive situations?"
```

### Current Behavior:
- Searches for keywords: "policies", "brand", "viability", "authorization"
- Finds no matching documents
- Returns: "I found relevant documents but couldn't extract specific information."

### Expected Behavior:
The chatbot should:
1. Detect that the query is outside the knowledge domain
2. Provide a helpful message indicating what topics ARE covered
3. Suggest alternative queries or resources

## Root Cause Analysis

### Knowledge Base Scope

**Current Contents (8 documents):**
- ✅ Yescarta manufacturing/quality documents
- ✅ EFRM (Electronic Final Release Memorandum)
- ✅ Certificate of Conformance
- ✅ Environmental Monitoring reports
- ✅ CQA (Comprehensive Quality Assessment)
- ✅ IT infrastructure data
- ✅ Cost analysis presentations

**Query Asks About:**
- ❌ Center-level authorization policies
- ❌ Brand comparison criteria
- ❌ Viability acceptance thresholds
- ❌ Fax-back procedures
- ❌ Product selection workflows

**Mismatch**: Query topics don't exist in knowledge base

### Why It Happens

The rule-based system:
1. **Extracts keywords** from query
2. **Searches documents** for matching terms
3. **Finds no matches** (score = 0 or very low)
4. **Returns fallback** to generic documents or error message

## Recommended Solutions

### Solution 1: Enhanced Fallback Response

Add intelligent detection when NO relevant documents are found:

```python
def _format_general_response(self, documents, query):
    """Format general query response with out-of-scope detection"""
    
    if not documents or all(doc.get('similarity_score', 0) < 5 for doc in documents):
        # Analyze query to detect out-of-scope topics
        out_of_scope_keywords = [
            'policy', 'policies', 'authorization', 'approval',
            'center-level', 'hospital', 'clinic', 'institution',
            'brand preference', 'product selection', 'comparison',
            'fax-back', 'workflow', 'procedure'
        ]
        
        query_lower = query.lower()
        if any(keyword in query_lower for keyword in out_of_scope_keywords):
            return {
                "response": self._build_out_of_scope_message(query),
                "confidence": 0.0,
                "sources": [],
                "grounding": []
            }
    
    # ... existing logic ...

def _build_out_of_scope_message(self, query):
    """Build helpful message for out-of-scope queries"""
    
    html = """
    <div style="font-family: Arial, sans-serif; padding: 20px;">
        <h2 style="color: #dc3545;">⚠️ Query Outside Knowledge Base Scope</h2>
        
        <p style="color: #6c757d; font-size: 16px; line-height: 1.6;">
            Your question appears to be about topics not currently covered in my knowledge base.
        </p>
        
        <div style="background: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #856404; margin-top: 0;">What I Can Help With:</h3>
            <ul style="color: #856404; line-height: 1.8;">
                <li><strong>Yescarta Product Information</strong> - Manufacturing, quality, certifications</li>
                <li><strong>Certificate of Conformance</strong> - Batch-specific COC reports</li>
                <li><strong>Quality Assessments</strong> - CQA reports and findings</li>
                <li><strong>Environmental Monitoring</strong> - Lot-related monitoring reports</li>
                <li><strong>Item Status</strong> - On-hand inventory and release status</li>
            </ul>
        </div>
        
        <h3 style="color: #007acc;">💡 Suggested Queries:</h3>
        <div style="display: grid; gap: 10px; margin: 15px 0;">
            <div style="padding: 12px; background: #e7f3ff; border-radius: 8px; border-left: 3px solid #007acc;">
                "Tell me about CQA for Yescarta"
            </div>
            <div style="padding: 12px; background: #e7f3ff; border-radius: 8px; border-left: 3px solid #007acc;">
                "What is the Certificate of Conformance for batch 767577216-01?"
            </div>
            <div style="padding: 12px; background: #e7f3ff; border-radius: 8px; border-left: 3px solid #007acc;">
                "Show me environmental monitoring results for Yescarta"
            </div>
        </div>
        
        <div style="background: #d1ecf1; padding: 15px; border-left: 4px solid #17a2b8; border-radius: 5px; margin-top: 20px;">
            <p style="color: #0c5460; margin: 0;">
                <strong>ℹ️ For policy, authorization, or procedural questions:</strong><br>
                Please contact your Quality Assurance team or consult your organization's 
                Standard Operating Procedures (SOPs).
            </p>
        </div>
    </div>
    """
    
    return html
```

### Solution 2: Knowledge Base Expansion

To handle policy queries, add these document types:

**Required Documents:**
1. **Authorization SOPs**
   - Center-level approval workflows
   - Fax-back procedures
   - Authorization hierarchies

2. **Product Selection Guidelines**
   - Brand comparison criteria
   - Viability acceptance thresholds
   - Time-sensitive decision matrices

3. **Policy Documents**
   - Center-specific policies
   - Regulatory compliance guidelines
   - Quality acceptance criteria

**How to Add:**
```powershell
# 1. Place documents in knowledge_base folder
Copy-Item "path\to\Authorization_SOP.pdf" -Destination "knowledge_base\"
Copy-Item "path\to\Product_Selection_Policy.pdf" -Destination "knowledge_base\"

# 2. Rebuild knowledge base
.\.venv\Scripts\python.exe build_knowledge_base.py
```

### Solution 3: Intent Classification Enhancement

Enhance the query analyzer to detect policy/procedural questions:

```python
# In intelligent_query_analyzer.py

POLICY_KEYWORDS = [
    'policy', 'policies', 'procedure', 'workflow',
    'authorization', 'approval', 'permission',
    'center-level', 'institution', 'hospital',
    'brand comparison', 'product selection'
]

def analyze_query(self, query: str) -> Dict[str, Any]:
    """Enhanced with out-of-scope detection"""
    
    analysis = {
        'entities': {},
        'intent': None,
        'search_keywords': [],
        'is_in_scope': True,  # NEW
        'scope_type': 'manufacturing'  # NEW
    }
    
    # Check for out-of-scope policy queries
    query_lower = query.lower()
    policy_matches = sum(1 for kw in POLICY_KEYWORDS if kw in query_lower)
    
    if policy_matches >= 2:  # Multiple policy keywords
        analysis['is_in_scope'] = False
        analysis['scope_type'] = 'policy_procedural'
        analysis['intent'] = 'out_of_scope_policy'
    
    # ... rest of analysis ...
    
    return analysis
```

### Solution 4: Smart Suggestions

When no documents match, suggest related queries:

```python
def _suggest_related_queries(self, query):
    """Suggest queries based on partial keyword matches"""
    
    suggestions = []
    
    # If query mentions "brand" or "product", suggest product queries
    if any(word in query.lower() for word in ['brand', 'product', 'yescarta']):
        suggestions.extend([
            "Tell me about CQA for Yescarta",
            "What are the quality specifications for Yescarta?"
        ])
    
    # If query mentions "authorization" or "approval", suggest status queries
    if any(word in query.lower() for word in ['authorization', 'approval', 'release']):
        suggestions.extend([
            "What is the release status for batch 767577216-01?",
            "Show me QP Physician Release information"
        ])
    
    # If query mentions "viability", suggest quality queries
    if 'viability' in query.lower():
        suggestions.extend([
            "Show me Certificate of Conformance reports",
            "What are the quality assessment results?"
        ])
    
    return suggestions
```

## Implementation Recommendations

### Immediate Action (Quick Fix):

**Update `_format_general_response()` in enterprise_chatbot.py:**

Add this check at the beginning:

```python
def _format_general_response(self, documents, query):
    """Format general query response"""
    
    # Check for out-of-scope policy queries
    policy_keywords = ['policy', 'policies', 'authorization', 'center-level', 
                       'brand', 'preference', 'viability', 'fax-back']
    manufacturing_keywords = ['yescarta', 'batch', 'lot', 'certificate', 
                             'conformance', 'cqa', 'efrm', 'monitoring']
    
    query_lower = query.lower()
    policy_count = sum(1 for kw in policy_keywords if kw in query_lower)
    manufacturing_count = sum(1 for kw in manufacturing_keywords if kw in query_lower)
    
    # If query is primarily about policies (not manufacturing)
    if policy_count >= 2 and manufacturing_count == 0:
        return {
            "response": """
                <div style='padding: 20px; font-family: Arial;'>
                    <h2 style='color: #dc3545;'>⚠️ Query Outside Knowledge Scope</h2>
                    <p>Your question appears to be about organizational policies and procedures, 
                    which are not currently in my knowledge base.</p>
                    
                    <div style='background: #fff3cd; padding: 15px; border-radius: 5px; margin: 15px 0;'>
                        <strong>What I CAN help with:</strong>
                        <ul>
                            <li>Yescarta product quality documentation</li>
                            <li>Certificate of Conformance reports</li>
                            <li>Environmental monitoring results</li>
                            <li>Item status and inventory information</li>
                        </ul>
                    </div>
                    
                    <p><strong>For policy questions,</strong> please consult your Quality 
                    Assurance team or Standard Operating Procedures (SOPs).</p>
                </div>
            """,
            "confidence": 0.0,
            "sources": [],
            "grounding": []
        }
    
    # ... existing logic for in-scope queries ...
```

### Long-term Solution:

1. **Expand Knowledge Base** - Add policy/SOP documents
2. **Enhance Intent Detection** - Classify policy vs. manufacturing queries
3. **Add Routing Logic** - Route policy questions to different system or resource
4. **Implement Feedback** - Let users report when responses aren't helpful

## Testing

### Test Queries:

**Out-of-Scope (Should trigger policy message):**
```
- "Are there center-level policies that differ by brand..."
- "What are the authorization workflows for product selection?"
- "How do hospitals decide between different CAR-T products?"
```

**In-Scope (Should return document content):**
```
- "Tell me about CQA for Yescarta"
- "What is the Certificate of Conformance for batch 767577216-01?"
- "Show me environmental monitoring results"
```

## Summary

**Problem**: Query asks about policies/procedures not in knowledge base  
**Root Cause**: Knowledge base contains manufacturing docs, not policy docs  
**Quick Fix**: Add out-of-scope detection and helpful message  
**Long-term Fix**: Expand knowledge base or route to appropriate resource  

The chatbot is working correctly - it's simply being asked about topics it wasn't designed to handle. The solution is either to:
1. Add policy documents to knowledge base, OR
2. Provide clear messaging about scope limitations
