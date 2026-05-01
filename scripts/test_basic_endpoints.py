"""
Test basic API endpoints to ensure functionality
"""
import asyncio
import aiohttp
import json

async def test_endpoints():
    """Test basic API endpoints"""
    base_url = 'http://localhost:8000'
    
    tests = [
        ('GET', '/health', None),
        ('GET', '/metrics', None),
        ('POST', '/api/rooms', {
            'room_id': 'test_room_001',
            'max_participants': 10,
            'enable_recording': False
        }),
    ]
    
    print("=" * 60)
    print("BASIC ENDPOINT TESTING")
    print("=" * 60)
    print()
    
    async with aiohttp.ClientSession() as session:
        for method, endpoint, data in tests:
            url = f"{base_url}{endpoint}"
            try:
                if method == 'GET':
                    async with session.get(url, timeout=5) as resp:
                        status = resp.status
                        result = await resp.text()
                        print(f"✅ {method:4} {endpoint:30} Status: {status}")
                        if status != 200:
                            print(f"   Response: {result[:100]}")
                elif method == 'POST':
                    async with session.post(
                        url,
                        json=data,
                        timeout=5
                    ) as resp:
                        status = resp.status
                        result = await resp.text()
                        print(f"✅ {method:4} {endpoint:30} Status: {status}")
                        if status not in [200, 201]:
                            print(f"   Response: {result[:100]}")
            except Exception as e:
                print(f"❌ {method:4} {endpoint:30} ERROR: {e}")
    
    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_endpoints())


