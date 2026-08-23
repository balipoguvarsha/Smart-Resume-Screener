import React, { useState } from 'react';
import { Search, Download, Eye, Award, CheckCircle, AlertTriangle, XCircle, ArrowUpDown } from 'lucide-react';

export default function RankingsDashboard({ results, onSelectCandidate }) {
  const [filter, setFilter] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');

  if (!results || !results.rankings || results.rankings.length === 0) {
    return null;
  }

  const {
    job_title,
    total_candidates,
    shortlisted_count,
    review_count,
    rejected_count,
    rankings,
  } = results;

  const topScore = rankings.length > 0 ? rankings[0].final_score : 0;
  const avgScore =
    rankings.length > 0
      ? (rankings.reduce((acc, r) => acc + r.final_score, 0) / rankings.length).toFixed(1)
      : 0;

  // Filter candidates
  const filteredCandidates = rankings.filter((c) => {
    const matchesFilter = filter === 'ALL' || c.recommendation === filter;
    const nameMatch = c.candidate_name?.toLowerCase().includes(searchTerm.toLowerCase());
    const skillMatch = c.candidate_profile?.skills?.some((s) =>
      s.toLowerCase().includes(searchTerm.toLowerCase())
    );
    const searchMatch = !searchTerm || nameMatch || skillMatch;
    return matchesFilter && searchMatch;
  });

  const exportCSV = () => {
    const headers = ['Rank', 'Name', 'Email', 'Final Score', 'Baseline Score', 'Semantic Score', 'Recommendation', 'Strengths'];
    const rows = rankings.map((r) => [
      r.rank,
      `"${r.candidate_name}"`,
      `"${r.candidate_email || ''}"`,
      r.final_score,
      r.baseline_score,
      r.semantic_score,
      r.recommendation,
      `"${(r.semantic_evaluation?.strengths || []).join('; ')}"`,
    ]);

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((e) => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `screening_results_${job_title.replace(/\s+/g, '_')}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div style={{ marginTop: 28 }}>
      {/* Title & Job Target */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18, flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--text-main)' }}>
            Screening & Ranking Leaderboard
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem' }}>
            Job Target: <span style={{ color: 'var(--accent-cyan)', fontWeight: 600 }}>{job_title}</span>
          </p>
        </div>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={exportCSV}
          style={{ fontSize: '0.85rem' }}
        >
          <Download size={15} />
          Export CSV Report
        </button>
      </div>

      {/* Summary KPI Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">Total Screened</div>
          <div className="stat-value">{total_candidates}</div>
        </div>

        <div className="stat-card" style={{ borderTop: '3px solid var(--success-border)' }}>
          <div className="stat-label">Shortlisted</div>
          <div className="stat-value shortlisted">
            {shortlisted_count}{' '}
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              ({total_candidates ? ((shortlisted_count / total_candidates) * 100).toFixed(0) : 0}%)
            </span>
          </div>
        </div>

        <div className="stat-card" style={{ borderTop: '3px solid var(--warning-border)' }}>
          <div className="stat-label">Needs Review</div>
          <div className="stat-value review">{review_count}</div>
        </div>

        <div className="stat-card" style={{ borderTop: '3px solid var(--danger-border)' }}>
          <div className="stat-label">Rejected</div>
          <div className="stat-value rejected">{rejected_count}</div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Top Score</div>
          <div className="stat-value" style={{ color: 'var(--accent-cyan)' }}>
            {topScore} <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>/ 100</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Average Score</div>
          <div className="stat-value">{avgScore}</div>
        </div>
      </div>

      {/* Controls Bar: Filters & Search */}
      <div className="dashboard-controls">
        <div className="filter-tabs">
          {[
            { id: 'ALL', label: `All (${total_candidates})` },
            { id: 'SHORTLIST', label: `Shortlist (${shortlisted_count})` },
            { id: 'REVIEW', label: `Review (${review_count})` },
            { id: 'REJECT', label: `Reject (${rejected_count})` },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`filter-tab ${filter === tab.id ? 'active' : ''}`}
              onClick={() => setFilter(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="search-input-wrap">
          <Search size={16} className="search-icon" />
          <input
            type="text"
            className="search-input"
            placeholder="Filter by candidate or skill..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      {/* Leaderboard Table */}
      <div className="table-responsive">
        <table className="rankings-table">
          <thead>
            <tr>
              <th style={{ width: 60 }}>Rank</th>
              <th>Candidate</th>
              <th>Decision</th>
              <th>Final Score</th>
              <th>Baseline Match</th>
              <th>Semantic Match</th>
              <th>Top Strengths</th>
              <th style={{ textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredCandidates.map((candidate) => {
              const rec = candidate.recommendation;
              const badgeClass =
                rec === 'SHORTLIST'
                  ? 'badge-shortlist'
                  : rec === 'REVIEW'
                  ? 'badge-review'
                  : 'badge-reject';

              const scoreClass =
                candidate.final_score >= 75
                  ? 'score-high'
                  : candidate.final_score >= 55
                  ? 'score-mid'
                  : 'score-low';

              const strengths = candidate.semantic_evaluation?.strengths || [];

              return (
                <tr key={candidate.candidate_id || candidate.candidate_name}>
                  {/* Rank */}
                  <td>
                    <span className={`rank-badge ${candidate.rank === 1 ? 'rank-1' : candidate.rank === 2 ? 'rank-2' : candidate.rank === 3 ? 'rank-3' : ''}`}>
                      {candidate.rank}
                    </span>
                  </td>

                  {/* Candidate info */}
                  <td>
                    <div className="candidate-name-cell">
                      <span className="candidate-title-name">{candidate.candidate_name}</span>
                      <span className="candidate-subtitle-email">
                        {candidate.candidate_email || 'No email provided'}
                      </span>
                    </div>
                  </td>

                  {/* Recommendation Badge */}
                  <td>
                    <span className={`badge ${badgeClass}`}>{rec}</span>
                  </td>

                  {/* Final Composite Score */}
                  <td>
                    <div className={`score-pill ${scoreClass}`}>
                      <Award size={15} />
                      <span>{candidate.final_score}</span>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-subtle)' }}>/100</span>
                    </div>
                  </td>

                  {/* Baseline Score */}
                  <td>
                    <span style={{ fontWeight: 600, color: '#a78bfa' }}>
                      {candidate.baseline_score}
                    </span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-subtle)' }}> /100</span>
                  </td>

                  {/* Semantic Score */}
                  <td>
                    <span style={{ fontWeight: 600, color: '#38bdf8' }}>
                      {candidate.semantic_score}
                    </span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-subtle)' }}> /100</span>
                  </td>

                  {/* Strengths Snippet */}
                  <td style={{ maxWidth: 260 }}>
                    <div style={{ fontSize: '0.82rem', color: '#cbd5e1', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {strengths[0] || 'Technical background aligned.'}
                    </div>
                  </td>

                  {/* Actions */}
                  <td style={{ textAlign: 'right' }}>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      onClick={() => onSelectCandidate(candidate)}
                      style={{ fontSize: '0.8rem', padding: '6px 12px' }}
                    >
                      <Eye size={14} />
                      Inspect
                    </button>
                  </td>
                </tr>
              );
            })}

            {filteredCandidates.length === 0 && (
              <tr>
                <td colSpan={8} style={{ textAlign: 'center', padding: '32px 16px', color: 'var(--text-muted)' }}>
                  No candidates match the selected filter criteria.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
