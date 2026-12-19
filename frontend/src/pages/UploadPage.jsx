import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Award,
  Briefcase,
  CheckCircle2,
  FileCheck2,
  FileText,
  FolderGit2,
  GraduationCap,
  Mail,
  Phone,
  Sparkles,
  UploadCloud,
  User,
  X,
} from 'lucide-react';
import { resumeAPI } from '../services/api';
import { useToast } from '../context/ToastContext';

const MAX_SIZE_BYTES = 5 * 1024 * 1024; // 5 MB

export default function UploadPage() {
  const { showToast } = useToast();
  const fileInputRef = useRef(null);

  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [showRawText, setShowRawText] = useState(false);

  useEffect(() => {
    if (selectedFile && selectedFile.name.toLowerCase().endsWith('.pdf')) {
      const url = URL.createObjectURL(selectedFile);
      setPreviewUrl(url);
      return () => URL.revokeObjectURL(url);
    }
    setPreviewUrl('');
  }, [selectedFile]);

  const validateFile = (file) => {
    if (!file) return 'Please select a resume file.';
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!['pdf', 'docx'].includes(ext)) {
      return 'Invalid file type. Only PDF (.pdf) and Word (.docx) files are supported.';
    }
    if (file.size === 0) {
      return 'The selected file is empty.';
    }
    if (file.size > MAX_SIZE_BYTES) {
      return 'File size exceeds the 5 MB limit.';
    }
    return null;
  };

  const handleFileSelect = (file) => {
    setError('');
    setResult(null);
    const err = validateFile(file);
    if (err) {
      setSelectedFile(null);
      setError(err);
      showToast(err, 'error');
      return;
    }
    setSelectedFile(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleFileSelect(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setUploading(true);
    setProgress(15);
    setError('');

    try {
      const res = await resumeAPI.upload(selectedFile, (evt) => {
        if (evt.total) {
          const pct = Math.min(90, Math.round((evt.loaded / evt.total) * 90));
          setProgress(pct);
        }
      });
      setProgress(100);
      setResult(res.data);
      showToast('Resume parsed and analyzed successfully!', 'success');
    } catch (err) {
      setError(err.message);
      showToast(err.message, 'error');
    } finally {
      setUploading(false);
    }
  };

  const parsed = result?.resume?.parsed_data;
  const analysis = result?.analysis;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight">Upload &amp; Parse Resume</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Upload a PDF or DOCX resume (max 5 MB). Our NLP engine extracts only verified content
          present in your document and computes AI career guidance scores.
        </p>
      </div>

      {/* Upload Dropzone Card */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragActive(true);
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`cursor-pointer rounded-2xl border-2 border-dashed p-10 text-center transition ${
            dragActive
              ? 'border-indigo-500 bg-indigo-50/70 dark:bg-indigo-950/30'
              : 'border-slate-300 dark:border-slate-700 hover:border-indigo-400 hover:bg-slate-50/60 dark:hover:bg-slate-800/40'
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            onChange={(e) => handleFileSelect(e.target.files?.[0])}
          />
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
            <UploadCloud className="h-7 w-7" />
          </div>
          <h2 className="mt-4 text-base font-bold">
            Drag &amp; drop your resume here, or click to browse
          </h2>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Supported formats: <span className="font-semibold">PDF, DOCX</span> &bull; Maximum file
            size: <span className="font-semibold">5 MB</span>
          </p>
        </div>

        {error && (
          <div className="mt-4 rounded-xl border border-rose-200 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/40 px-4 py-3 text-sm text-rose-700 dark:text-rose-300">
            {error}
          </div>
        )}

        {selectedFile && (
          <div className="mt-5 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/60 p-4">
              <div className="flex items-center gap-3 min-w-0">
                <FileCheck2 className="h-8 w-8 text-indigo-600 dark:text-indigo-400 shrink-0" />
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold">{selectedFile.name}</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {(selectedFile.size / 1024).toFixed(1)} KB &bull;{' '}
                    {selectedFile.name.split('.').pop().toUpperCase()} &bull; Ready for PyMuPDF / python-docx extraction
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2.5">
                <button
                  type="button"
                  onClick={() => {
                    setSelectedFile(null);
                    setError('');
                  }}
                  disabled={uploading}
                  className="rounded-xl border border-slate-300 dark:border-slate-700 p-2 text-slate-500 hover:bg-slate-200/60 dark:hover:bg-slate-700"
                  aria-label="Remove selected file"
                >
                  <X className="h-4 w-4" />
                </button>
                <button
                  type="button"
                  onClick={handleUpload}
                  disabled={uploading}
                  className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:opacity-95 disabled:opacity-60 transition"
                >
                  <Sparkles className="h-4 w-4" />
                  <span>{uploading ? 'Analyzing Resume...' : 'Extract & Analyze'}</span>
                </button>
              </div>
            </div>

            {previewUrl && (
              <div className="rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden bg-slate-100 dark:bg-slate-950">
                <div className="px-4 py-2 text-xs font-semibold text-slate-500 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900">
                  PDF Document Preview
                </div>
                <iframe
                  src={`${previewUrl}#navpanes=0&view=FitH`}
                  title="Resume PDF Preview"
                  className="block w-full h-72 border-0 bg-white"
                />
              </div>
            )}
          </div>
        )}

        {uploading && (
          <div className="mt-4 space-y-1.5">
            <div className="flex justify-between text-xs font-semibold text-indigo-600 dark:text-indigo-400">
              <span>Running text extraction, NLP skill matching &amp; TF-IDF job ranking...</span>
              <span>{progress}%</span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
              <div
                className="h-full bg-gradient-to-r from-indigo-600 to-violet-600 transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}
      </div>

      {/* Extracted Resume Preview */}
      {result && parsed && (
        <div className="space-y-6 animate-slide-up">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-2xl border border-emerald-200 dark:border-emerald-800/80 bg-emerald-50/70 dark:bg-emerald-950/30 p-5">
            <div className="flex items-start gap-3">
              <CheckCircle2 className="h-6 w-6 text-emerald-600 dark:text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <h2 className="text-base font-bold text-emerald-900 dark:text-emerald-200">
                  Extraction &amp; AI Analysis Complete — Estimated Score: {analysis.overall_score}/100
                </h2>
                <p className="text-xs text-emerald-700 dark:text-emerald-300 mt-0.5">
                  {analysis.score_disclaimer}
                </p>
              </div>
            </div>
            <Link
              to={`/analysis/${analysis.id}`}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 px-4 py-2.5 text-sm font-semibold text-white shrink-0 transition"
            >
              <span>View Full Analysis</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          {/* Extracted Contact & Metadata */}
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex items-center gap-3">
              <User className="h-5 w-5 text-indigo-500 shrink-0" />
              <div className="min-w-0">
                <span className="block text-[11px] font-semibold uppercase text-slate-400">Full Name</span>
                <span className="text-sm font-bold truncate block">
                  {parsed.full_name || 'Not detected in resume'}
                </span>
              </div>
            </div>
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex items-center gap-3">
              <Mail className="h-5 w-5 text-indigo-500 shrink-0" />
              <div className="min-w-0">
                <span className="block text-[11px] font-semibold uppercase text-slate-400">Email</span>
                <span className="text-sm font-bold truncate block">
                  {parsed.email || 'Not detected in resume'}
                </span>
              </div>
            </div>
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex items-center gap-3">
              <Phone className="h-5 w-5 text-indigo-500 shrink-0" />
              <div className="min-w-0">
                <span className="block text-[11px] font-semibold uppercase text-slate-400">Phone</span>
                <span className="text-sm font-bold truncate block">
                  {parsed.phone || 'Not detected in resume'}
                </span>
              </div>
            </div>
          </div>

          {/* Skills & Structured Sections */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
              <h3 className="font-bold text-base">Extracted Skills</h3>
              <div>
                <span className="text-xs font-semibold uppercase text-slate-400 block mb-2">
                  Technical Skills ({parsed.technical_skills.length})
                </span>
                <div className="flex flex-wrap gap-2">
                  {parsed.technical_skills.length > 0 ? (
                    parsed.technical_skills.map((s) => (
                      <span
                        key={s}
                        className="rounded-lg bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:text-indigo-300"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-400">None detected</span>
                  )}
                </div>
              </div>
              <div>
                <span className="text-xs font-semibold uppercase text-slate-400 block mb-2">
                  Soft Skills ({parsed.soft_skills.length})
                </span>
                <div className="flex flex-wrap gap-2">
                  {parsed.soft_skills.length > 0 ? (
                    parsed.soft_skills.map((s) => (
                      <span
                        key={s}
                        className="rounded-lg bg-teal-50 dark:bg-teal-950/60 border border-teal-200 dark:border-teal-800 px-2.5 py-1 text-xs font-semibold text-teal-700 dark:text-teal-300"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-400">None detected</span>
                  )}
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
              <h3 className="font-bold text-base flex items-center gap-2">
                <GraduationCap className="h-4.5 w-4.5 text-indigo-500" />
                Education ({parsed.education.length})
              </h3>
              {parsed.education.length > 0 ? (
                <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
                  {parsed.education.map((item, i) => (
                    <li key={i} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-2.5">
                      {item}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-slate-400">No education entries detected in resume.</p>
              )}
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3">
              <h3 className="font-bold text-base flex items-center gap-2">
                <FolderGit2 className="h-4.5 w-4.5 text-violet-500" />
                Projects ({parsed.projects.length})
              </h3>
              {parsed.projects.length > 0 ? (
                <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
                  {parsed.projects.map((p, i) => (
                    <li key={i} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-2.5">
                      {p}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-slate-400">No projects section detected in resume.</p>
              )}
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
              <div>
                <h3 className="font-bold text-base flex items-center gap-2 mb-2">
                  <Briefcase className="h-4.5 w-4.5 text-amber-500" />
                  Work Experience ({parsed.work_experience.length})
                </h3>
                {parsed.work_experience.length > 0 ? (
                  <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
                    {parsed.work_experience.map((w, i) => (
                      <li key={i} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-2.5">
                        {w}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-slate-400">No work experience entries detected.</p>
                )}
              </div>

              <div>
                <h3 className="font-bold text-base flex items-center gap-2 mb-2">
                  <Award className="h-4.5 w-4.5 text-emerald-500" />
                  Certifications ({parsed.certifications.length})
                </h3>
                {parsed.certifications.length > 0 ? (
                  <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
                    {parsed.certifications.map((c, i) => (
                      <li key={i} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-2.5">
                        {c}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-slate-400">No certifications detected.</p>
                )}
              </div>
            </div>
          </div>

          {/* Raw Extracted Text Preview */}
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-base flex items-center gap-2">
                <FileText className="h-4.5 w-4.5 text-slate-500" />
                Raw Extracted Resume Text Preview
              </h3>
              <button
                type="button"
                onClick={() => setShowRawText((s) => !s)}
                className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
              >
                {showRawText ? 'Hide Preview' : 'Show Full Extracted Text'}
              </button>
            </div>
            {showRawText && (
              <pre className="mt-4 max-h-80 overflow-y-auto whitespace-pre-wrap rounded-xl bg-slate-100 dark:bg-slate-950 p-4 text-xs text-slate-700 dark:text-slate-300 font-mono">
                {result.resume.extracted_text}
              </pre>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
