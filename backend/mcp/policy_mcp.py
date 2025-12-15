"""
Policy MCP 서버
학교 규정 정책 관리 및 조회 기능
"""
from typing import List, Dict, Optional
import json
import os


class PolicyMCP:
    """정책 관리 MCP 서버 클래스"""
    
    def __init__(self, policy_db_path: str = "policy_db.json"):
        """
        Args:
            policy_db_path: 정책 데이터베이스 파일 경로
        """
        self.policy_db_path = policy_db_path
        self.policies = self.load_policies()
    
    def load_policies(self) -> Dict:
        """정책 데이터베이스를 로드합니다."""
        if os.path.exists(self.policy_db_path):
            try:
                with open(self.policy_db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"정책 로드 실패: {str(e)}")
                return {}
        return {}
    
    def save_policies(self):
        """정책 데이터베이스를 저장합니다."""
        try:
            with open(self.policy_db_path, "w", encoding="utf-8") as f:
                json.dump(self.policies, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"정책 저장 실패: {str(e)}")
    
    def add_policy(self, category: str, title: str, content: str, source: str = None) -> Dict:
        """
        새로운 정책을 추가합니다.
        
        Args:
            category: 정책 카테고리 (예: "학사", "생활", "복지")
            title: 정책 제목
            content: 정책 내용
            source: 출처 문서명
            
        Returns:
            추가 결과
        """
        if category not in self.policies:
            self.policies[category] = []
        
        policy = {
            "title": title,
            "content": content,
            "source": source
        }
        
        self.policies[category].append(policy)
        self.save_policies()
        
        return {
            "success": True,
            "message": "정책이 추가되었습니다.",
            "policy": policy
        }
    
    def get_policies_by_category(self, category: str) -> List[Dict]:
        """
        카테고리별 정책을 조회합니다.
        
        Args:
            category: 정책 카테고리
            
        Returns:
            해당 카테고리의 정책 리스트
        """
        return self.policies.get(category, [])
    
    def get_all_categories(self) -> List[str]:
        """모든 정책 카테고리를 반환합니다."""
        return list(self.policies.keys())
    
    def search_policies(self, keyword: str) -> List[Dict]:
        """
        키워드로 정책을 검색합니다.
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            검색 결과 리스트
        """
        results = []
        
        for category, policies in self.policies.items():
            for policy in policies:
                if (keyword.lower() in policy["title"].lower() or 
                    keyword.lower() in policy["content"].lower()):
                    results.append({
                        "category": category,
                        **policy
                    })
        
        return results
    
    def get_policy_summary(self) -> Dict:
        """
        정책 데이터베이스의 요약 정보를 반환합니다.
        
        Returns:
            카테고리별 정책 개수
        """
        summary = {}
        for category, policies in self.policies.items():
            summary[category] = len(policies)
        
        return summary
