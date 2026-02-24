# 🚀 Quick Start Guide - Enterprise Chatbot

## Start the Application

```bash
# Command Prompt / PowerShell
.\.venv\Scripts\python.exe -B enterprise_chatbot.py
```

## Access the Application

**URL:** http://127.0.0.1:8092

**Port:** 8092 (different from original chatbot on 8091)

---

## ✨ Key Features at a Glance

### For Users
- 🎯 **Example Queries** - Click suggested queries to get started
- ⌨️ **Keyboard Shortcuts** - Press Enter to send, Shift+Enter for new line
- 👍 **Feedback** - Rate responses as helpful or not helpful
- 📚 **View Sources** - Click to see source documents and page numbers
- 📊 **Confidence** - See AI confidence level for each response (0-100%)

### For Administrators
- ♿ **WCAG AA Compliant** - Fully accessible to all users
- 🔒 **Privacy First** - Clear notices and user controls
- 🤖 **Transparent AI** - Shows model, processing time, confidence
- 📱 **Responsive** - Works on mobile, tablet, desktop
- 🎨 **Professional** - Medical/pharmaceutical brand theme

---

## 📋 Test Queries

### 1. Certificate of Conformance
```
What is the CERTIFICATE of CONFORMANCE for Medicinal Product 767577216-01 for Yescarta?
```

**Expected Result:**
- Report summary with lot information
- Test results and key findings
- 3 supporting document images
- High confidence (85%+)

### 2. Status Check
```
For Yescarta, what is the On-Hand status for Item Number KF001723-D2?
```

**Expected Result:**
- Status badge (GREEN/RED/YELLOW)
- Relevant status details
- Supporting images
- Medium-high confidence

### 3. Report Summary
```
Provide summary of results for Final Environmental Monitoring Lot Related Report related to Yescarta
```

**Expected Result:**
- Comprehensive report summary
- Multiple sections (lot info, test results, findings)
- Multiple page images
- High confidence

### 4. CQA Information
```
Tell me about CQA for Yescarta
```

**Expected Result:**
- Quality assessment information
- Document references
- Relevant pages
- Medium confidence

---

## ⌨️ Keyboard Navigation

| Key | Action |
|-----|--------|
| Tab | Move to next element |
| Shift + Tab | Move to previous element |
| Enter | Send message / Activate button |
| Shift + Enter | New line in message |
| Escape | Close modals/drawers |
| Space | Toggle buttons |

**Tip:** Press Tab when page loads to see the "Skip to main content" link

---

## 🎨 UI Elements Explained

### Header
- **Title:** "Document Intelligence Orchestrator"
- **Tagline:** "Your AI-powered gateway to organizational knowledge"
- **Settings Button:** ⚙️ (Future feature)
- **Help Button:** ❓ (Shows documentation)

### Empty State (First Load)
- **Welcome Message:** Guidance on how to use the chatbot
- **Example Queries:** 4 clickable examples to get started
- **Icon:** 🔍 Search icon

### Message Bubbles
- **User Messages:** Blue background, right side
- **Assistant Messages:** White background, left side
- **Avatars:** "U" for user, "AI" for assistant
- **Timestamps:** Displayed for each message

### Response Components

**1. Confidence Indicator**
- Green bar: High confidence (70-100%)
- Yellow bar: Medium confidence (50-69%)
- Red bar: Low confidence (0-49%)
- Percentage displayed

**2. Sources Drawer**
- Click "View Sources" to expand
- Shows document titles and page numbers
- Relevance level indicated (High/Medium/Low)

**3. Feedback Controls**
- 👍 Helpful
- 👎 Not Helpful
- ⚠️ Report Issue

**4. Metadata**
- Model name
- Processing time in milliseconds

### Privacy Notice
- Located above input field
- Links to Privacy Policy and Data Usage
- Always visible (not dismissible)

### Input Area
- Auto-resizing textarea (up to 150px)
- Placeholder: "Ask about documents, certifications, reports..."
- Send button (disabled while processing)

---

## 🔍 Understanding Responses

### Medical/Pharmaceutical Queries

**Response Structure:**
1. **Summary** - High-level overview
2. **Report Summary** - Detailed sections:
   - Lot Information
   - Test Results
   - Key Findings
   - Date Information (if applicable)
3. **Status Badge** - Visual indicator (if status query)
4. **Supporting Images** - Document pages with captions
5. **Metadata** - Confidence, sources, model info
6. **Feedback Controls** - Rating buttons

**Example Response:**
```
Summary: Certificate of Conformance for batch 767577216-01

Report: CERTIFICATE of CONFORMANCE

Lot Information:
• Batch Number: 767577216-01
• Product: Yescarta

Test Results:
• Physician's Confirmation reviewed and acceptable
• Product Specification meets requirements

Key Findings:
• Product Labels reviewed and acceptable
• Final Product Identity verified

[3 Supporting Images with page numbers]

Confidence: 85% (High)
Sources: EFRM-427768 767577216-01 QP Physician Release
Model: Rule-based Intelligent Analyzer v2.0
Processing: 1,234ms
```

---

## 🛠️ Troubleshooting

### No Response After Sending Query
**Solution:** Check browser console for errors, refresh page

### Images Not Loading
**Solution:** Ensure PDF files are accessible in Z:\knowledgebase\

### Low Confidence Scores
**Reason:** Query may be too vague or documents don't contain relevant info
**Solution:** Try more specific queries with entity names (batch numbers, item IDs)

