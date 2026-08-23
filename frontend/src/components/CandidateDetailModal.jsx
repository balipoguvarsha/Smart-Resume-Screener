import React, { useState } from 'react';
import { X, CheckCircle, AlertTriangle, XCircle, Award, Briefcase, GraduationCap, Code, FileText, Sparkles, Scale } from 'lucide-react';

export default function CandidateDetailModal({ candidate, onClose }) {
  const [activeTab, setActiveTab] = useState('overview');

  if (!candidate) return null;

  const profile = candidate.candidate_profile || {};
  const baseline = candidate.baseline_evaluation || {};
  const semantic = candidate.semantic_evaluation || {};
  const recommendation = candidate.recommendation || 'REVIEW';

  const badgeClass =
    recommendation === 'SHORTLIST'
      ? 'badge-shortlist'
      : recommendation === 'REVIEW'
      ? 'badge-review'
      : 'badge-reject';

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-dialog" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 4 }}>
              <span className={`rank-badge ${candidate.rank === 1 ? 'rank-1' : candidate.rank === 2 ? 'rank-2' : ''}`}>
                #{candidate.rank || '-'}
              </span>
              <h2 style={{ fontSize: '1.3rem', fontWeight: 700, color: 'var(--text-main)' }}>
                {candidate.candidate_name}
              </h2>
              <span className={`badge ${badgeClass}`}>{recommendation}</span>
            </div>
            <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              {profile.email || 'No email'} | {profile.phone || 'No phone'} | {profile.location || 'Location not specified'}
            </div>
          </div>

          <button
            type="button"
            className="file-remove-btn"
            onClick={onClose}
            style={{ fontSize: '1.2rem', padding: 8 }}
          >
            <X size={22} />
          </button>
        </div>

        {/* Modal Navigation Tabs */}
        <div style={{ display: 'flex', gap: 8, padding: '12px 24px', borderBottom: '1px solid var(--border-color)', backgroundColor: 'var(--bg-card)' }}>
          {[
            { id: 'overview', label: 'Evaluation Overview', icon: Award },
            { id: 'requirements', label: 'Matched vs Missing', icon: CheckCircle },
            { id: 'profile', label: 'Parsed Resume', icon: Briefcase },
            { id: 'raw', label: 'Extracted Raw Text', icon: FileText },
          ].map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                type="button"
                className={`filter-tab ${activeTab === tab.id ? 'active' : ''}`}
                onClick={() => setActiveTab(tab.id)}
              >
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                  <Icon size={14} />
                  {tab.label}
                </span>
              </button>
            );
          })}
        </div>

        {/* Body Content */}
        <div className="modal-body">
          {/* TAB 1: OVERVIEW */}
          {activeTab === 'overview' && (
            <>
              {/* Score Breakdown Cards */}
              <div className="score-breakdown-grid">
                {/* Composite Final Score */}
                <div className="sub-score-box" style={{ borderLeft: '4px solid var(--accent-primary)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span className="stat-label">Composite Final Score</span>
                    <span style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--accent-cyan)' }}>
                      {candidate.final_score} / 100
                    </span>
                  </div>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 6 }}>
                    Formula: (30% × Baseline {candidate.baseline_score}) + (70% × Semantic {candidate.semantic_score})
                  </p>
                </div>

                {/* Baseline vs Semantic Comparison */}
                <div className="sub-score-box" style={{ borderLeft: '4px solid var(--accent-purple)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Deterministic Baseline</div>
                      <div style={{ fontSize: '1.2rem', fontWeight: 700, color: '#a78bfa' }}>
                        {candidate.baseline_score} / 100
                      </div>
                    </div>
                    <Scale size={20} color="#a78bfa" />
                    <div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>LLM Semantic Match</div>
                      <div style={{ fontSize: '1.2rem', fontWeight: 700, color: '#38bdf8' }}>
                        {candidate.semantic_score} / 100
                      </div>
                    </div>
                  </div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-subtle)', marginTop: 8 }}>
                    {baseline.explanation || 'Transparent deterministic rule matching.'}
                  </div>
                </div>
              </div>

              {/* Sub-scores metrics */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: 12 }}>
                {[
                  { label: 'Skills Alignment', val: semantic.skills_score || 0 },
                  { label: 'Experience Depth', val: semantic.experience_score || 0 },
                  { label: 'Education Match', val: semantic.education_score || 0 },
                  { label: 'Projects Match', val: semantic.projects_score || 0 },
                ].map((item) => (
                  <div key={item.label} className="sub-score-box" style={{ textAlign: 'center', padding: 12 }}>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{item.label}</div>
                    <div style={{ fontSize: '1.2rem', fontWeight: 700, marginTop: 4, color: 'var(--text-main)' }}>
                      {item.val} <span style={{ fontSize: '0.75rem', color: 'var(--text-subtle)' }}>/ 100</span>
                    </div>
                  </div>
                ))}
              </div>

              {/* AI Justification & Narrative */}
              <div className="sub-score-box">
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                  <Sparkles size={16} color="#38bdf8" />
                  <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)' }}>
                    AI Evaluation Justification & Assessment
                  </h4>
                </div>
                <p style={{ fontSize: '0.88rem', color: '#cbd5e1', lineHeight: 1.6 }}>
                  {semantic.justification || 'Candidate matches required qualifications with proven evidence.'}
                </p>
              </div>

              {/* Strengths & Weaknesses */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                <div className="sub-score-box" style={{ borderTop: '3px solid #10b981' }}>
                  <h4 style={{ fontSize: '0.85rem', fontWeight: 700, color: '#34d399', marginBottom: 8 }}>
                    Key Strengths ({semantic.strengths?.length || 0})
                  </h4>
                  <ul style={{ paddingLeft: 18, fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5 }}>
                    {semantic.strengths?.map((s, idx) => (
                      <li key={idx} style={{ marginBottom: 4 }}>{s}</li>
                    )) || <li>Strong technical foundation demonstrated.</li>}
                  </ul>
                </div>

                <div className="sub-score-box" style={{ borderTop: '3px solid #f59e0b' }}>
                  <h4 style={{ fontSize: '0.85rem', fontWeight: 700, color: '#fbbf24', marginBottom: 8 }}>
                    Identified Gaps / Areas to Explore ({semantic.weaknesses?.length || 0})
                  </h4>
                  <ul style={{ paddingLeft: 18, fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5 }}>
                    {semantic.weaknesses?.map((w, idx) => (
                      <li key={idx} style={{ marginBottom: 4 }}>{w}</li>
                    )) || <li>No critical deficiencies noted.</li>}
                  </ul>
                </div>
              </div>
            </>
          )}

          {/* TAB 2: MATCHED VS MISSING */}
          {activeTab === 'requirements' && (
            <>
              <div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--success-text)', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 6 }}>
                  <CheckCircle size={16} /> Matched Qualifications with Resume Evidence ({semantic.matched_requirements?.length || 0})
                </h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {semantic.matched_requirements?.map((req, idx) => (
                    <div key={idx} className="sub-score-box" style={{ borderLeft: '3px solid #10b981' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '0.88rem' }}>
                          {req.requirement}
                        </span>
                        <span className="tag tag-matched" style={{ fontSize: '0.72rem' }}>
                          {req.requirement_type}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.82rem', color: '#94a3b8', marginTop: 4, fontStyle: 'italic' }}>
                        "{req.evidence}"
                      </div>
                    </div>
                  )) || <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>No direct requirement matches recorded.</div>}
                </div>
              </div>

              <div style={{ marginTop: 12 }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--danger-text)', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 6 }}>
                  <XCircle size={16} /> Missing or Unfulfilled Job Criteria ({semantic.missing_requirements?.length || 0})
                </h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {semantic.missing_requirements?.map((req, idx) => (
                    <div key={idx} className="sub-score-box" style={{ borderLeft: '3px solid #ef4444' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '0.88rem' }}>
                          {req.requirement}
                        </span>
                        <span className="tag tag-missing" style={{ fontSize: '0.72rem' }}>
                          Impact: {req.impact}
                        </span>
                      </div>
                    </div>
                  )) || <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>All key requirements satisfied.</div>}
                </div>
              </div>
            </>
          )}

          {/* TAB 3: PARSED RESUME PROFILE */}
          {activeTab === 'profile' && (
            <>
              {/* Skills */}
              <div>
                <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 8 }}>
                  Extracted Technical & Domain Skills ({profile.skills?.length || 0})
                </h4>
                <div className="tag-cloud">
                  {profile.skills?.map((skill, idx) => (
                    <span key={idx} className="tag tag-skill">
                      {skill}
                    </span>
                  )) || <span style={{ color: 'var(--text-subtle)' }}>None extracted</span>}
                </div>
              </div>

              {/* Experience Timeline */}
              {profile.experience && profile.experience.length > 0 && (
                <div style={{ marginTop: 12 }}>
                  <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>
                    Professional Work Experience
                  </h4>
                  {profile.experience.map((exp, idx) => (
                    <div key={idx} className="timeline-item">
                      <div className="timeline-dot" />
                      <div style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '0.92rem' }}>
                        {exp.title} <span style={{ color: 'var(--accent-cyan)' }}>@ {exp.company}</span>
                      </div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-subtle)', marginBottom: 4 }}>
                        {exp.start_date} – {exp.end_date} {exp.location ? `| ${exp.location}` : ''}
                      </div>
                      {exp.description && (
                        <div style={{ fontSize: '0.84rem', color: '#cbd5e1', marginBottom: 6 }}>
                          {exp.description}
                        </div>
                      )}
                      {exp.responsibilities && exp.responsibilities.length > 0 && (
                        <ul style={{ paddingLeft: 18, fontSize: '0.82rem', color: '#94a3b8', lineHeight: 1.4 }}>
                          {exp.responsibilities.map((r, rIdx) => (
                            <li key={rIdx}>{r}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* Education */}
              {profile.education && profile.education.length > 0 && (
                <div style={{ marginTop: 12 }}>
                  <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 8 }}>
                    Education & Credentials
                  </h4>
                  {profile.education.map((edu, idx) => (
                    <div key={idx} className="sub-score-box" style={{ marginBottom: 8 }}>
                      <div style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '0.88rem' }}>
                        {edu.degree} in {edu.field_of_study || 'Related Field'}
                      </div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                        {edu.institution} {edu.end_year ? `(${edu.end_year})` : ''} {edu.gpa ? `| GPA: ${edu.gpa}` : ''}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}

          {/* TAB 4: RAW EXTRACTED TEXT */}
          {activeTab === 'raw' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  Raw extracted PDF text stream used for parsing and matching
                </span>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-subtle)' }}>
                  {(candidate.raw_resume_text || '').length} characters
                </span>
              </div>
              <pre className="raw-text-view">
                {candidate.raw_resume_text || 'No raw text available.'}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
