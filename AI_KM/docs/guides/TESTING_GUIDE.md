# Quick Test Guide - Intelligent Query Analyzer

## Test the New Dynamic System

### Server
- **URL:** http://127.0.0.1:8091
- **Status:** Running with IntelligentQueryAnalyzer

## Test Queries

### 1. Original Query (Should Still Work Better!)
```
For Yescarta, what is the On-Hand status for Item Number KF001723-D2
```

**Expected:**
- 📋 Status Report (dynamic header)
- ✅ Status: RELEASE (green box)
- Item Details with KF001723-D2 info
- Image of Page 7 with the item number
- Source reference

**Check Terminal for:**
```
🧠 Using Intelligent Query Analyzer
📊 Query Analysis: Intent=status_query, Entities=['item_number', 'product_name']
🔍 Search Keywords: ['KF001723-D2', 'Yescarta']
🖼️ Visual Keywords: ['KF001723-D2']
📄 Extracting content from: [PDF path]
✅ Found X matches
💡 Insights: Status: RELEASE | Found X key data points
🖼️ Extracting images for keywords: ['KF001723-D2']
📸 Extracted X image(s)
```

### 2. Try Different Product Names
```
What is Kymriah inventory status?
```

**Expected:**
- Entities: product_name=['kymriah']
- Visual Keywords: ['kymriah']
- Images showing Kymriah-specific pages

### 3. Try Batch Numbers
```
What is the status of batch LOT123456?
```

**Expected:**
- Entities: batch_number=['LOT123456']
- Visual Keywords: ['LOT123456']
- Images of pages with that batch

### 4. Try Quantity Questions
```
How many units of KF001723-D2 are available?
```

**Expected:**
- Intent: quantity_query
- Header: "📊 Quantity Analysis"
- Details with quantity information

### 5. Try Generic Status Questions
```
Show me on-hand inventory
```

**Expected:**
- Context keywords: ['status', 'on-hand', 'release', 'quarantine']
- Visual keywords: Generic or top search terms
- Relevant pages extracted

## Verify Dynamic Behavior

### What to Check:

1. **Entity Extraction**
   - Terminal shows detected entities
   - Different entity types recognized (item_number, product_name, batch_number)

2. **Intent Recognition**
   - Header changes based on intent
   - status_query → "📋 Status Report"
   - quantity_query → "📊 Quantity Analysis"

3. **Visual Keywords**
   - Terminal shows which keywords used for image extraction
   - Should match entities from query

4. **Status Detection**
   - System finds RELEASE, QUARANTINE, HOLD, etc.
   - Automatically color-codes based on status type

5. **Adaptive Formatting**
   - Entity labels change: "Item Details" vs "Product" vs "Batch"
   - Colors change based on status
   - Content adapts to what's found

## Debug Information

### Terminal Output Pattern:
```
📚 Loaded 8 documents for intelligent analysis
💬 Query: [Your query]
🧠 Using Intelligent Query Analyzer for: [query]
📊 Query Analysis: Intent=[intent], Entities=[entity_types]
🔍 Search Keywords: [keywords]
🖼️ Visual Keywords: [visual_keywords]
📄 Extracting content from: [PDF]
✅ Found X matches
💡 Insights: [summary]
🖼️ Extracting images for keywords: [keywords]
📄 Found keywords [...] on page X
🔍 DEBUG: Found image data in section X
📸 Extracted X image(s)
```

## Success Criteria

✅ **System is robust if:**
1. Handles queries with different entity types
2. Intent changes based on query wording
3. Visual keywords match query entities
4. Images show pages with specific entities (not generic pages)
5. Status automatically color-coded
6. No hardcoded responses visible
7. Works for queries we haven't explicitly coded for

## Failure Scenarios to Watch

❌ **If you see:**
- Same keywords for different queries → Check entity extraction
- Generic keywords when specific entities exist → Check visual keyword logic
- Wrong page images → Check keyword extraction
- Same header for all queries → Check intent recognition
- Status not color-coded → Check status detection

## Next Steps

After testing, try these edge cases:
1. Query with multiple item numbers
2. Query with date ranges
3. Query mixing products and items
4. Comparison queries (though not fully implemented yet)
5. Queries without specific entities (should fall back gracefully)

## Support

If something doesn't work:
1. Check terminal output for error messages
2. Verify entity_patterns in `intelligent_query_analyzer.py`
3. Check that keywords are being extracted
4. Ensure PDFs exist at expected paths
5. Clear cache: `Remove-Item __pycache__ -Recurse -Force`
