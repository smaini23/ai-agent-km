"""
Test script to verify the enhanced chatbot with image extraction
"""
import sys
import os
sys.path.append('.')

from simple_chatbot import IntelligentChatbot

def test_enhanced_chatbot():
    print("🧪 Testing Enhanced Chatbot with Image Extraction...")
    
    # Create chatbot instance
    chatbot = IntelligentChatbot()
    
    # Test query about YesCart
    test_query = "Tell me about YesCart"
    
    print(f"\n💬 Testing query: '{test_query}'")
    
    # Get response
    response = chatbot.get_intelligent_response("test-session", test_query)
    
    print(f"\n📝 Response preview (first 500 chars):")
    print(response[:500])
    
    # Check if image extraction is triggered
    if "image_base64" in response or "<img src=" in response:
        print("\n✅ Image extraction appears to be working!")
        print("🖼️ Found base64 image data in response")
    else:
        print("\n⚠️ No image extraction detected in response")
    
    # Check for HTML content
    if "<img" in response:
        print("✅ HTML image tags found in response")
    else:
        print("⚠️ No HTML image tags found")
    
    print(f"\n📏 Total response length: {len(response)} characters")

if __name__ == "__main__":
    test_enhanced_chatbot()
