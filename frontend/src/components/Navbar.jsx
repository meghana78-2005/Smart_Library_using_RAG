import React from 'react';
import { BookOpen, Search, GraduationCap, MessageSquare, Database, CheckCircle2, AlertCircle } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, health, healthError }) {
  const isHealthy = health && health.status === 'ok' && health.database?.status === 'connected';
  const totalBooks = health?.database?.total_books;
  const totalRecs = health?.database?.total_recommendations;

  return (
    <header className="navbar-container">
      <div className="navbar-content">
        <div className="navbar-brand" onClick={() => setActiveTab('search')}>
          <div className="brand-icon-wrapper">
            <BookOpen className="brand-icon" />
          </div>
          <div>
            <h1 className="brand-title">JNTUK R23 Smart Library</h1>
            <p className="brand-subtitle">AI-Powered Catalog & RAG Conversational Assistant</p>
          </div>
        </div>

        <nav className="navbar-tabs">
          <button
            className={`nav-tab ${activeTab === 'search' ? 'active' : ''}`}
            onClick={() => setActiveTab('search')}
          >
            <Search size={18} />
            <span>Library Search</span>
          </button>
          <button
            className={`nav-tab ${activeTab === 'courses' ? 'active' : ''}`}
            onClick={() => setActiveTab('courses')}
          >
            <GraduationCap size={18} />
            <span>Course Explorer</span>
          </button>
          <button
            className={`nav-tab ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <MessageSquare size={18} />
            <span>AI Assistant</span>
          </button>
        </nav>

        <div className="navbar-status">
          {health ? (
            <div className={`status-pill ${isHealthy ? 'healthy' : 'degraded'}`}>
              {isHealthy ? <CheckCircle2 size={14} /> : <AlertCircle size={14} />}
              <span>
                {isHealthy
                  ? `${totalBooks} Books / ${totalRecs} Syllabus Recs`
                  : 'Backend Degraded'}
              </span>
            </div>
          ) : healthError ? (
            <div className="status-pill offline" title="Start FastAPI server on port 8000">
              <AlertCircle size={14} />
              <span>Backend Offline</span>
            </div>
          ) : (
            <div className="status-pill connecting">
              <Database size={14} />
              <span>Connecting...</span>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
