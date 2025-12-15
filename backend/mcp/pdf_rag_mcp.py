"""
PDF RAG MCP 서버
PDF 문서 업로드, 처리, 검색 기능 제공
"""
from typing import List, Dict, Optional
import os
import sys

# 부모 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.pdf_loader import PDFLoader
from rag.chunker import TextChunker
from rag.embedder import Embedder
from rag.vector_store import VectorStore


class PDFRagMCP:
    """PDF RAG MCP 서버 클래스"""
    
    def __init__(
        self,
        upload_dir: str = "uploads",
        index_path: str = "vector_index"
    ):
        """
        Args:
            upload_dir: PDF 업로드 디렉토리
            index_path: 벡터 인덱스 저장 경로
        """
        self.upload_dir = upload_dir
        self.pdf_loader = PDFLoader(upload_dir)
        self.chunker = TextChunker(chunk_size=500, chunk_overlap=50)
        self.embedder = Embedder()
        self.vector_store = VectorStore(index_path=index_path)
        
        # 기존 인덱스 로드 시도
        self.vector_store.load()
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """
        PDF 파일을 처리하여 벡터 스토어에 추가합니다.
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            처리 결과 정보
        """
        try:
            # 1. PDF에서 텍스트 추출
            documents = self.pdf_loader.load_pdf(pdf_path)
            
            # 2. 텍스트를 청크로 분할
            chunked_docs = self.chunker.chunk_documents(documents)
            
            # 3. 텍스트 임베딩 생성
            texts = [doc["text"] for doc in chunked_docs]
            embeddings = self.embedder.embed_texts(texts)
            
            # 4. 벡터 스토어에 추가
            self.vector_store.add_documents(chunked_docs, embeddings)
            
            # 5. 인덱스 저장
            self.vector_store.save()
            
            return {
                "success": True,
                "message": "PDF 처리 완료",
                "total_pages": len(documents),
                "total_chunks": len(chunked_docs)
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"PDF 처리 실패: {str(e)}"
            }
    
    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        쿼리와 관련된 문서를 검색합니다.
        
        Args:
            query: 검색 쿼리
            top_k: 반환할 상위 결과 수
            
        Returns:
            검색 결과 리스트
        """
        try:
            # 쿼리 임베딩
            query_embedding = self.embedder.embed_text(query)
            
            # 벡터 검색
            results = self.vector_store.search(query_embedding, top_k)
            
            # 결과 포맷팅
            formatted_results = []
            for result in results:
                doc = result["document"]
                formatted_results.append({
                    "text": doc["text"],
                    "source": doc["metadata"]["source"],
                    "page": doc["metadata"]["page"],
                    "similarity_score": result["similarity_score"]
                })
            
            return formatted_results
            
        except Exception as e:
            raise Exception(f"문서 검색 실패: {str(e)}")
    
    def get_context_for_query(self, query: str, top_k: int = 3) -> str:
        """
        쿼리에 대한 컨텍스트를 생성합니다.
        
        Args:
            query: 검색 쿼리
            top_k: 사용할 상위 결과 수
            
        Returns:
            컨텍스트 문자열
        """
        results = self.search_documents(query, top_k)
        
        if not results:
            return "관련 문서를 찾을 수 없습니다."
        
        # 컨텍스트 구성
        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(
                f"[출처 {i}: {result['source']} (페이지 {result['page']})]\n"
                f"{result['text']}\n"
            )
        
        return "\n".join(context_parts)
    
    def clear_index(self):
        """벡터 인덱스를 초기화합니다."""
        self.vector_store.clear()
        self.vector_store.save()
