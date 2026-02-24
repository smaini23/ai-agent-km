"""
Test the enhanced chatbot with specific inventory query
"""
import sys
import os
sys.path.append('.')

from simple_chatbot import IntelligentChatbot

def test_inventory_query():
    print("🧪 Testing Enhanced Inventory Analysis...")
    
    # Create chatbot instance
    chatbot = IntelligentChatbot()
    
    # Test the specific query about item number
    test_query = "For the Yescart, what is the On-Hand status for Item Number KF001723-D2"
    
    print(f"\n💬 Testing inventory query: '{test_query}'")
    
    # Get response
    response = chatbot.get_intelligent_response("test-session", test_query)
    
    print(f"\n📝 Enhanced Response:")
    print("="*80)
    print(response)
    print("="*80)
    
    # Check for inventory-specific analysis
    if "KF001723-D2" in response:
        print("\n✅ Item number KF001723-D2 found in response!")
    else:
        print("\n⚠️ Item number KF001723-D2 not found in response")
    
    if "On-Hand" in response or "on-hand" in response:
        print("✅ On-Hand status analysis detected!")
    else:
        print("⚠️ No On-Hand status analysis found")
    
    if "Release" in response or "release" in response:
        print("✅ Release status found!")
    else:
        print("⚠️ No Release status found")
    
    print(f"\n📏 Total response length: {len(response)} characters")

if __name__ == "__main__":
    test_inventory_query()
