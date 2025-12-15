"""
벡터 스토어 모듈
FAISS를 사용한 벡터 저장 및 유사도 검색
"""
import os
import pickle
from typing import List, Dict, Tuple
import numpy as np
import faiss


class VectorStore:
    """FAISS 기반 벡터 스토어 클래스"""
    
    def __init__(self, dimension: int = 768, index_path: str = "vector_index"):
        """
        Args:
            dimension: 임베딩 벡터 차원 (Gemini embedding-001: 768)
            index_path: 인덱스 저장 경로
        """
        self.dimension = dimension
        self.index_path = index_path
        self.index = None
        self.documents = []
        
        # 인덱스 초기화
        self.initialize_index()
    
    def initialize_index(self):
        """FAISS 인덱스를 초기화합니다."""
        # L2 거리 기반 인덱스 생성
        self.index = faiss.IndexFlatL2(self.dimension)
    
    def add_documents(self, documents: List[Dict], embeddings: List[List[float]]):
        """
        문서와 임베딩을 벡터 스토어에 추가합니다.
        
        Args:
            documents: 메타데이터를 포함한 문서 리스트
            embeddings: 문서에 대한 임베딩 벡터 리스트
        """
        if len(documents) != len(embeddings):
            raise ValueError("문서 수와 임베딩 수가 일치하지 않습니다.")
        
        # 임베딩을 numpy 배열로 변환
        embeddings_array = np.array(embeddings, dtype=np.float32)
        
        # FAISS 인덱스에 추가
        self.index.add(embeddings_array)
        
        # 문서 메타데이터 저장
        self.documents.extend(documents)
    
    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict]:
        """
        쿼리와 유사한 문서를 검색합니다.
        
        Args:
            query_embedding: 쿼리 임베딩 벡터
            top_k: 반환할 상위 결과 수
            
        Returns:
            유사도가 높은 문서 리스트 (거리 점수 포함)
        """
        if self.index.ntotal == 0:
            return []
        
        # 쿼리 임베딩을 numpy 배열로 변환
        query_array = np.array([query_embedding], dtype=np.float32)
        
        # 검색 수행
        distances, indices = self.index.search(query_array, min(top_k, self.index.ntotal))
        
        # 결과 구성
        results = []
        for distance, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                result = {
                    "document": self.documents[idx],
                    "distance": float(distance),
                    "similarity_score": 1 / (1 + float(distance))  # 거리를 유사도로 변환
                }
                results.append(result)
        
        return results
    
    def save(self, path: str = None):
        """
        인덱스와 문서를 디스크에 저장합니다.
        
        Args:
            path: 저장 경로 (기본값: self.index_path)
        """
        if path is None:
            path = self.index_path
        
        os.makedirs(path, exist_ok=True)
        
        # FAISS 인덱스 저장
        faiss.write_index(self.index, os.path.join(path, "index.faiss"))
        
        # 문서 메타데이터 저장
        with open(os.path.join(path, "documents.pkl"), "wb") as f:
            pickle.dump(self.documents, f)
    
    def load(self, path: str = None):
        """
        디스크에서 인덱스와 문서를 로드합니다.
        
        Args:
            path: 로드 경로 (기본값: self.index_path)
        """
        if path is None:
            path = self.index_path
        
        index_file = os.path.join(path, "index.faiss")
        documents_file = os.path.join(path, "documents.pkl")
        
        if os.path.exists(index_file) and os.path.exists(documents_file):
            # FAISS 인덱스 로드
            self.index = faiss.read_index(index_file)
            
            # 문서 메타데이터 로드
            with open(documents_file, "rb") as f:
                self.documents = pickle.load(f)
        else:
            # 파일이 없으면 새로 초기화
            self.initialize_index()
    
    def clear(self):
        """인덱스와 문서를 초기화합니다."""
        self.initialize_index()
        self.documents = []
