/**
 * Frontend API client for communicating with the Smart Resume Screener FastAPI backend.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

/**
 * Fetch application health, environment, and active LLM configuration.
 */
export async function getHealthStatus() {
  try {
    const res = await fetch(`${API_BASE_URL}/health`);
    if (!res.ok) throw new Error(`Health check failed with HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('API health check error:', err);
    return { status: 'offline', error: err.message };
  }
}

/**
 * Perform full screening run: Upload multiple resume PDFs with job description text.
 */
export async function screenResumes(files, jobText, jobTitle = '') {
  const formData = new FormData();
  
  files.forEach((file) => {
    formData.append('files', file);
  });
  
  formData.append('job_text', jobText);
  if (jobTitle) {
    formData.append('job_title', jobTitle);
  }

  const res = await fetch(`${API_BASE_URL}/screen`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    let errorDetail = 'Screening request failed';
    try {
      const errData = await res.json();
      errorDetail = errData.detail || errorDetail;
    } catch {
      errorDetail = `Server returned status ${res.status}`;
    }
    throw new Error(errorDetail);
  }

  return await res.json();
}

/**
 * Parse job description text into structured JobProfile.
 */
export async function parseJobDescription(rawText, jobTitle = '') {
  const res = await fetch(`${API_BASE_URL}/jobs/parse`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ raw_text: rawText, job_title: jobTitle || undefined }),
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to parse job description');
  }

  return await res.json();
}

/**
 * Retrieve list of all candidate profiles with latest results.
 */
export async function getCandidatesList() {
  const res = await fetch(`${API_BASE_URL}/candidates`);
  if (!res.ok) throw new Error('Failed to load candidates');
  return await res.json();
}

/**
 * Retrieve deep-dive candidate details by ID.
 */
export async function getCandidateById(id) {
  const res = await fetch(`${API_BASE_URL}/candidates/${id}`);
  if (!res.ok) throw new Error(`Failed to load candidate #${id}`);
  return await res.json();
}
