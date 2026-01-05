import React, { useState } from 'react';
import { Upload, Youtube, Loader2, FileText, Sparkles, BookOpen, Brain, MessageSquare, BarChart3 } from 'lucide-react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

function App() {
  const [file, setFile] = useState(null);
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('upload');
  const [activeResultTab, setActiveResultTab] = useState('summary');

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError('');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);

    const formData = new FormData();

    if (activeTab === 'upload' && file) {
      formData.append('file', file);
    } else if (activeTab === 'youtube' && youtubeUrl) {
      formData.append('youtube_url', youtubeUrl);
    } else {
      setError('Please provide a file or YouTube URL');
      setLoading(false);
      return;
    }

    try {
      const response = await axios.post(`${API_URL}/process`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResult(response.data);
      setActiveResultTab('summary');
    } catch (err) {
      setError(err.response?.data?.error || 'An error occurred during processing');
    } finally {
      setLoading(false);
    }
  };

  const getDifficultyColor = (level) => {
    switch (level?.toLowerCase()) {
      case 'easy':
        return 'difficulty-easy';
      case 'medium':
        return 'difficulty-medium';
      case 'hard':
        return 'difficulty-hard';
      default:
        return 'difficulty-medium';
    }
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="container">
          <div className="header-content">
            <div className="logo-section">
              <div className="logo-icon">
                <Sparkles size={32} />
              </div>
              <div className="logo-text">
                <h1>Lecture Notes AI</h1>
                <p>Transform lectures into study materials</p>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="main">
        <div className="container">
          {/* Upload Section */}
          <div className="upload-card">
            <div className="tab-buttons">
              <button
                onClick={() => setActiveTab('upload')}
                className={`tab-button ${activeTab === 'upload' ? 'active' : ''}`}
              >
                <Upload size={20} />
                Upload File
              </button>
              <button
                onClick={() => setActiveTab('youtube')}
                className={`tab-button ${activeTab === 'youtube' ? 'active' : ''}`}
              >
                <Youtube size={20} />
                YouTube URL
              </button>
            </div>

            <form onSubmit={handleSubmit} className="upload-form">
              {activeTab === 'upload' ? (
                <div className="file-upload-area">
                  <label className="file-label">Upload Lecture File</label>
                  <div className="file-dropzone">
                    <FileText size={48} className="dropzone-icon" />
                    <div className="dropzone-content">
                      <label className="file-input-label">
                        <span>Upload a file</span>
                        <input
                          type="file"
                          className="file-input"
                          accept=".mp3,.wav,.m4a,.pdf,.docx,.mp4,.mkv,.mov"
                          onChange={handleFileChange}
                        />
                      </label>
                      <p className="dropzone-text">or drag and drop</p>
                    </div>
                    <p className="file-types">Audio, PDF, DOCX, or Video files</p>
                    {file && (
                      <p className="selected-file">Selected: {file.name}</p>
                    )}
                  </div>
                </div>
              ) : (
                <div className="youtube-input-area">
                  <label className="youtube-label">YouTube Video URL</label>
                  <input
                    type="url"
                    value={youtubeUrl}
                    onChange={(e) => setYoutubeUrl(e.target.value)}
                    placeholder="https://www.youtube.com/watch?v=..."
                    className="youtube-input"
                  />
                </div>
              )}

              {error && (
                <div className="error-message">
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={loading}
                className="submit-button"
              >
                {loading ? (
                  <>
                    <Loader2 className="spinner" size={20} />
                    Processing...
                  </>
                ) : (
                  'Process Lecture'
                )}
              </button>
            </form>
          </div>

          {/* Results Section */}
          {result && (
            <div className="results-section">
              {/* Results Tabs */}
              <div className="results-tabs">
                <button
                  onClick={() => setActiveResultTab('summary')}
                  className={`result-tab ${activeResultTab === 'summary' ? 'active' : ''}`}
                >
                  <BookOpen size={20} />
                  Summary
                </button>
                <button
                  onClick={() => setActiveResultTab('flashcards')}
                  className={`result-tab ${activeResultTab === 'flashcards' ? 'active' : ''}`}
                >
                  <Brain size={20} />
                  Flashcards
                </button>
                <button
                  onClick={() => setActiveResultTab('quiz')}
                  className={`result-tab ${activeResultTab === 'quiz' ? 'active' : ''}`}
                >
                  <MessageSquare size={20} />
                  Quiz
                </button>
                <button
                  onClick={() => setActiveResultTab('transcript')}
                  className={`result-tab ${activeResultTab === 'transcript' ? 'active' : ''}`}
                >
                  <FileText size={20} />
                  Transcript
                </button>
              </div>

              {/* Summary Tab */}
              {activeResultTab === 'summary' && (
                <div className="result-content">
                  <div className="summary-card">
                    <div className="summary-header">
                      <h2>Summary</h2>
                      <span className={`difficulty-badge ${getDifficultyColor(result.difficulty?.level)}`}>
                        {result.difficulty?.level || 'Medium'} Level
                      </span>
                    </div>
                    <p className="summary-text">{result.summary}</p>
                  </div>

                  <div className="keywords-card">
                    <h2>Key Topics</h2>
                    <div className="keywords-list">
                      {result.keywords?.map((keyword, index) => (
                        <span key={index} className="keyword-badge">
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>

                  {result.difficulty && (
                    <div className="stats-card">
                      <h2>
                        <BarChart3 size={24} />
                        Content Analysis
                      </h2>
                      <div className="stats-grid">
                        <div className="stat-item">
                          <span className="stat-label">Total Words</span>
                          <span className="stat-value">{result.difficulty.total_words}</span>
                        </div>
                        <div className="stat-item">
                          <span className="stat-label">Unique Words</span>
                          <span className="stat-value">{result.difficulty.unique_words}</span>
                        </div>
                        <div className="stat-item">
                          <span className="stat-label">Avg Sentence Length</span>
                          <span className="stat-value">{result.difficulty.avg_sentence_length}</span>
                        </div>
                        <div className="stat-item">
                          <span className="stat-label">Technical Density</span>
                          <span className="stat-value">{result.difficulty.technical_density}%</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Flashcards Tab */}
              {activeResultTab === 'flashcards' && (
                <div className="result-content">
                  <div className="flashcards-grid">
                    {result.flashcards?.map((card, index) => (
                      <div key={index} className="flashcard">
                        <h3 className="flashcard-term">{card.term}</h3>
                        <p className="flashcard-definition">{card.definition}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Quiz Tab */}
              {activeResultTab === 'quiz' && (
                <div className="result-content">
                  <div className="quiz-section">
                    <h2>Multiple Choice Questions</h2>
                    {result.quiz?.mcq?.map((question, index) => (
                      <div key={index} className="quiz-question">
                        <p className="question-text">{question.question}</p>
                        <div className="options-list">
                          {question.options?.map((option, optIndex) => (
                            <div
                              key={optIndex}
                              className={`option-item ${option === question.answer ? 'correct' : ''}`}
                            >
                              {option}
                            </div>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Transcript Tab */}
              {activeResultTab === 'transcript' && (
                <div className="result-content">
                  <div className="transcript-card">
                    <h2>Full Transcript</h2>
                    <p className="transcript-text">{result.transcript}</p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;