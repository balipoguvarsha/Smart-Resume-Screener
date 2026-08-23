import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import UploadSection from './components/UploadSection';
import JobSection from './components/JobSection';
import ScreeningProgress from './components/ScreeningProgress';
import RankingsDashboard from './components/RankingsDashboard';
import CandidateDetailModal from './components/CandidateDetailModal';
import { getHealthStatus, screenResumes } from './services/api';
import { Play, RotateCcw, AlertCircle } from 'lucide-react';

const DEFAULT_JOB_TEXT = `Position: Senior Python Backend Engineer
Department: Platform Engineering
Location: Remote / Hybrid

About the Role:
We are seeking an experienced Senior Backend Engineer to architect, build, and scale our high-throughput distributed microservices. You will work with a modern cloud stack, collaborate with cross-functional teams, and own the design of resilient backend APIs and relational database architectures.

Required Qualifications:
- 4+ years of professional software development experience in Python.
- Strong hands-on proficiency with modern Python frameworks such as FastAPI, Django, or Flask.
- Deep expertise in relational databases (PostgreSQL, MySQL) including query optimization and schema design.
- Practical experience with containerization technologies (Docker) and container orchestration.
- Proven experience designing and documenting RESTful APIs.
- Solid understanding of automated testing (pytest) and CI/CD workflows (GitHub Actions / GitLab).

Preferred Qualifications:
- Experience with in-memory caching solutions (Redis) and message brokers (Kafka/RabbitMQ).
- Familiarity with cloud platforms (AWS, GCP) and infrastructure as code.
- Knowledge of Kubernetes and microservices system design.
- Bachelor's or Master's degree in Computer Science, Software Engineering, or equivalent experience.

Key Responsibilities:
- Design, implement, and maintain scalable, secure, and resilient backend services.
- Optimize database performance, query latency, and data consistency.
- Write clean, modular, and well-tested code following best engineering practices.
- Participate in architectural reviews and mentor junior engineering peers.`;

