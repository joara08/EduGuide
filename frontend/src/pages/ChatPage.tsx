import React, { useState, useEffect, useRef } from 'react';
import ChatBox from '../components/ChatBox';
import MessageBubble from '../components/MessageBubble';
import './ChatPage.css';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  sources?: Array<{
    source: string;
    page: number;
    text: string;
  }>;
}

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (message: string) => {
    // 사용자 메시지 추가
    const userMessage: Message = {
      role: 'user',
      content: message
    };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // API 호출
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: message,
          use_rag: true
        })
      });

      if (!response.ok) {
        throw new Error('API 호출 실패');
      }

      const data = await response.json();

      // AI 응답 추가
      const assistantMessage: Message = {
        role: 'assistant',
        content: data.answer,
        sources: data.sources
      };
      setMessages(prev => [...prev, assistantMessage]);

    } catch (error) {
      console.error('채팅 오류:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: '죄송합니다. 오류가 발생했습니다. 다시 시도해주세요.'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearChat = async () => {
    try {
      await fetch('http://localhost:8000/history/clear', {
        method: 'POST'
      });
      setMessages([]);
    } catch (error) {
      console.error('히스토리 초기화 오류:', error);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (file.type !== 'application/pdf') {
      alert('PDF 파일만 업로드 가능합니다.');
      return;
    }

    setIsUploading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        throw new Error('파일 업로드 실패');
      }

      const data = await response.json();
      alert('PDF 파일이 성공적으로 업로드되었습니다!');
      
      // 파일 입력 초기화
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    } catch (error) {
      console.error('파일 업로드 오류:', error);
      alert('파일 업로드 중 오류가 발생했습니다.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="chat-page">
      <div className="chat-container">
        <div className="chat-header">
          <h2>규정 문의 채팅</h2>
          <div className="header-buttons">
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileUpload}
              accept=".pdf"
              style={{ display: 'none' }}
            />
            <button 
              className="upload-button" 
              onClick={handleUploadClick}
              disabled={isUploading}
            >
              {isUploading ? '📤 업로드 중...' : '📄 PDF 업로드'}
            </button>
            {messages.length > 0 && (
              <button className="clear-button" onClick={handleClearChat}>
                🗑️ 대화 초기화
              </button>
            )}
          </div>
        </div>

        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="welcome-message">
              <h3>안녕하세요! 👋</h3>
              <p>학교 규정에 대해 무엇이든 물어보세요.</p>
              <div className="example-questions">
                <p>예시 질문:</p>
                <ul>
                  <li>장학금 신청 방법이 궁금해요</li>
                  <li>휴학 절차를 알려주세요</li>
                  <li>성적 이의신청은 어떻게 하나요?</li>
                </ul>
              </div>
            </div>
          ) : (
            messages.map((msg, index) => (
              <MessageBubble
                key={index}
                role={msg.role}
                content={msg.content}
                sources={msg.sources}
              />
            ))
          )}
          {isLoading && (
            <div className="loading-indicator">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <ChatBox onSendMessage={handleSendMessage} disabled={isLoading} />
      </div>
    </div>
  );
};

export default ChatPage;
