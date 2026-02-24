#!/usr/bin/env python3

"""
Test the fixed formatting issues
"""

import json
import os
from simple_extractor import SimpleDocumentExtractor
from image_extractor import DocumentImageExtractor

class TestIntelligentChatbot:
    def __init__(self):
        # Load knowledge base
        kb_path = os.path.join("knowledge_base", "knowledge_base.json")
        try:
            with open(kb_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
                print(f"📚 Loaded {len(self.knowledge_base.get('documents', []))} documents")
        except FileNotFoundError:
            print("❌ Knowledge base not found!")
            return
        
        # Import the fixed chatbot
        try:
            from simple_chatbot import IntelligentChatbot
            self.chatbot = IntelligentChatbot()
            print("✅ Fixed chatbot loaded successfully")
        except Exception as e:
            print(f"❌ Error loading chatbot: {e}")
            return
    
    def test_inventory_query_without_cqa(self):
        """Test that inventory queries don't generate CQA information"""
        print("\n🧪 TEST 1: Inventory query without CQA reference")
        print("Query: 'For Yescart, what is the On-Hand status for Item Number KF001723-D2'")
        
        response = self.chatbot.get_intelligent_response("test", "For Yescart, what is the On-Hand status for Item Number KF001723-D2")
        
        # Check that CQA is not mentioned when not requested
        cqa_mentioned = "cqa" in response.lower() or "comprehensive quality assessment" in response.lower()
        regulatory_mentioned = "regulatory status" in response.lower()
        
        print(f"❌ CQA mentioned: {cqa_mentioned}" if cqa_mentioned else f"✅ CQA not mentioned: {not cqa_mentioned}")
        print(f"❌ Unwanted regulatory info: {regulatory_mentioned}" if regulatory_mentioned else f"✅ No unwanted regulatory info: {not regulatory_mentioned}")
        
        # Check for improved formatting
        has_quick_answer = "🎯 **Quick Answer Summary**" in response
        has_clean_format = "**Item:**" in response and "**Status:**" in response
        
        print(f"✅ Has quick answer format: {has_quick_answer}" if has_quick_answer else f"❌ Missing quick answer format: {not has_quick_answer}")
        print(f"✅ Has clean format: {has_clean_format}" if has_clean_format else f"❌ Missing clean format: {not has_clean_format}")
        
        return not cqa_mentioned and not regulatory_mentioned and has_clean_format
    
    def test_explicit_cqa_query(self):
        """Test that CQA information appears when explicitly requested"""
        print("\n🧪 TEST 2: Explicit CQA query")
        print("Query: 'Tell me about CQA for Yescart'")
        
        response = self.chatbot.get_intelligent_response("test", "Tell me about CQA for Yescart")
        
        # Check that CQA is mentioned when explicitly requested
        cqa_mentioned = "cqa" in response.lower() or "quality assessment" in response.lower()
        
        print(f"✅ CQA mentioned when requested: {cqa_mentioned}" if cqa_mentioned else f"❌ CQA not mentioned when requested: {not cqa_mentioned}")
        
        return cqa_mentioned
    
    def test_response_length(self):
        """Test response length is reasonable"""
        print("\n🧪 TEST 3: Response length check")
        
        response = self.chatbot.get_intelligent_response("test", "For Yescart, what is the On-Hand status for Item Number KF001723-D2")
        
        print(f"Response length: {len(response)} characters")
        
        # Should be substantial but not excessive
        reasonable_length = 1000 < len(response) < 800000  # Between 1KB and 800KB
        print(f"✅ Reasonable response length: {reasonable_length}" if reasonable_length else f"❌ Response length issue: {not reasonable_length}")
        
        return reasonable_length

def main():
    print("🔧 Testing Fixed Chatbot Issues")
    print("=" * 50)
    
    tester = TestIntelligentChatbot()
    
    if not hasattr(tester, 'chatbot'):
        print("❌ Cannot run tests - chatbot not loaded")
        return
    
    # Run tests
    test1_pass = tester.test_inventory_query_without_cqa()
    test2_pass = tester.test_explicit_cqa_query()
    test3_pass = tester.test_response_length()
    
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY:")
    print(f"✅ Inventory query (no unwanted CQA): {'PASS' if test1_pass else 'FAIL'}")
    print(f"✅ Explicit CQA query: {'PASS' if test2_pass else 'FAIL'}")
    print(f"✅ Response length: {'PASS' if test3_pass else 'FAIL'}")
    
    overall_pass = test1_pass and test2_pass and test3_pass
    print(f"\n🎯 OVERALL: {'✅ ALL TESTS PASS' if overall_pass else '❌ SOME TESTS FAILED'}")
    
    if overall_pass:
        print("🎉 The chatbot fixes are working correctly!")
    else:
        print("⚠️ Some issues still need to be addressed.")

if __name__ == "__main__":
    main()
