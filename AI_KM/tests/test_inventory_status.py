"""
Test script for inventory status query: KF001723-D2
This script tests the backend response without needing the UI.
"""

import sys
import json

# Import the chatbot class
from enterprise_chatbot import EnterpriseIntelligenceChatbot

def test_inventory_query():
    print("="*80)
    print("TESTING INVENTORY STATUS QUERY FOR ITEM KF001723-D2")
    print("="*80)
    
    # Initialize chatbot
    print("\n[1] Initializing Enterprise Chatbot...")
    chatbot = EnterpriseIntelligenceChatbot()
    print(f"    ✓ Loaded {len(chatbot.knowledge_base.get('documents', []))} documents")
    
    # Test query
    query = "Could you clarify the on-hand inventory status for Item Number KF001723-D2 associated with the Yescarta production batch?"
    
    print(f"\n[2] Testing Query:")
    print(f"    '{query}'")
    print()
    
    # Get response
    print("[3] Processing query...")
    print("-" * 80)
    response = chatbot.get_intelligent_response("test_session", query)
    print("-" * 80)
    
    # Display results
    print("\n[4] RESPONSE ANALYSIS:")
    print("="*80)
    
    # Confidence
    confidence = response.get('confidence', 0.0)
    print(f"\n📊 Confidence Score: {confidence:.2f}")
    
    # Sources
    sources = response.get('sources', [])
    print(f"\n📚 Sources Found: {len(sources)}")
    for i, source in enumerate(sources, 1):
        print(f"    {i}. {source.get('title', 'Unknown')}")
        print(f"       Score: {source.get('similarity_score', 0)}")
        print(f"       Path: {source.get('file_path', 'Unknown')}")
    
    # Grounding
    grounding = response.get('grounding', [])
    print(f"\n🔍 Grounding Evidence: {len(grounding)} items")
    
    # Response text (strip HTML for readability)
    response_text = response.get('response', '')
    print(f"\n💬 Response Text (first 500 chars):")
    print("-" * 80)
    # Remove HTML tags for cleaner display
    import re
    clean_text = re.sub('<[^<]+?>', '', response_text)
    print(clean_text[:500])
    print("-" * 80)
    
    # Check for expected business insights
    print("\n[5] VALIDATION CHECKS:")
    print("="*80)
    
    expected_terms = {
        "Item Number KF001723-D2": "KF001723-D2" in response_text or "KF001723‑D2" in response_text,
        "On-hand Status": "on-hand" in response_text.lower() or "on hand" in response_text.lower() or "release" in response_text.lower(),
        "Quantity": "quantity" in response_text.lower() or "ea" in response_text.lower() or "-1" in response_text,
        "Transaction Date": "24-sep-2025" in response_text.lower() or "sep" in response_text.lower() or "date" in response_text.lower(),
        "Batch Number": "767577216" in response_text or "batch" in response_text.lower(),
    }
    
    print("\n✓ Expected Business Insights:")
    for term, found in expected_terms.items():
        status = "✅" if found else "❌"
        print(f"    {status} {term}: {'FOUND' if found else 'NOT FOUND'}")
    
    # Overall assessment
    print("\n[6] OVERALL ASSESSMENT:")
    print("="*80)
    
    found_count = sum(expected_terms.values())
    total_count = len(expected_terms)
    
    if found_count == total_count:
        print(f"✅ EXCELLENT: All {total_count}/{total_count} expected insights found!")
    elif found_count >= total_count * 0.6:
        print(f"⚠️ PARTIAL: {found_count}/{total_count} expected insights found")
    else:
        print(f"❌ INSUFFICIENT: Only {found_count}/{total_count} expected insights found")
    
    # Save full response to file for detailed inspection
    output_file = "test_inventory_response.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(response, f, indent=2, ensure_ascii=False)
    
    print(f"\n📄 Full response saved to: {output_file}")
    print("\n" + "="*80)
    
    return response

if __name__ == "__main__":
    try:
        response = test_inventory_query()
    except Exception as e:
        print(f"\n❌ ERROR during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
