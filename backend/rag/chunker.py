"""
텍스트 청킹 모듈
긴 문서를 일정 크기의 청크로 분할
"""
from typing import List, Dict


class TextChunker:
    """텍스트를 일정 크기로 분할하는 클래스"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        Args:
            chunk_size: 각 청크의 최대 문자 수
            chunk_overlap: 청크 간 중복 문자 수
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str) -> List[str]:
        """
        텍스트를 청크로 분할합니다.
        
        Args:
            text: 분할할 텍스트
            
        Returns:
            분할된 텍스트 청크 리스트
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            # 청크 끝 위치 계산
            end = start + self.chunk_size
            
            # 마지막 청크가 아니면 문장 경계에서 자르기 시도
            if end < text_length:
                # 마침표, 느낌표, 물음표로 끝나는 위치 찾기
                for i in range(end, start + self.chunk_overlap, -1):
                    if text[i] in '.!?\n':
                        end = i + 1
                        break
            
            # 청크 추가
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # 다음 시작 위치 (중복 고려)
            start = end - self.chunk_overlap if end < text_length else text_length
        
        return chunks
    
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        문서 리스트를 청크로 분할합니다.
        
        Args:
            documents: 문서 딕셔너리 리스트
            
        Returns:
            청크로 분할된 문서 리스트 (메타데이터 포함)
        """
        chunked_documents = []
        
        for doc in documents:
            text = doc["text"]
            metadata = doc["metadata"]
            
            # 텍스트를 청크로 분할
            chunks = self.split_text(text)
            
            # 각 청크에 메타데이터 추가
            for i, chunk in enumerate(chunks):
                chunked_documents.append({
                    "text": chunk,
                    "metadata": {
                        **metadata,
                        "chunk_id": i,
                        "total_chunks": len(chunks)
                    }
                })
        
        return chunked_documents
