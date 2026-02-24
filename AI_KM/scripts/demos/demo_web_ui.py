"""
Demo script to test the Document Intelligence Orchestrator Web UI
"""

import asyncio
import json
import aiohttp
from datetime import datetime

async def test_chat_api():
    """Test the chat API endpoint"""
    
    base_url = "http://127.0.0.1:8081"
    
    test_queries = [
        "What is our company's remote work policy?",
        "How do I submit a vacation request?",
        "What are the security compliance requirements?",
        "Compare our benefits with industry standards",
        "What is the procedure for handling customer complaints?"
    ]
    
    async with aiohttp.ClientSession() as session:
        print("🧪 Testing Document Intelligence Orchestrator Web UI")
        print("=" * 60)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n📝 Test {i}/5: {query}")
            print("-" * 50)
            
            try:
                payload = {
                    "message": query,
                    "session_id": f"demo_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                }
                
                start_time = datetime.now()
                
                async with session.post(
                    f"{base_url}/api/chat",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        processing_time = (datetime.now() - start_time).total_seconds()
                        
                        print(f"✅ Response received in {processing_time:.2f}s")
                        print(f"📊 Confidence: {data['confidence']:.1%}")
                        print(f"🎯 Intent: {data['intent_type']}")
                        print(f"📄 Response: {data['response'][:200]}...")
                        
                        if data['citations']:
                            print(f"📚 Citations: {len(data['citations'])} sources")
                        
                        if data['next_actions']:
                            print(f"⚡ Next Actions: {len(data['next_actions'])} suggested")
                    else:
                        print(f"❌ Error: HTTP {response.status}")
                        error_text = await response.text()
                        print(f"   {error_text[:100]}...")
                        
            except asyncio.TimeoutError:
                print("⏰ Request timed out")
            except Exception as e:
                print(f"❌ Error: {str(e)}")
            
            # Small delay between requests
            await asyncio.sleep(1)
        
        print("\n" + "=" * 60)
        print("🎉 Demo completed! Open your browser to http://127.0.0.1:8081 to try the web UI")

if __name__ == "__main__":
    asyncio.run(test_chat_api())
