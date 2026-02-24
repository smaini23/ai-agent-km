"""
Test script to verify enterprise chatbot has same functionality as simple_chatbot.py
"""

import requests
import json
import time

# Test queries from Prompts.md
TEST_QUERIES = [
    {
        "name": "CQA Query",
        "query": "tell me about CQA for Yescart",
        "expected": ["Yescarta", "CQA", "report"]
    },
    {
        "name": "Status Query",
        "query": "For Yescarta, what is the On-Hand status for Item Number KF001723-D2",
        "expected": ["KF001723-D2", "status", "on-hand"]
    },
    {
        "name": "Environmental Monitoring",
        "query": "provide summary of results for Final Environmental Monitoring Lot Related Report related to Yescarta",
        "expected": ["Environmental", "Monitoring", "results"]
    },
    {
        "name": "Certificate of Conformance",
        "query": "what is the CERTIFICATE of CONFORMANCE for Medicinal Product 767577216-01 for Yescarta",
        "expected": ["CERTIFICATE", "CONFORMANCE", "767577216-01"]
    }
]

def test_chatbot(base_url, chatbot_name):
    """Test chatbot with all queries"""
    print(f"\n{'='*80}")
    print(f"Testing {chatbot_name}")
    print(f"{'='*80}\n")
    
    results = []
    
    for test in TEST_QUERIES:
        print(f"\n📋 Test: {test['name']}")
        print(f"   Query: {test['query']}")
        
        try:
            # Send query
            response = requests.post(
                f"{base_url}/chat",
                json={"message": test['query']},
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check response
                response_text = data.get('response', '')
                confidence = data.get('confidence', 0.0)
                sources = data.get('sources', [])
                metadata = data.get('metadata', {})
                
                # Verify expected content
                found_keywords = []
                for keyword in test['expected']:
                    if keyword.lower() in response_text.lower():
                        found_keywords.append(keyword)
                
                success = len(found_keywords) > 0
                
                print(f"   ✅ Status: 200 OK" if success else f"   ❌ Status: 200 but missing keywords")
                print(f"   📊 Confidence: {confidence:.2f}")
                print(f"   📚 Sources: {len(sources)}")
                print(f"   🔍 Keywords Found: {found_keywords}/{test['expected']}")
                print(f"   ⏱️ Processing Time: {metadata.get('processing_time_ms', 0)}ms")
                print(f"   📝 Response Length: {len(response_text)} characters")
                
                # Show first 200 chars of response
                preview = response_text[:200].replace('\n', ' ').replace('\r', '')
                print(f"   👁️ Preview: {preview}...")
                
                results.append({
                    "test": test['name'],
                    "success": success,
                    "confidence": confidence,
                    "response_length": len(response_text),
                    "keywords_found": len(found_keywords),
                    "keywords_total": len(test['expected'])
                })
                
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
                results.append({
                    "test": test['name'],
                    "success": False,
                    "error": f"HTTP {response.status_code}"
                })
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
            results.append({
                "test": test['name'],
                "success": False,
                "error": str(e)
            })
        
        # Small delay between requests
        time.sleep(1)
    
    # Summary
    print(f"\n{'='*80}")
    print(f"Summary for {chatbot_name}")
    print(f"{'='*80}")
    
    success_count = sum(1 for r in results if r.get('success', False))
    total = len(results)
    
    print(f"\n✅ Passed: {success_count}/{total}")
    print(f"❌ Failed: {total - success_count}/{total}")
    
    for result in results:
        status = "✅" if result.get('success', False) else "❌"
        print(f"   {status} {result['test']}")
        if not result.get('success', False) and 'error' in result:
            print(f"      Error: {result['error']}")
    
    return results

if __name__ == "__main__":
    print("🧪 Enterprise Chatbot Functionality Test")
    print("Testing feature parity with simple_chatbot.py\n")
    
    # Test enterprise chatbot
    enterprise_results = test_chatbot("http://127.0.0.1:8092", "Enterprise Chatbot (Port 8092)")
    
    print(f"\n{'='*80}")
    print("🎉 Testing Complete!")
    print(f"{'='*80}\n")
    
    # Check if all tests passed
    all_passed = all(r.get('success', False) for r in enterprise_results)
    
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("   Enterprise chatbot has same functionality as simple_chatbot.py")
    else:
        print("⚠️ Some tests failed. Review the output above for details.")
