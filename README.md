# EduGuide 🎓

학교 규정 문서 기반 AI 질의응답 시스템

## 📋 프로젝트 개요

EduGuide는 학교 규정 PDF 문서를 업로드하고, AI가 문서 내용을 기반으로 학생들의 질문에 답변하는 시스템입니다. RAG(Retrieval-Augmented Generation) 기술을 활용하여 정확한 출처와 함께 답변을 제공합니다.

## ✨ 주요 기능

### 1. 💬 채팅 기능
- 사용자 질문에 대한 AI 답변 제공
- 실시간 채팅 인터페이스
- 대화 히스토리 관리

### 2. 📄 PDF 업로드 기능
- 학교 규정 PDF 파일 업로드
- 자동 텍스트 추출 및 분석
- 업로드된 파일 관리

### 3. 🔍 RAG 기반 검색
- 벡터 유사도 검색으로 관련 문서 찾기
- FAISS를 이용한 고속 검색
- OpenAI 임베딩 모델 사용

### 4. 📚 출처 표시
- 답변과 함께 출처 정보 제공
- 문서명, 페이지 번호 표시
- 원문 내용 미리보기

### 5. 🔎 문서 검색
- 키워드 기반 문서 검색
- 유사도 점수 표시
- 상위 결과 정렬

## 🏗️ 기술 스택

### Backend
- **FastAPI**: Python 웹 프레임워크
- **LangChain**: LLM 오케스트레이션
- **OpenAI GPT-4**: 대화형 AI
- **FAISS**: 벡터 유사도 검색
- **PyMuPDF**: PDF 텍스트 추출

### Frontend
- **React + TypeScript**: UI 프레임워크
- **Vite**: 빌드 도구
- **CSS**: 스타일링

## 📁 프로젝트 구조

```
EduGuide/
├── backend/
│   ├── main.py                 # FastAPI 메인 서버
│   ├── agent/
│   │   └── agent.py           # AI Agent 로직
│   ├── mcp/
│   │   ├── pdf_rag_mcp.py     # PDF RAG MCP 서버
│   │   └── policy_mcp.py      # 정책 관리 MCP
│   ├── rag/
│   │   ├── pdf_loader.py      # PDF 로더
│   │   ├── chunker.py         # 텍스트 청킹
│   │   ├── embedder.py        # 임베딩 생성
│   │   └── vector_store.py    # 벡터 저장소
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── ChatPage.tsx   # 채팅 페이지
│   │   │   ├── AdminPage.tsx  # 관리자 페이지
│   │   │   └── SourcePage.tsx # 출처 검색 페이지
│   │   ├── components/
│   │   │   ├── ChatBox.tsx    # 채팅 입력창
│   │   │   └── MessageBubble.tsx # 메시지 말풍선
│   │   └── App.tsx
│   └── package.json
│
└── README.md
```

## 🚀 설치 및 실행

### 1. 환경 변수 설정

`.env` 파일을 프로젝트 루트에 생성하고 OpenAI API 키를 설정하세요:

```bash
OPENAI_API_KEY=your_api_key_here
```

### 2. Backend 설정

```bash
cd backend

# 가상환경 생성 (선택사항)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
python main.py
```

서버가 `http://localhost:8000`에서 실행됩니다.

### 3. Frontend 설정

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

프론트엔드가 `http://localhost:3000`에서 실행됩니다.

## 📖 사용 방법

### 1. 문서 업로드
1. 관리 페이지로 이동
2. "파일 선택" 버튼 클릭
3. PDF 파일 선택 및 업로드
4. 처리 완료 대기

### 2. 질문하기
1. 채팅 페이지로 이동
2. 질문 입력창에 질문 입력
3. 전송 버튼 클릭 또는 Enter 키
4. AI 답변 및 출처 확인

### 3. 문서 검색
1. 출처 페이지로 이동
2. 검색어 입력
3. 관련 문서 및 유사도 확인

## 🔌 API 엔드포인트

### POST /chat
채팅 메시지 전송
```json
{
  "message": "질문 내용",
  "use_rag": true
}
```

### POST /upload
PDF 파일 업로드
- Form Data: `file` (PDF 파일)

### GET /documents/search
문서 검색
- Query Parameters: `query`, `top_k`

### GET /files
업로드된 파일 목록 조회

### DELETE /files/{filename}
파일 삭제

## 🔧 설정

### 임베딩 모델 변경
`backend/rag/embedder.py`에서 모델 변경:
```python
embedder = Embedder(model="text-embedding-3-large")
```

### 청크 크기 조정
`backend/rag/chunker.py`에서 설정:
```python
chunker = TextChunker(chunk_size=1000, chunk_overlap=100)
```

### LLM 모델 변경
`backend/agent/agent.py`에서 모델 변경:
```python
agent = EduGuideAgent(model_name="gpt-4", temperature=0.7)
```

## 📝 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.

## 🤝 기여

이슈 및 PR은 언제든 환영합니다!

## 📧 문의

프로젝트 관련 문의사항이 있으시면 이슈를 등록해주세요.
