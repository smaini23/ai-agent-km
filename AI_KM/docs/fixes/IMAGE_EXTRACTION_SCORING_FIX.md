# Image Extraction Scoring Fix

## Problem Identified

### Issue 1: Limited Page Scan
**Problem:** Image extractor was only scanning first 10 pages
```python
for page_num in range(min(10, len(doc))):  # ❌ Only first 10 pages
```
**Impact:** Page 38 (containing "Environmental Monitoring Lot Related Report") was never scanned

### Issue 2: No Prioritization
**Problem:** Pages were extracted in sequential order without scoring
**Impact:** Pages 1, 4, 5 were extracted because they appeared first and contained "Yescarta", even though they only had single-word matches

## Solution Implemented

### New Two-Phase Algorithm

#### Phase 1: Score ALL Pages
```python
# Scan ALL pages in document
for page_num in range(len(doc)):  # ✅ Scan all pages
    page = doc[page_num]
    text = page.get_text().lower()
    
    # Score pages by keyword match quality
    score = 0
    matched_keywords = []
    
    for keyword in keywords:
        if keyword.lower() in text:
            # Multi-word phrases score MUCH higher
            word_count = len(keyword.split())
            keyword_score = word_count * 10  # 10 points per word
            score += keyword_score
            matched_keywords.append(keyword)
```

**Scoring System:**
- Single word (e.g., "Yescarta"): **10 points**
- Two words (e.g., "Final Environmental"): **20 points**
- Three words (e.g., "Environmental Monitoring Lot"): **30 points**
- Five words (e.g., "Environmental Monitoring Lot Related Report"): **50 points**

#### Phase 2: Extract Top-Scoring Pages
```python
# Sort pages by score (highest first)
page_scores.sort(key=lambda x: x['score'], reverse=True)

# Extract images from top-scoring pages only
for page_info in page_scores[:max_sections]:
    page_num = page_info['page_num']
    # ... extract image
```

## Expected Behavior

### Before Fix
```
📄 Found keywords ['Yescarta'] on page 1
📄 Found keywords ['Yescarta', 'report'] on page 4
📄 Found keywords ['Yescarta', 'report'] on page 5
```
**Pages:** 1, 4, 5 (sequential order, single-word matches)

### After Fix
```
📄 Found keywords ['Environmental Monitoring Lot Related Report', 'Environmental Monitoring Lot', 'Lot Related Report', 'Final Environmental'] on page 38 (score: 130)
📄 Found keywords ['Environmental Monitoring Lot', 'Lot Related Report'] on page 39 (score: 70)
📄 Found keywords ['Final Environmental', 'Yescarta'] on page 40 (score: 30)
```
**Pages:** 38, 39, 40 (scored order, multi-word phrase matches)

## Code Changes

**File:** `image_extractor.py`  
**Method:** `extract_pdf_section_images()`

### Key Changes:
1. ✅ Removed 10-page limit
2. ✅ Added scoring algorithm (10 points per word)
3. ✅ Added page_scores list with dictionaries
4. ✅ Sort by score descending
5. ✅ Extract top max_sections pages by score

## Debug Output Added

Now shows scores in terminal:
```python
print(f"📄 Found keywords {keyword_matches} on page {page_num + 1} (score: {page_info['score']})")
```

## Testing

### Query:
```
provide summary of results for Final Environmental Monitoring Lot Related Report related to Yescarta
```

### Visual Keywords Passed to Extractor:
```python
[
    'Yescarta',                                    # 10 points
    'Related',                                     # 10 points
    'Environmental Monitoring Lot Related Report', # 50 points
    'Environmental Monitoring Lot',                # 30 points
    'Lot Related Report',                          # 30 points
    'Final Environmental'                          # 20 points
]
```

### Expected Page Scoring:
- **Page 38** (has all phrases): ~130-150 points
- **Page 1** (only "Yescarta"): ~10 points
- **Page 4** (only "Yescarta"): ~10 points

### Expected Result:
✅ Page 38 extracted FIRST (highest score)

## Files Modified

- `image_extractor.py` - `extract_pdf_section_images()` method
- `intelligent_query_analyzer.py` - Added debug output to `_generate_report_summary()`

## Next Steps

1. Test the query at http://127.0.0.1:8091
2. Check terminal output for page scores
3. Verify page 38 (or highest-scoring page with multi-word phrases) is extracted
4. Check report summary debug output to diagnose content extraction

## Debug Output to Monitor

```
🔍 DEBUG: Generating report summary from X lines
🔍 DEBUG: Report name from entities: ...
🔍 DEBUG: Found X lot info, X test results, X findings, X dates
📄 Found keywords [...] on page X (score: XXX)
```

This will help us understand:
- How many lines are being analyzed
- What report name is detected
- What content is being found
- Which pages are being scored highest