### Keyboard Navigation Not Working
**Solution:** Click anywhere on page to focus, then press Tab

### Can't See Focus Indicators
**Reason:** Browser may override focus styles
**Solution:** Use keyboard navigation (Tab), focus rings should appear

---

## 📊 Confidence Levels Explained

### High Confidence (70-100%)
- **Color:** Green
- **Meaning:** Strong match with query
- **Characteristics:**
  - Multiple entity matches
  - Direct document references
  - Complete report summaries
  - Multiple supporting images

### Medium Confidence (50-69%)
- **Color:** Yellow
- **Meaning:** Partial match
- **Characteristics:**
  - Some entity matches
  - Relevant documents found
  - Limited information available

### Low Confidence (0-49%)
- **Color:** Red
- **Meaning:** Weak or no match
- **Characteristics:**
  - No entity matches
  - Generic document references
  - Limited relevant information

**Tip:** Confidence is based on entity extraction and document matching, not LLM predictions

---

## ♿ Accessibility Features

### For Screen Reader Users
- Complete ARIA labeling throughout
- Semantic HTML5 structure
- Live regions for dynamic content
- Role announcements for messages
- Progress bars for confidence indicators

### For Keyboard-Only Users
- Full keyboard navigation
- Visible focus indicators (3px blue ring)
- Skip to main content link
- No keyboard traps
- Logical tab order

### For Users with Motion Sensitivity
- Respects `prefers-reduced-motion` setting
- Animations disabled when detected
- Minimal motion by default

### For Users with Visual Impairments
- 4.5:1 minimum color contrast (WCAG AA)
- Large, clear fonts
- High-contrast focus indicators
- Alt text for all images
- Zoom support to 200%

---

## 🔒 Privacy & Data

### What We Collect
- Query text (session-based)
- Response feedback (anonymous)
- Session preferences (theme, settings)

### What We DON'T Collect
- Personal identifiable information (PII)
- Protected health information (PHI)
- User authentication data
- Cross-session tracking data

### Data Retention
- **Session Data:** Cleared on browser close
- **Feedback:** Anonymized, used for improvement
- **Chat History:** Optional (user consent required)

### Security
- All processing happens locally
- No external API calls
- No data transmission to third parties
- HIPAA-compliant architecture

---

## 📞 Support

### Getting Help
1. Click **❓ Help** button in header
2. Review this Quick Start Guide
3. Check ENTERPRISE_CHATBOT_DOCUMENTATION.md
4. Contact IT Support

### Reporting Issues
1. Click **⚠️ Report Issue** button on any response
2. Or contact: [Your IT Support Email]

### Feature Requests
Submit to Product Team via [Your Request Portal]

---

## 🎯 Best Practices

### Writing Effective Queries

**✅ Good Examples:**
- "What is the Certificate of Conformance for batch 767577216-01?"
- "Show me the status for Item KF001723-D2"
- "Summarize the Environmental Monitoring Report for Yescarta"

**❌ Avoid:**
- "Tell me stuff" (too vague)
- "What about things?" (no entities)
- "Show everything" (too broad)

### Using Entity-Based Queries

**Include:**
- Batch/Lot numbers (e.g., 767577216-01)
- Item numbers (e.g., KF001723-D2)
- Product names (e.g., Yescarta)
- Report types (e.g., Certificate of Conformance)
- Status keywords (e.g., On-Hand, Release, Quarantine)

### Interpreting Results

**High Confidence + Sources = Most Reliable**
**Low Confidence = May need more specific query**
**No Sources = Information not found in documents**

---

## 🚦 Status Indicators

### Application Status
- **Green Header Gradient:** Application running normally
- **Privacy Notice:** Data handling is active
- **Send Button Enabled:** Ready to accept queries
- **Send Button Disabled:** Processing query

### Response Status
- **Confidence Bar:** Shows reliability (see color coding above)
- **Sources Count:** Number of supporting documents
- **Processing Time:** Milliseconds to generate response
- **Model Name:** Which system processed the query

---

## 🎓 Training Resources

### For New Users
1. Read this Quick Start Guide (5 minutes)
2. Try the 4 example queries (10 minutes)
3. Practice keyboard navigation (5 minutes)
4. Review privacy notice (2 minutes)

### For Administrators
1. Review ENTERPRISE_CHATBOT_DOCUMENTATION.md
2. Check CHATBOT_COMPARISON.md
3. Run accessibility audit (axe DevTools)
4. Test with screen reader (NVDA/JAWS)

### For Developers
1. Study enterprise_chatbot.py source code
2. Review design token system in CSS
3. Understand ARIA implementation
4. Test keyboard navigation flow

---

## ✅ Quick Checklist

### Before First Use
- [ ] Server running on port 8092
- [ ] Browser opened to http://127.0.0.1:8092
- [ ] Privacy notice visible
- [ ] Example queries displayed
- [ ] Keyboard focus working (Tab key)

### During Use
- [ ] Queries returning results
- [ ] Confidence bars displaying
- [ ] Images loading correctly
- [ ] Sources expandable
- [ ] Feedback buttons working

### Accessibility Check
- [ ] Skip link appears on Tab
- [ ] Screen reader announces messages
- [ ] Keyboard navigation works throughout
- [ ] Focus indicators visible
- [ ] Color contrast sufficient

---

**Version:** 1.0.0  
**Last Updated:** January 30, 2026  
**Status:** Production Ready ✅

**Need Help?** Contact IT Support or review ENTERPRISE_CHATBOT_DOCUMENTATION.md
