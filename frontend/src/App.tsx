import React from 'react';
import ChatPage from './pages/ChatPage';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="app-header">
        <h1>🎓 EduGuide</h1>
        <p>학교 규정 AI 가이드</p>
      </header>

      <main className="app-main">
        <ChatPage />
      </main>
    </div>
  );
}

export default App;