export default function App() {
  const [health, setHealth] = useState(null);
  const [files, setFiles] = useState([]);
  const [jobTitle, setJobTitle] = useState('Senior Python Backend Engineer');
  const [jobText, setJobText] = useState(DEFAULT_JOB_TEXT);
  const [isScreening, setIsScreening] = useState(false);
  const [results, setResults] = useState(null);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchHealth();
  }, []);

  const fetchHealth = async () => {
    const data = await getHealthStatus();
    setHealth(data);
  };

  const handleStartScreening = async () => {
    if (files.length === 0) {
      setError('Please upload at least one PDF resume document before screening.');
      return;
    }
    if (!jobText || jobText.trim().length < 10) {
      setError('Please provide a job description with at least 10 characters.');
      return;
    }

    setError(null);
    setIsScreening(true);

    try {
      const response = await screenResumes(files, jobText, jobTitle);
      setResults(response);
    } catch (err) {
      console.error('Screening failed:', err);
      setError(err.message || 'An error occurred during screening.');
    } finally {
      setIsScreening(false);
    }
  };

  // Helper to create synthetic File object for 1-click sample demo
  const handleSampleDemoClick = async () => {
    setError(null);
    setJobTitle('Senior Python Backend Engineer');
    setJobText(DEFAULT_JOB_TEXT);

    // Create realistic PDF mock files
    const sampleCandidates = [
      {
        name: 'candidate_1_alex_chen_senior_backend.pdf',
        text: `Alex Chen\nEmail: alex.chen@example.com | Phone: 555-234-5678 | San Francisco, CA\n\nSummary:\nSenior Backend Software Engineer with 6+ years experience architecting high-throughput microservices using Python, FastAPI, and PostgreSQL.\n\nSkills:\nPython, FastAPI, Django, Flask, SQL, PostgreSQL, Redis, Docker, Kubernetes, AWS, CI/CD, Microservices\n\nExperience:\nSenior Software Engineer at CloudScale Technologies (2022 - Present)\n- Architected core payment service handling 15,000 req/sec in FastAPI.\n- Reduced latency 45% using Redis caching.\n\nEducation:\nB.S. in Computer Science, UC Berkeley (2019)`
      },
      {
        name: 'candidate_2_sarah_johnson_fullstack.pdf',
        text: `Sarah Johnson\nEmail: sarah.johnson@example.com | Austin, TX\n\nSummary:\nFull Stack Developer with 4 years experience in React, TypeScript, Python, and PostgreSQL.\n\nSkills:\nPython, React, TypeScript, JavaScript, FastAPI, SQL, PostgreSQL, Docker, Git, REST APIs\n\nExperience:\nFull Stack Developer at NexaFlow Systems (2021 - Present)\n- Developed React UIs integrated with FastAPI endpoints and PostgreSQL database.\n\nEducation:\nB.S. in Software Engineering, UT Austin (2021)`
      },
      {
        name: 'candidate_3_david_kim_junior_dev.pdf',
        text: `David Kim\nEmail: david.kim@example.com | Seattle, WA\n\nSummary:\nJunior Software Developer with 1.5 years experience in Python scripting and Django.\n\nSkills:\nPython, Django, SQLite, Git, HTML, CSS, JavaScript\n\nExperience:\nJunior Web Developer at WebCraft Studio (2023 - Present)\n- Assisted in building Django backend endpoints and test fixtures.\n\nEducation:\nB.S. in Information Systems, Washington State University (2023)`
      },
      {
        name: 'candidate_4_emily_davis_frontend_specialist.pdf',
        text: `Emily Davis\nEmail: emily.davis@example.com | New York, NY\n\nSummary:\nSenior Frontend Specialist with 5 years dedicated to React, Next.js, and CSS design systems.\n\nSkills:\nReact, Next.js, JavaScript, TypeScript, CSS3, Tailwind CSS, Figma, UI/UX Design\n\nExperience:\nLead Frontend Developer at PixelCraft Media (2021 - Present)\n- Built component library and pixel-perfect React UI components.\n\nEducation:\nB.A. in Graphic Design, Pratt Institute (2020)`
      },
      {
        name: 'candidate_5_michael_patel_data_engineer.pdf',
        text: `Michael Patel\nEmail: michael.patel@example.com | Chicago, IL\n\nSummary:\nData & ML Engineer with 4 years experience building Python data pipelines, relational DBs, and FastAPI services.\n\nSkills:\nPython, SQL, PostgreSQL, FastAPI, Docker, PyTorch, Scikit-Learn, Pandas, AWS, Linux\n\nExperience:\nML Engineer at Apex Data Solutions (2021 - Present)\n- Built model serving REST APIs with FastAPI and Docker.\n\nEducation:\nM.S. in Computer Science, UIUC (2021)`
      }
    ];

    // Minimal PDF binary container generator so it passes PDF header validation (%PDF-1.4)
    const mockFiles = sampleCandidates.map((c) => {
      const pdfHeader = '%PDF-1.4\n%âãÏÓ\n';
      const body = `1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length ${c.text.length + 50} >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(${c.text.replace(/\n/g, '\\n')}) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f\n0000000010 00000 n\n0000000060 00000 n\n0000000117 00000 n\n0000000185 00000 n\ntrailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n350\n%%EOF`;
      const blob = new Blob([pdfHeader + body], { type: 'application/pdf' });
      return new File([blob], c.name, { type: 'application/pdf' });
    });

    setFiles(mockFiles);
  };

  const handleReset = () => {
    setFiles([]);
    setResults(null);
    setError(null);
  };

  return (
    <div className="app-layout">
      <Header health={health} onSampleDemoClick={handleSampleDemoClick} />

      <main className="main-content">
        {/* Top Control Grid: Upload Resumes + Job Description */}
        <div className="setup-grid">
          <UploadSection
            files={files}
            setFiles={setFiles}
            error={error}
            setError={setError}
          />

          <JobSection
            jobTitle={jobTitle}
            setJobTitle={setJobTitle}
            jobText={jobText}
            setJobText={setJobText}
          />
        </div>

        {/* Global Error Banner */}
        {error && (
          <div
            style={{
              backgroundColor: 'var(--danger-bg)',
              border: '1px solid var(--danger-border)',
              borderRadius: 'var(--radius-md)',
              padding: '12px 18px',
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              color: 'var(--danger-text)',
              marginBottom: 20,
              fontSize: '0.9rem',
            }}
          >
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>
        )}

        {/* Action Trigger Row */}
        <div style={{ display: 'flex', gap: 12, marginBottom: 24 }}>
          <button
            type="button"
            className="btn btn-primary btn-lg"
            onClick={handleStartScreening}
            disabled={isScreening || files.length === 0 || !jobText.trim()}
          >
            <Play size={18} />
            {isScreening
              ? `Screening ${files.length} Resumes...`
              : `Start Smart Screening (${files.length} Resume${files.length === 1 ? '' : 's'})`}
          </button>

          {(results || files.length > 0) && (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleReset}
              title="Reset form"
              style={{ width: 'auto', padding: '0 20px' }}
            >
              <RotateCcw size={16} />
              Reset
            </button>
          )}
        </div>

        {/* Screening Progress Indicator */}
        {isScreening && <ScreeningProgress candidateCount={files.length} />}

        {/* Executive Rankings Leaderboard Dashboard */}
        {results && (
          <RankingsDashboard
            results={results}
            onSelectCandidate={(candidate) => setSelectedCandidate(candidate)}
          />
        )}
      </main>

      {/* Candidate Deep-Dive Detail Modal */}
      {selectedCandidate && (
        <CandidateDetailModal
          candidate={selectedCandidate}
          onClose={() => setSelectedCandidate(null)}
        />
      )}
    </div>
  );
}
