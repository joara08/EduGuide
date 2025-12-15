"""
PDF 파일 로더 모듈
PDF 파일에서 텍스트를 추출하고 메타데이터를 함께 저장
"""
import os
from typing import List, Dict
import fitz  # PyMuPDF


class PDFLoader:
    """PDF 파일에서 텍스트를 추출하는 클래스"""
    
    def __init__(self, upload_dir: str = "uploads"):
        """
        Args:
            upload_dir: PDF 파일이 업로드되는 디렉토리
        """
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
    
    def load_pdf(self, pdf_path: str) -> List[Dict]:
        """
        PDF 파일에서 텍스트를 추출합니다.
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            페이지별 텍스트와 메타데이터를 담은 딕셔너리 리스트
            [{"text": "내용", "metadata": {"page": 1, "source": "파일명"}}]
        """
        documents = []
        
        try:
            # PDF 문서 열기
            doc = fitz.open(pdf_path)
            filename = os.path.basename(pdf_path)
            
            # 각 페이지에서 텍스트 추출
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                
                # 빈 페이지 건너뛰기
                if text.strip():
                    documents.append({
                        "text": text,
                        "metadata": {
                            "page": page_num + 1,
                            "source": filename,
                            "total_pages": len(doc)
                        }
                    })
            
            doc.close()
            return documents
            
        except Exception as e:
            raise Exception(f"PDF 로드 중 오류 발생: {str(e)}")
    
    def load_multiple_pdfs(self, pdf_paths: List[str]) -> List[Dict]:
        """
        여러 PDF 파일에서 텍스트를 추출합니다.
        
        Args:
            pdf_paths: PDF 파일 경로 리스트
            
        Returns:
            모든 문서의 텍스트와 메타데이터
        """
        all_documents = []
        
        for pdf_path in pdf_paths:
            docs = self.load_pdf(pdf_path)
            all_documents.extend(docs)
        
        return all_documents
