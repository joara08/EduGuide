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