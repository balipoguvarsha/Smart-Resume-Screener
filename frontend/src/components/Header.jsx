import React from 'react';
import { Sparkles, Activity, FileText, Cpu, CheckCircle2 } from 'lucide-react';

export default function Header({ health, onSampleDemoClick }) {
  const isOnline = health?.status === 'healthy';
  const llmProvider = health?.llm_provider_active || 'mock (Local Offline Provider)';
  const isMock = llmProvider.toLowerCase().includes('mock');

  return (
    <header className="header">
      <div className="header-container">
        <div className="brand-group">
          <div className="brand-logo">
            <Sparkles size={22} />
          </div>
          <div>
            <h1 className="brand-title">Smart Resume Screener</h1>
            <div className="brand-subtitle">AI & Deterministic Candidate Evaluation</div>
          </div>
        </div>

        <div className="header-actions">
          {/* Active LLM Mode Badge */}
          <div className="llm-mode-badge" title="Configured LLM inference engine">
            <Cpu size={14} />
            <span>LLM: {isMock ? 'Mock Offline Mode' : llmProvider}</span>
          </div>

          {/* Backend Connection Status */}
          <div className="status-badge" title={isOnline ? 'Connected to FastAPI backend' : 'Backend unavailable'}>
            <span className={`status-dot ${isOnline ? 'online' : 'offline'}`} />
            <span>{isOnline ? 'Backend Online' : 'Connecting...'}</span>
          </div>

          {/* Quick 1-Click Demo Loader Button */}
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onSampleDemoClick}
            style={{ fontSize: '0.82rem', padding: '6px 12px' }}
            title="Load sample resumes and job description for instant testing"
          >
            <Sparkles size={14} style={{ color: '#38bdf8' }} />
            <span>1-Click Sample Demo</span>
          </button>
        </div>
      </div>
    </header>
  );
}
