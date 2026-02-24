# Image Extraction Fix for Inventory Queries

## Issue Summary
When querying "For Yescarta, what is the On-Hand status for Item Number KF001723-D2", the system was not:
1. Properly extracting the "RELEASE" status for the item
2. Extracting the correct page (Page 4) containing the item number
3. Displaying images with the specific item information

## Root Causes

### 1. Generic Keyword Search
**Problem**: The `_extract_relevant_images()` method was using generic keywords like `['status', 'inventory', 'on-hand']` instead of the actual item number.

**Impact**: This would extract random pages with those generic terms instead of the specific page containing "KF001723-D2".

### 2. Markdown Image Syntax
**Problem**: Images were embedded using Markdown syntax `![...]()` instead of HTML `<img>` tags.

**Impact**: Since the response is rendered as HTML, Markdown images don't display in the browser.

### 3. Status Extraction Logic
**Problem**: The status extraction wasn't specifically looking for "RELEASE" status in the line containing the item number.

**Impact**: Status information wasn't being properly identified and displayed.

## Fixes Applied

### Fix 1: Pass Item Number to Image Extractor
**File**: `simple_chatbot.py` - Line ~507

**Before**:
```python
images = self._extract_relevant_images(documents[:2])
```

**After**:
```python
# Pass the item_number to extract relevant images for this specific item
images = self._extract_relevant_images(documents[:2], item_number=item_number)
```

### Fix 2: Update _extract_relevant_images Method
**File**: `simple_chatbot.py` - Line ~527

**Before**:
```python
def _extract_relevant_images(self, documents):
    """Extract images from relevant documents"""
    ...
    keywords = ['status', 'inventory', 'on-hand'] 
```

**After**:
```python
def _extract_relevant_images(self, documents, item_number=None):
    """Extract images from relevant documents
    
    Args:
        documents: List of document objects to extract images from
        item_number: Optional specific item number (e.g., 'KF001723-D2') to search for
    """
    ...
    # Use item number if provided, otherwise use generic keywords
    if item_number:
        keywords = [item_number]
        print(f"🔍 DEBUG: Extracting images for ITEM NUMBER: {keywords}")
    else:
        keywords = ['status', 'inventory', 'on-hand']
        print(f"🔍 DEBUG: Extracting images for keywords: {keywords}")
```

### Fix 3: HTML Image Tags
**File**: `simple_chatbot.py` - Line ~512

**Before**:
```python
response_parts.append(f"![Status Documentation Page {i+1}](data:image/png;base64,{img_data})")
```

**After**:
```python
response_parts.append(f'<img src="data:image/png;base64,{img_data}" alt="Status Documentation Page {i+1}" style="max-width: 100%; height: auto; border: 2px solid #007acc; border-radius: 8px; margin: 10px 0;" />')
```

### Fix 4: Enhanced Status Extraction
**File**: `simple_chatbot.py` - Line ~451

**Improvements**:
- Look specifically for lines containing both the item number AND status keywords ("RELEASE", "ON-HAND", "STATUS")
- When "RELEASE" is found, prominently display: `**✅ On-Hand Status: RELEASE**`
- Extract contextual information about the item from surrounding lines

**New Logic**:
```python
# First, try to find the specific line with item number and status
for line in lines:
    if item_number in line.upper():
        # Check if this line contains status information
        line_upper = line.upper()
        if 'RELEASE' in line_upper or 'ON-HAND' in line_upper or 'STATUS' in line_upper:
            detailed_info.append(f"• {line}")
            status_found = True
            # Extract the status value
            if 'RELEASE' in line_upper:
                response_parts.append("")
                response_parts.append(f"**✅ On-Hand Status: RELEASE**")
                response_parts.append("")
            break
```

## Expected Behavior After Fix

### Query: "For Yescarta, what is the On-Hand status for Item Number KF001723-D2"

**Expected Output**:
1. **Status Display**: 
   - ✅ On-Hand Status: RELEASE (prominently shown)

2. **Item Details**:
   - Specific line(s) containing "KF001723-D2" with full context

3. **Image Extraction**:
   - Searches for page containing "KF001723-D2" (should be Page 4 - KITE Production Batch Consumption Report)
   - Displays image as properly formatted HTML with styling
   - Image should show the specific table/section with the item number

4. **Debug Console Output**:
   ```
   🔍 DEBUG: Extracting images for ITEM NUMBER: ['KF001723-D2']
   🔍 DEBUG: Found image data in section 0, length: [base64_length]
   🔍 DEBUG: Total images extracted: 1
   ```

## Testing Steps

1. Start the server:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   python web_app.py
   ```

2. Open browser to: `http://localhost:8080`

3. Enter query: "For Yescarta, what is the On-Hand status for Item Number KF001723-D2"

4. Verify:
   - ✅ Status shows "RELEASE"
   - ✅ Image displays showing Page 4 with KF001723-D2
   - ✅ Image is rendered as HTML (not Markdown)
   - ✅ Console shows debug messages with item number keyword search

## Files Modified
- `c:\Users\smaini\workspace\GenAI\AI_KM\simple_chatbot.py`

## Commit Message Suggestion
```
fix: Extract specific item images and status for inventory queries

- Pass item number to _extract_relevant_images for targeted extraction
- Use HTML img tags instead of Markdown for proper rendering
- Enhanced status extraction to identify and display "RELEASE" status
- Improved debug logging for item-specific image extraction
- Fixes issue where generic keywords returned wrong pages instead of item-specific page (e.g., Page 4 for KF001723-D2)
```
