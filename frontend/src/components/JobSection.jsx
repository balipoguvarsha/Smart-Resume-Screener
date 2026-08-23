import React from 'react';
import { Briefcase, Bookmark, Sparkles } from 'lucide-react';

const SAMPLE_PRESETS = [
  {
    name: 'Python Backend Engineer',
    title: 'Senior Python Backend Engineer',
    text: `Position: Senior Python Backend Engineer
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
- Participate in architectural reviews and mentor junior engineering peers.`
  },
  {
    name: 'Full Stack Engineer',
    title: 'Full Stack Software Engineer',
    text: `Position: Full Stack Software Engineer
Department: Product Engineering

We are looking for a versatile Full Stack Developer to build end-to-end customer-facing applications.

Required Qualifications:
- 3+ years experience with React and modern JavaScript / TypeScript.
- Strong backend experience with Python or Node.js.
- Solid experience with relational databases (SQL / PostgreSQL).
- Experience working with REST APIs and Git version control.

Preferred Qualifications:
- Experience with Docker and CI/CD pipelines.
- Familiarity with Tailwind CSS and modern UI component design.`
  },
  {
    name: 'Data & ML Engineer',
    title: 'Data & Machine Learning Engineer',
    text: `Position: Data & Machine Learning Engineer
Department: AI & Analytics

Required Qualifications:
- 3+ years experience with Python for data engineering and model training.
- Strong proficiency in PyTorch, Scikit-Learn, Pandas, and NumPy.
- Experience with SQL and relational database pipelines.
- Experience building model serving REST APIs with FastAPI or Flask.

Preferred Qualifications:
- Experience with Docker and AWS cloud deployment.
- Familiarity with distributed computing and ETL pipelines.`
  }
];

export default function JobSection({ jobTitle, setJobTitle, jobText, setJobText }) {
  const loadPreset = (preset) => {
    setJobTitle(preset.title);
    setJobText(preset.text);
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title-group">
          <div className="card-icon-wrap">
            <Briefcase size={18} />
          </div>
          <div>
            <h2 className="card-title">2. Job Description & Requirements</h2>
            <p className="card-description">Paste target job description or choose a preset</p>
          </div>
        </div>
      </div>

      {/* Preset Quick Load Buttons */}
      <div className="sample-presets">
        <span style={{ fontSize: '0.78rem', color: 'var(--text-subtle)', marginRight: 4 }}>
          Presets:
        </span>
        {SAMPLE_PRESETS.map((preset) => (
          <button
            key={preset.name}
            type="button"
            className="sample-preset-btn"
            onClick={() => loadPreset(preset)}
          >
            + {preset.name}
          </button>
        ))}
      </div>

      <div className="form-group">
        <label className="form-label">Job Title (Optional override)</label>
        <input
          type="text"
          className="form-input"
          placeholder="e.g. Senior Python Backend Engineer"
          value={jobTitle}
          onChange={(e) => setJobTitle(e.target.value)}
        />
      </div>

      <div className="form-group">
        <label className="form-label">Job Description Text *</label>
        <textarea
          className="form-textarea"
          placeholder="Paste job posting details including required skills, preferred qualifications, and responsibilities..."
          value={jobText}
          onChange={(e) => setJobText(e.target.value)}
          required
        />
      </div>
    </div>
  );
}
