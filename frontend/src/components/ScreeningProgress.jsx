import React, { useEffect, useState } from 'react';
import { Cpu, CheckCircle, Clock } from 'lucide-react';

const STEPS = [
  'Extracting clean text from PDF resumes...',
  'Parsing structured candidate profiles (skills, experience, education)...',
  'Analyzing job description criteria (required vs preferred)...',
  'Executing deterministic baseline keyword and alias matching...',
  'Performing deep LLM semantic reasoning and evidence extraction...',
  'Calculating composite scores and finalizing candidate rankings...',
];

export default function ScreeningProgress({ candidateCount = 1 }) {
  const [currentStepIndex, setCurrentStepIndex] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStepIndex((prev) => (prev < STEPS.length - 1 ? prev + 1 : prev));
    }, 700);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="card progress-card" style={{ margin: '24px 0' }}>
      <div className="spinner" />
      <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: 8, color: 'var(--text-main)' }}>
        Screening {candidateCount} Candidate Resume{candidateCount > 1 ? 's' : ''}...
      </h3>
      <p style={{ color: 'var(--accent-cyan)', fontSize: '0.95rem', fontWeight: 500, marginBottom: 20 }}>
        {STEPS[currentStepIndex]}
      </p>

      <div style={{ maxWidth: 480, margin: '0 auto', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: 8 }}>
        {STEPS.map((step, idx) => {
          const isDone = idx < currentStepIndex;
          const isCurrent = idx === currentStepIndex;
          return (
            <div
              key={step}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                fontSize: '0.84rem',
                color: isDone ? 'var(--success-text)' : isCurrent ? 'var(--text-main)' : 'var(--text-subtle)',
                fontWeight: isCurrent ? 600 : 400,
              }}
            >
              {isDone ? (
                <CheckCircle size={15} color="#10b981" />
              ) : (
                <Clock size={15} color={isCurrent ? '#38bdf8' : '#475569'} />
              )}
              <span>{step}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
