import React, { useState, useEffect } from 'react';
import './AdminPage.css';

interface FileInfo {
  name: string;
  size?: number;
}

const AdminPage: React.FC = () => {
  const [files, setFiles] = useState<string[]>([]);
  const [uploadStatus, setUploadStatus] = useState<string>('');
  const [isUploading, setIsUploading] = useState(false);

  useEffect(() => {
    loadFiles();
  }, []);

  const loadFiles = async () => {
    try {
      const response = await fetch('http://localhost:8000/files');
      const data = await response.json();
      setFiles(data.files || []);
    } catch (error) {
      console.error('파일 목록 로드 오류:', error);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.pdf')) {
      setUploadStatus('❌ PDF 파일만 업로드 가능합니다.');
      return;
    }

    setIsUploading(true);
    setUploadStatus('📤 업로드 중...');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        throw new Error('업로드 실패');
      }

      const data = await response.json();
      setUploadStatus(
        `✅ 업로드 완료: ${data.filename}\n` +
        `총 페이지: ${data.total_pages}, 청크: ${data.total_chunks}`
      );
      
      // 파일 목록 새로고침
      loadFiles();
    } catch (error) {
      console.error('업로드 오류:', error);
      setUploadStatus('❌ 업로드 실패. 다시 시도해주세요.');
    } finally {
      setIsUploading(false);
      // 입력 초기화
      event.target.value = '';
    }
  };

  const handleDeleteFile = async (filename: string) => {
    if (!window.confirm(`${filename}을(를) 삭제하시겠습니까?`)) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/files/${filename}`, {
        method: 'DELETE'
      });

      if (!response.ok) {
        throw new Error('삭제 실패');
      }

      setUploadStatus(`✅ ${filename} 삭제 완료`);
      loadFiles();
    } catch (error) {
      console.error('삭제 오류:', error);
      setUploadStatus('❌ 삭제 실패. 다시 시도해주세요.');
    }
  };

  return (
    <div className="admin-page">
      <div className="admin-container">
        <h2>📁 문서 관리</h2>

        <div className="upload-section">
          <h3>PDF 업로드</h3>
          <div className="upload-box">
            <label htmlFor="file-upload" className="upload-label">
              📄 파일 선택
            </label>
            <input
              id="file-upload"
              type="file"
              accept=".pdf"
              onChange={handleFileUpload}
              disabled={isUploading}
              style={{ display: 'none' }}
            />
          </div>
          {uploadStatus && (
            <div className={`upload-status ${uploadStatus.includes('❌') ? 'error' : 'success'}`}>
              {uploadStatus}
            </div>
          )}
        </div>

        <div className="files-section">
          <h3>업로드된 파일 ({files.length})</h3>
          {files.length === 0 ? (
            <p className="no-files">업로드된 파일이 없습니다.</p>
          ) : (
            <ul className="files-list">
              {files.map((file, index) => (
                <li key={index} className="file-item">
                  <span className="file-icon">📄</span>
                  <span className="file-name">{file}</span>
                  <button
                    className="delete-button"
                    onClick={() => handleDeleteFile(file)}
                  >
                    🗑️ 삭제
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="info-section">
          <h3>ℹ️ 사용 안내</h3>
          <ul>
            <li>PDF 형식의 학교 규정 문서를 업로드하세요.</li>
            <li>업로드된 문서는 자동으로 분석되어 AI 검색에 사용됩니다.</li>
            <li>문서 처리에는 몇 초에서 몇 분이 소요될 수 있습니다.</li>
            <li>여러 문서를 업로드하면 모든 문서에서 검색합니다.</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default AdminPage;
