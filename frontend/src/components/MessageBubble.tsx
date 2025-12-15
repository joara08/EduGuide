import React, { useState } from 'react';
import './MessageBubble.css';

interface MessageBubbleProps {
  role: 'user' | 'assistant';
  content: string;
  sources?: Array<{
    source: string;
    page: number;
    text: string;
  }>;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ role, content, sources }) => {
  const [showSources, setShowSources] = useState(false);

  return (
    <div className={`message-bubble ${role}`}>
      <div className="message-avatar">
        {role === 'user' ? '👤' : '🤖'}
      </div>
      <div className="message-content">
        <div className="message-text">
          {content}
        </div>
        {sources && sources.length > 0 && (
          <div className="message-sources">
            <button
              className="sources-toggle"
              onClick={() => setShowSources(!showSources)}
            >
              📄 출처 {sources.length}개 {showSources ? '▼' : '▶'}
            </button>
            {showSources && (
              <div className="sources-list">
                {sources.map((source, index) => (
                  <div key={index} className="source-item">
                    <div className="source-header">
                      <strong>📑 {source.source}</strong>
                      <span className="source-page">페이지 {source.page}</span>
                    </div>
                    <div className="source-preview">
                      {source.text}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default MessageBubble;
