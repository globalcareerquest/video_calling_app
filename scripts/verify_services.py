"""
Service Verification Script
Checks that all services are running and healthy
"""
import asyncio
import aiohttp
import sys
import os
from datetime import datetime

# Fix Windows encoding for emoji support
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')

class ServiceVerifier:
    def __init__(self):
        self.results = {}
    
    async def check_http_service(self, name, url, timeout=5):
        """Check HTTP service health"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=timeout) as resp:
                    status = resp.status
                    if status == 200:
                        try:
                            data = await resp.json()
                        except:
                            data = await resp.text()
                        self.results[name] = {
                            'status': '[OK] HEALTHY',
                            'http_status': status,
                            'response': data
                        }
                        return True
                    else:
                        self.results[name] = {
                            'status': '[FAIL] UNHEALTHY',
                            'http_status': status,
                            'error': f'HTTP {status}'
                        }
                        return False
        except asyncio.TimeoutError:
            self.results[name] = {
                'status': '[FAIL] TIMEOUT',
                'error': f'Connection timeout after {timeout}s'
            }
            return False
        except Exception as e:
            self.results[name] = {
                'status': '[FAIL] ERROR',
                'error': str(e)
            }
            return False
    
    async def check_redis(self):
        """Check Redis connection"""
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=5)
            r.ping()
            info = r.info('server')
            self.results['Redis'] = {
                'status': '[OK] HEALTHY',
                'version': info.get('redis_version', 'Unknown')
            }
            return True
        except ImportError:
            self.results['Redis'] = {
                'status': '[SKIP] SKIPPED',
                'error': 'redis package not installed'
            }
            return None
        except Exception as e:
            self.results['Redis'] = {
                'status': '[FAIL] ERROR',
                'error': str(e)
            }
            return False
    
    async def check_postgres(self):
        """Check PostgreSQL connection"""
        try:
            import psycopg2
            conn = psycopg2.connect(
                host='localhost',
                port=5432,
                user='postgres',
                password='postgres',
                database='video_calling',
                connect_timeout=5
            )
            cursor = conn.cursor()
            cursor.execute('SELECT version();')
            version = cursor.fetchone()
            cursor.close()
            conn.close()
            self.results['PostgreSQL'] = {
                'status': '[OK] HEALTHY',
                'version': version[0] if version else 'Unknown'
            }
            return True
        except ImportError:
            self.results['PostgreSQL'] = {
                'status': '[SKIP] SKIPPED',
                'error': 'psycopg2 not installed (optional)'
            }
            return None
        except Exception as e:
            self.results['PostgreSQL'] = {
                'status': '[FAIL] ERROR',
                'error': str(e)
            }
            return False
    
    async def run_all_checks(self):
        """Run all service checks"""
        print("=" * 60)
        print("SERVICE VERIFICATION")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().isoformat()}\n")
        
        # Check main application
        print("Checking Main Application...")
        await self.check_http_service('Main App', 'http://localhost:8000/health')
        
        # Check metrics endpoint
        print("Checking Metrics Endpoint...")
        await self.check_http_service('Metrics', 'http://localhost:8888/metrics', timeout=5)
        
        # Check Redis
        print("Checking Redis...")
        await self.check_redis()
        
        # Check PostgreSQL (optional)
        print("Checking PostgreSQL...")
        await self.check_postgres()
        
        # Print results
        print("\n" + "=" * 60)
        print("VERIFICATION RESULTS")
        print("=" * 60)
        
        all_healthy = True
        for service, result in self.results.items():
            status = result['status']
            print(f"{service:20} {status}")
            if 'error' in result:
                print(f"  └─ Error: {result['error']}")
            if 'version' in result:
                print(f"  └─ Version: {result['version']}")
            if status.startswith('[FAIL]'):
                all_healthy = False
        
        print("\n" + "=" * 60)
        if all_healthy:
            print("[OK] ALL SERVICES HEALTHY - Ready for Week 1!")
        else:
            print("[FAIL] SOME SERVICES UNHEALTHY - Fix issues before proceeding")
        print("=" * 60)
        
        return all_healthy

async def main():
    verifier = ServiceVerifier()
    success = await verifier.run_all_checks()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())

