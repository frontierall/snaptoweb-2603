import getpass
import json
import os
import ssl
import time
import urllib.request
import urllib.error
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler

# WSL/로컬 환경 SSL 인증서 문제 우회
SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE

# API 키: 환경변수 → 직접 입력 순으로 로드 (브라우저에 노출되지 않음)
API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
if not API_KEY:
    API_KEY = getpass.getpass('Anthropic API 키를 입력하세요: ').strip()
if not API_KEY:
    print('❌ API 키가 없습니다. 종료합니다.')
    raise SystemExit(1)

print(f'✅ API 키 로드됨: {API_KEY[:8]}...{API_KEY[-4:]}')


class ProxyHandler(SimpleHTTPRequestHandler):

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        if self.path != '/api/messages':
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)

        # 요청 파싱
        try:
            payload = json.loads(body)
            model = payload.get('model', '?')
            max_tokens = payload.get('max_tokens', '?')
            has_image = any(
                c.get('type') == 'image'
                for msg in payload.get('messages', [])
                for c in (msg.get('content') if isinstance(msg.get('content'), list) else [])
            )
        except Exception:
            model, max_tokens, has_image = '?', '?', False

        ts = datetime.now().strftime('%H:%M:%S')
        print(f'\n[{ts}] ── API 요청 ──────────────────')
        print(f'  모델       : {model}')
        print(f'  max_tokens : {max_tokens}')
        print(f'  이미지 포함: {"예" if has_image else "아니오"}')
        print(f'  요청 크기  : {length:,} bytes')

        req = urllib.request.Request(
            'https://api.anthropic.com/v1/messages',
            data=body,
            headers={
                'Content-Type': 'application/json',
                'x-api-key': API_KEY,
                'anthropic-version': '2023-06-01',
            }
        )

        start = time.time()
        try:
            with urllib.request.urlopen(req, context=SSL_CTX, timeout=120) as resp:
                data = resp.read()
                elapsed = time.time() - start

                try:
                    result = json.loads(data)
                    usage = result.get('usage', {})
                    stop = result.get('stop_reason', '?')
                    print(f'  ✅ 성공 ({elapsed:.1f}s)')
                    print(f'  입력 토큰  : {usage.get("input_tokens", "?")}')
                    print(f'  출력 토큰  : {usage.get("output_tokens", "?")}')
                    print(f'  stop_reason: {stop}')
                except Exception:
                    print(f'  ✅ 성공 ({elapsed:.1f}s)')

                self.send_response(200)
                self._cors()
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(data)

        except urllib.error.HTTPError as e:
            elapsed = time.time() - start
            data = e.read()
            try:
                err = json.loads(data)
                msg = err.get('error', {}).get('message', str(e))
            except Exception:
                msg = str(e)
            print(f'  ❌ 실패 ({elapsed:.1f}s) {e.code}: {msg}')

            self.send_response(e.code)
            self._cors()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(data)

        except Exception as e:
            elapsed = time.time() - start
            print(f'  ❌ 오류 ({elapsed:.1f}s): {e}')
            self.send_response(500)
            self._cors()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode())

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', 'http://localhost:8080')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def log_message(self, fmt, *args):
        if not args:
            return
        req = str(args[0])
        if any(x in req for x in ('.well-known', 'favicon.ico', 'devtools')):
            return
        if '/api/messages' in req:
            return
        parts = req.split()
        path = parts[1] if len(parts) > 1 else req
        print(f'  GET  {path}')


if __name__ == '__main__':
    server = HTTPServer(('localhost', 8080), ProxyHandler)
    print('─' * 40)
    print('서버 실행 중: http://localhost:8080')
    print('─' * 40)
    server.serve_forever()
