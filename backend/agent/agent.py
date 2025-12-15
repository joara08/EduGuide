"""
AI Agent 모듈
LangChain 기반 대화형 AI 에이전트
"""
import os
from typing import List, Dict, Optional
from google import genai
from google.genai import types
import sys

# 부모 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.pdf_rag_mcp import PDFRagMCP
from mcp.policy_mcp import PolicyMCP


class EduGuideAgent:
    """교육 가이드 AI 에이전트"""
    
    def __init__(
        self,
        model_name: str = "gemini-2.0-flash-exp",
        temperature: float = 0.7
    ):
        """
        Args:
            model_name: 사용할 Gemini 모델명
            temperature: 생성 다양성 조절 (0-1)
        """
        # Google Vertex AI 설정
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
        
        if not credentials_path or not project:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS 및 GOOGLE_CLOUD_PROJECT 환경 변수가 설정되지 않았습니다.")
        
        # 환경 변수 설정
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_path
        
        # GenAI 클라이언트 초기화
        self.client = genai.Client(
            vertexai=True,
            project=project,
            location=location
        )
        
        self.model_name = model_name
        self.temperature = temperature
        
        # MCP 서버 초기화
        self.pdf_rag_mcp = PDFRagMCP()
        self.policy_mcp = PolicyMCP()
        
        # 대화 히스토리
        self.conversation_history = []
        
        # 시스템 프롬프트
        self.system_prompt = """당신은 학교 규정을 안내하는 친절한 AI 어시스턴트입니다.

주요 역할:
1. 학생들의 학교 규정 관련 질문에 답변합니다.
2. 제공된 문서 컨텍스트를 기반으로 정확한 정보를 제공합니다.
3. 답변 시 반드시 출처(문서명, 페이지)를 명시합니다.
4. 문서에 없는 내용은 "해당 정보를 찾을 수 없습니다"라고 답합니다.

답변 형식:
- 명확하고 간결하게 답변합니다.
- 관련 규정의 조항을 인용합니다.
- 출처를 "📄 출처: [문서명] (페이지 X)" 형식으로 표시합니다.
"""
    
    def chat(self, user_message: str, use_rag: bool = True) -> Dict:
        """
        사용자 메시지에 대한 응답을 생성합니다.
        
        Args:
            user_message: 사용자 질문
            use_rag: RAG 검색 사용 여부
            
        Returns:
            응답 딕셔너리 (answer, sources)
        """
        try:
            # RAG 컨텍스트 가져오기
            context = ""
            sources = []
            
            if use_rag:
                # PDF RAG에서 관련 문서 검색
                search_results = self.pdf_rag_mcp.search_documents(user_message, top_k=3)
                
                if search_results:
                    # 컨텍스트 구성
                    context_parts = ["관련 문서 내용:"]
                    for i, result in enumerate(search_results, 1):
                        context_parts.append(
                            f"\n[문서 {i}]\n"
                            f"출처: {result['source']} (페이지 {result['page']})\n"
                            f"내용: {result['text']}\n"
                        )
                        sources.append({
                            "source": result['source'],
                            "page": result['page'],
                            "text": result['text'][:200] + "..."  # 미리보기
                        })
                    
                    context = "\n".join(context_parts)
            
            # 프롬프트 구성
            prompt_parts = [self.system_prompt]
            
            # 대화 히스토리 추가 (최근 5개)
            for msg in self.conversation_history[-5:]:
                if msg["role"] == "user":
                    prompt_parts.append(f"사용자: {msg['content']}")
                elif msg["role"] == "assistant":
                    prompt_parts.append(f"어시스턴트: {msg['content']}")
            
            # 현재 질문 추가 (컨텍스트 포함)
            if context:
                prompt_parts.append(f"{context}\n\n사용자 질문: {user_message}")
            else:
                prompt_parts.append(f"사용자: {user_message}")
            
            full_prompt = "\n\n".join(prompt_parts)
            
            # LLM 호출
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part(text=full_prompt)]
                )
            ]
            
            generate_content_config = types.GenerateContentConfig(
                temperature=self.temperature,
                top_p=0.95,
                max_output_tokens=8192,
                safety_settings=[
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
                ]
            )
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=generate_content_config
            )
            
            answer = response.text
            
            # 대화 히스토리 업데이트
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": answer
            })
            
            return {
                "answer": answer,
                "sources": sources
            }
            
        except Exception as e:
            return {
                "answer": f"죄송합니다. 오류가 발생했습니다: {str(e)}",
                "sources": []
            }
    
    def clear_history(self):
        """대화 히스토리를 초기화합니다."""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict]:
        """대화 히스토리를 반환합니다."""
        return self.conversation_history
