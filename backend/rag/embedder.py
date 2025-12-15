"""
임베딩 모듈
텍스트를 벡터로 변환
"""
from typing import List
from google import genai
from google.genai import types
import os


class Embedder:
    """텍스트를 벡터로 변환하는 클래스"""
    
    def __init__(self, model: str = "text-embedding-004"):
        """
        Args:
            model: Google 임베딩 모델명
        """
        self.model = model
        
        # Google Vertex AI 설정
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
        
        if not credentials_path or not project:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS 및 GOOGLE_CLOUD_PROJECT 환경 변수가 설정되지 않았습니다.")
        
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_path
        
        # GenAI 클라이언트 초기화
        self.client = genai.Client(
            vertexai=True,
            project=project,
            location=location
        )
    
    def embed_text(self, text: str) -> List[float]:
        """
        단일 텍스트를 임베딩합니다.
        
        Args:
            text: 임베딩할 텍스트
            
        Returns:
            임베딩 벡터
        """
        try:
            response = self.client.models.embed_content(
                model=self.model,
                contents=[types.Content(parts=[types.Part(text=text)])],
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
            )
            return response.embeddings[0].values
        except Exception as e:
            raise Exception(f"임베딩 생성 중 오류 발생: {str(e)}")
            
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        여러 텍스트를 임베딩합니다.
        
        Args:
            texts: 임베딩할 텍스트 리스트
            
        Returns:
            임베딩 벡터 리스트
        """
        embeddings = []
        
        # Vertex AI는 배치 처리 가능
        try:
            contents = [types.Content(parts=[types.Part(text=text)]) for text in texts]
            response = self.client.models.embed_content(
                model=self.model,
                contents=contents,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
            )
            embeddings = [emb.values for emb in response.embeddings]
        except Exception as e:
            raise Exception(f"임베딩 생성 중 오류 발생: {str(e)}")
        
        return embeddings
        # Gemini는 개별 처리
        for text in texts:
            try:
                result = genai.embed_content(
                    model=self.model,
                    content=text,
                    task_type="retrieval_document"
                )
                embeddings.append(result['embedding'])
            except Exception as e:
                raise Exception(f"임베딩 생성 중 오류 발생: {str(e)}")
        
        return embeddings
