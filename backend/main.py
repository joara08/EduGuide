"""
EduGuide FastAPI 메인 서버
채팅 및 PDF 업로드 API 제공
"""
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import shutil
import sys

# 현재 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.agent import EduGuideAgent
from mcp.pdf_rag_mcp import PDFRagMCP


# FastAPI 앱 초기화
app = FastAPI(
    title="EduGuide API",
    description="학교 규정 AI 가이드 시스템",
    version="1.0.0"
)

# CORS 설정 (프론트엔드 연동)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React 개발 서버
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 업로드 디렉토리 설정
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# AI Agent 초기화
agent = EduGuideAgent()
pdf_rag_mcp = PDFRagMCP(upload_dir=UPLOAD_DIR)


# Request/Response 모델
class ChatRequest(BaseModel):
    message: str
    use_rag: bool = True


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict]


class UploadResponse(BaseModel):
    success: bool
    message: str
    filename: str
    total_pages: Optional[int] = None
    total_chunks: Optional[int] = None


# API 엔드포인트

@app.get("/")
async def root():
    """API 상태 확인"""
    return {
        "status": "running",
        "service": "EduGuide API",
        "version": "1.0.0"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    채팅 API
    사용자 질문에 대한 AI 응답 생성
    """
    try:
        result = agent.chat(request.message, use_rag=request.use_rag)
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """
    PDF 업로드 API
    PDF 파일을 업로드하고 RAG 시스템에 추가
    """
    # 파일 확장자 확인
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="PDF 파일만 업로드 가능합니다.")
    
    try:
        import re
        import uuid
        from datetime import datetime
        
        # 파일명을 안전한 형식으로 변경 (한글/특수문자 제거)
        original_filename = file.filename
        # 확장자 분리
        name_without_ext = original_filename.rsplit('.', 1)[0]
        # 영문, 숫자, 하이픈, 언더스코어만 허용
        safe_name = re.sub(r'[^a-zA-Z0-9\-_]', '_', name_without_ext)
        # 타임스탬프 추가하여 중복 방지
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_filename = f"{safe_name}_{timestamp}.pdf"
        
        # 파일 저장
        file_path = os.path.join(UPLOAD_DIR, new_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # PDF 처리
        result = pdf_rag_mcp.process_pdf(file_path)
        
        if result["success"]:
            return UploadResponse(
                success=True,
                message="PDF 업로드 및 처리 완료",
                filename=new_filename,
                total_pages=result.get("total_pages"),
                total_chunks=result.get("total_chunks")
            )
        else:
            raise HTTPException(status_code=500, detail=result["message"])
            
    except Exception as e:
        import traceback
        error_detail = f"업로드 실패: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)  # 콘솔에 에러 출력
        raise HTTPException(status_code=500, detail=f"업로드 실패: {str(e)}")


@app.get("/history")
async def get_history():
    """대화 히스토리 조회"""
    return {
        "history": agent.get_history()
    }


@app.post("/history/clear")
async def clear_history():
    """대화 히스토리 초기화"""
    agent.clear_history()
    return {
        "success": True,
        "message": "대화 히스토리가 초기화되었습니다."
    }


@app.get("/documents/search")
async def search_documents(query: str, top_k: int = 5):
    """
    문서 검색 API
    쿼리와 관련된 문서 검색
    """
    try:
        results = pdf_rag_mcp.search_documents(query, top_k)
        return {
            "query": query,
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/files")
async def list_files():
    """업로드된 파일 목록 조회"""
    try:
        files = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(".pdf")]
        return {
            "files": files,
            "total": len(files)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/files/{filename}")
async def delete_file(filename: str):
    """파일 삭제"""
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="파일을 찾을 수 없습니다.")
    
    try:
        os.remove(file_path)
        return {
            "success": True,
            "message": f"{filename} 삭제 완료"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
