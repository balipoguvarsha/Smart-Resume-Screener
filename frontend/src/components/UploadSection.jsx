import React, { useRef } from 'react';
import { UploadCloud, File, Trash2, AlertCircle } from 'lucide-react';

export default function UploadSection({ files, setFiles, error, setError }) {
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    if (!e.target.files || e.target.files.length === 0) return;
    addFiles(Array.from(e.target.files));
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      addFiles(Array.from(e.dataTransfer.files));
    }
  };

  const addFiles = (newFiles) => {
    setError(null);
    const validPdfs = [];
    let hasInvalid = false;

    newFiles.forEach((file) => {
      if (file.name.toLowerCase().endsWith('.pdf')) {
        validPdfs.push(file);
      } else {
        hasInvalid = true;
      }
    });

    if (hasInvalid) {
      setError('Some files were ignored because only .pdf format is supported.');
    }

    // Merge avoiding duplicate names
    setFiles((prev) => {
      const existingNames = new Set(prev.map((f) => f.name));
      const filtered = validPdfs.filter((f) => !existingNames.has(f.name));
      return [...prev, ...filtered];
    });
  };

  const removeFile = (index) => {
    setFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title-group">
          <div className="card-icon-wrap">
            <UploadCloud size={18} />
          </div>
          <div>
            <h2 className="card-title">1. Upload Candidate Resumes</h2>
            <p className="card-description">Upload one or multiple PDF resume documents</p>
          </div>
        </div>
        {files.length > 0 && (
          <span className="badge badge-shortlist" style={{ fontSize: '0.8rem' }}>
            {files.length} PDF{files.length > 1 ? 's' : ''} Selected
          </span>
        )}
      </div>

      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        multiple
        accept=".pdf"
        style={{ display: 'none' }}
      />

      <div
        className="dropzone"
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <UploadCloud className="dropzone-icon" />
        <div style={{ fontWeight: 600, color: 'var(--text-main)', marginBottom: 4 }}>
          Click to browse or drag and drop PDF files
        </div>
        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Supports multi-page PDF resumes up to 15MB each
        </div>
      </div>

      {error && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--danger-text)', fontSize: '0.82rem', marginTop: 10 }}>
          <AlertCircle size={14} />
          <span>{error}</span>
        </div>
      )}

      {files.length > 0 && (
        <div className="file-list">
          {files.map((file, idx) => (
            <div key={file.name + idx} className="file-item">
              <div className="file-info">
                <File size={16} color="#38bdf8" />
                <div>
                  <div className="file-name">{file.name}</div>
                  <div className="file-size">{formatFileSize(file.size)}</div>
                </div>
              </div>
              <button
                type="button"
                className="file-remove-btn"
                onClick={() => removeFile(idx)}
                title="Remove file"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
