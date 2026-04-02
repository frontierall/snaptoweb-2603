# 피그마 → 코드 변환기

Figma 디자인 스크린샷이나 화면 설명을 **HTML** 또는 **React** 코드로 자동 변환해주는 단일 파일 웹 앱입니다.
내부적으로 Claude API (claude-sonnet-4-6)를 사용합니다.

## 주요 기능

- 이미지 업로드 (드래그 앤 드롭 / 클릭) — PNG, JPG, WEBP, GIF (최대 10MB)
- 텍스트 설명만으로도 변환 가능
- 출력 형식 선택: **HTML** (단일 파일, CSS·JS 내장) / **React** (함수형 컴포넌트)
- 결과 코드 복사 및 다운로드
- API 키 로컬 저장 (브라우저 localStorage)

## 사용 방법

### 1단계: 로컬 서버 실행 (필수)

`index.html`을 파일로 직접 열면 CORS 오류가 발생합니다. 반드시 로컬 HTTP 서버를 통해 접근해야 합니다.

**Python (별도 설치 불필요)**
```bash
cd snaptoweb-2603
python3 -m http.server 8080
```
→ 브라우저에서 `http://localhost:8080` 접속

**Node.js**
```bash
npx serve .
```

**VS Code**: Live Server 확장 설치 후 `index.html` 우클릭 → "Open with Live Server"

### 2단계: 변환

1. [Anthropic Console](https://console.anthropic.com/)에서 API 키를 발급받습니다.
2. 상단 입력창에 API 키를 붙여넣습니다.
3. 이미지를 업로드하거나 화면 설명을 텍스트로 입력합니다.
4. 출력 형식(HTML / React)을 선택하고 **코드 변환하기** 버튼을 클릭합니다.

## 파일 구조

```
snaptoweb-2603/
├── index.html        # 앱 전체 (HTML + CSS + JS 단일 파일)
└── samsung_2603.png  # 샘플 이미지
```

## 요구 사항

- 최신 브라우저 (Chrome, Edge, Firefox, Safari)
- Anthropic API 키

## 주의 사항

- API 키는 브라우저 localStorage에만 저장되며 외부로 전송되지 않습니다.
- 변환 품질은 입력 이미지의 해상도 및 설명의 구체성에 따라 달라질 수 있습니다.
