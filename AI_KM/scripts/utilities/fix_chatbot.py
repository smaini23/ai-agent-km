#!/usr/bin/env python3

"""
Fix the duplicate class issue in simple_chatbot.py
"""

def fix_chatbot_file():
    """Remove duplicate class and fix imports"""
    
    # Read the current file
    with open('simple_chatbot.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find where IntelligentChatbot class starts (the correct one)
    chatbot_class_start = content.find('class IntelligentChatbot:')
    
    if chatbot_class_start == -1:
        print("❌ Could not find IntelligentChatbot class")
        return False
    
    # Find the imports section
    imports_end = content.find('from simple_extractor import SimpleDocumentExtractor')
    if imports_end == -1:
        print("❌ Could not find import section")
        return False
    
    # Move to end of import line
    imports_end = content.find('\n', imports_end) + 1
    
    # Create new content with proper imports and chatbot class
    new_content = content[:imports_end] + '\n' + content[chatbot_class_start:]
    
    # Write the fixed file
    with open('simple_chatbot_fixed.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Fixed chatbot file created as simple_chatbot_fixed.py")
    return True

if __name__ == "__main__":
    fix_chatbot_file()
