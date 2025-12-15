import React, { useState } from 'react';
import './SourcePage.css';

interface SearchResult {
  text: string;
  source: string;
  page: number;
  similarity_score: number;
}

const SourcePage: React.FC = () => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;

    setIsSearching(true);
    try {
      const response = await fetch(
        `http://localhost:8000/documents/search?query=${encodeURIComponent(query)}&top_k=10`
      );

      if (!response.ok) {
        throw new Error('검색 실패');
      }

      const data = await response.json();
      setResults(data.results || []);
    } catch (error) {
      console.error('검색 오류:', error);
      alert('검색 중 오류가 발생했습니다.');
    } finally {
      setIsSearching(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <div className="source-page">
      <div className="source-container">
        <h2>📚 문서 검색</h2>
        <p className="description">
          키워드를 입력하여 관련 규정 문서를 검색할 수 있습니다.
        </p>

        <div className="search-box">
          <input
            type="text"
            placeholder="검색어를 입력하세요 (예: 장학금, 휴학, 성적)"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={isSearching}
          />
          <button onClick={handleSearch} disabled={isSearching || !query.trim()}>
            {isSearching ? '🔍 검색 중...' : '🔍 검색'}
          </button>
        </div>

        {results.length > 0 && (
          <div className="results-section">
            <h3>검색 결과 ({results.length}개)</h3>
            <div className="results-list">
              {results.map((result, index) => (
                <div key={index} className="result-item">
                  <div className="result-header">
                    <span className="result-index">#{index + 1}</span>
                    <span className="result-source">
                      📄 {result.source} (페이지 {result.page})
                    </span>
                    <span className="result-score">
                      유사도: {(result.similarity_score * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div className="result-content">
                    <p>{result.text}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {!isSearching && results.length === 0 && query && (
          <div className="no-results">
            <p>검색 결과가 없습니다.</p>
            <p>다른 키워드로 검색해보세요.</p>
          </div>
        )}

        {!query && (
          <div className="search-tips">
            <h3>💡 검색 팁</h3>
            <ul>
              <li>구체적인 키워드를 사용하세요 (예: "장학금 신청")</li>
              <li>여러 단어로 검색하면 더 정확한 결과를 얻을 수 있습니다</li>
              <li>결과는 유사도 순으로 정렬됩니다</li>
              <li>각 결과에는 출처 문서와 페이지가 표시됩니다</li>
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export default SourcePage;
