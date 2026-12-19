import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Eye,
  FileText,
  GitCompare,
  History,
  RefreshCw,
  Trash2,
  TrendingUp,
  UploadCloud,
} from 'lucide-react';
import { resumeAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';
import ProgressBar from '../components/ProgressBar';

export default function HistoryPage() {
  const { showToast } = useToast();
  const [resumes, setResumes] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);

  // Version comparison state
  const [compareMode, setCompareMode] = useState(false);
  const [beforeId, setBeforeId] = useState('');
  const [afterId, setAfterId] = useState('');
  const [comparing, setComparing] = useState(false);
  const [comparison, setComparison] = useState(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [rRes, hRes] = await Promise.all([resumeAPI.list(), resumeAPI.history()]);
      setResumes(rRes.data.resumes || []);
      const hist = hRes.data.history || [];
      setHistory(hist);
      if (hist.length >= 2) {
        setBeforeId(String(hist[1].analysis_id));
        setAfterId(String(hist[0].analysis_id));
      } else if (hist.length === 1) {
        setBeforeId(String(hist[0].analysis_id));
        setAfterId(String(hist[0].analysis_id));
      }
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const runComparison = async (id1 = beforeId, id2 = afterId) => {
    if (!id1 || !id2) return;
    setComparing(true);
    try {
      const res = await resumeAPI.compare(id1, id2);
      setComparison(res.data);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setComparing(false);
    }
  };

  useEffect(() => {
    if (compareMode && beforeId && afterId) {
      runComparison(beforeId, afterId);
    }
  }, [compareMode, beforeId, afterId]);

  useEffect(() => {
    loadData();
  }, []);

  const handleReanalyze = async (resumeId) => {
    setBusyId(resumeId);
    try {
      await resumeAPI.reanalyze(resumeId);
      showToast('Resume re-analyzed successfully!', 'success');
      await loadData();
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (resumeId, filename) => {
    if (!window.confirm(`Delete "${filename}" and all associated analysis reports?`)) return;
    setBusyId(resumeId);
    try {
      await resumeAPI.remove(resumeId);
      showToast('Resume deleted.', 'info');
      await loadData();
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setBusyId(null);
    }
  };

  if (loading) return <LoadingSpinner label="Loading your resume history..." size="lg" />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">Resume &amp; Analysis History</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Manage your private uploaded resumes, inspect past scores, or re-run evaluations.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {history.length >= 2 && (
            <button
              type="button"
              onClick={() => setCompareMode((v) => !v)}
              className={`inline-flex items-center gap-2 rounded-xl border px-4 py-2.5 text-sm font-semibold transition ${
                compareMode
                  ? 'border-violet-600 bg-violet-600 text-white shadow-sm'
                  : 'border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800'
              }`}
            >
              <GitCompare className="h-4 w-4" />
              <span>{compareMode ? 'Hide Version Comparison' : 'Compare Versions'}</span>
            </button>
          )}
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-4 py-2.5 text-sm font-semibold text-white transition"
          >
            <UploadCloud className="h-4 w-4" />
            <span>Upload New Resume</span>
          </Link>
        </div>
      </div>

      {/* Before vs. After Resume Comparison Card */}
      {compareMode && history.length >= 2 && (
        <div className="rounded-2xl border border-violet-200 dark:border-violet-800/70 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold flex items-center gap-2">
                <GitCompare className="h-5 w-5 text-violet-500" />
                Before vs. After Resume Comparison
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Select any two saved analyses to inspect score improvements, newly added skills, and category progress.
              </p>
            </div>
            {comparison && (
              <div
                className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-extrabold ${
                  comparison.overall_delta >= 0
                    ? 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800'
                    : 'bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800'
                }`}
              >
                <TrendingUp className="h-4 w-4" />
                <span>
                  {comparison.before.overall_score} <ArrowRight className="inline h-3.5 w-3.5" />{' '}
                  {comparison.after.overall_score} ({comparison.overall_delta >= 0 ? '+' : ''}
                  {comparison.overall_delta})
                </span>
              </div>
            )}
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Version A (Before)
              </label>
              <select
                value={beforeId}
                onChange={(e) => setBeforeId(e.target.value)}
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium"
              >
                {history.map((h) => (
                  <option key={`a-${h.id}`} value={String(h.analysis_id)}>
                    {h.resume_filename} — {h.overall_score}/100 ({new Date(h.created_at).toLocaleDateString()})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Version B (After)
              </label>
              <select
                value={afterId}
                onChange={(e) => setAfterId(e.target.value)}
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium"
              >
                {history.map((h) => (
                  <option key={`b-${h.id}`} value={String(h.analysis_id)}>
                    {h.resume_filename} — {h.overall_score}/100 ({new Date(h.created_at).toLocaleDateString()})
                  </option>
                ))}
              </select>
            </div>
          </div>

          {comparing ? (
            <LoadingSpinner label="Comparing resume versions..." />
          ) : comparison ? (
            <div className="space-y-5 pt-2">
              <div className="grid gap-4 md:grid-cols-2">
                {comparison.categories.map((cat) => (
                  <div
                    key={cat.label}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 p-4 space-y-2.5"
                  >
                    <div className="flex items-center justify-between text-xs font-bold">
                      <span>{cat.label}</span>
                      <span
                        className={
                          cat.delta >= 0
                            ? 'text-emerald-600 dark:text-emerald-400'
                            : 'text-rose-600 dark:text-rose-400'
                        }
                      >
                        {cat.before} &rarr; {cat.after} ({cat.delta >= 0 ? '+' : ''}
                        {cat.delta})
                      </span>
                    </div>
                    <ProgressBar label="Before" value={cat.before} />
                    <ProgressBar label="After" value={cat.after} />
                  </div>
                ))}
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-xl border border-emerald-200 dark:border-emerald-800/70 bg-emerald-50/50 dark:bg-emerald-950/20 p-4">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-300 mb-2">
                    Newly Added Skills ({comparison.newly_added_skills.length})
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {comparison.newly_added_skills.length > 0 ? (
                      comparison.newly_added_skills.map((s) => (
                        <span
                          key={s}
                          className="rounded-md bg-white dark:bg-slate-900 border border-emerald-300 dark:border-emerald-700 px-2 py-0.5 text-xs font-semibold text-emerald-700 dark:text-emerald-300"
                        >
                          + {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-500">No newly added skills between selected versions.</span>
                    )}
                  </div>
                </div>

                <div className="rounded-xl border border-indigo-200 dark:border-indigo-800/70 bg-indigo-50/50 dark:bg-indigo-950/20 p-4">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-700 dark:text-indigo-300 mb-2">
                    Resolved Missing Skills ({comparison.resolved_missing_skills.length})
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {comparison.resolved_missing_skills.length > 0 ? (
                      comparison.resolved_missing_skills.map((s) => (
                        <span
                          key={s}
                          className="rounded-md bg-white dark:bg-slate-900 border border-indigo-300 dark:border-indigo-700 px-2 py-0.5 text-xs font-semibold text-indigo-700 dark:text-indigo-300"
                        >
                          ✓ {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-500">No missing skills resolved between selected versions.</span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ) : null}
        </div>
      )}

      {/* Stored Resumes */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <h2 className="text-lg font-bold flex items-center gap-2 mb-4">
          <FileText className="h-5 w-5 text-indigo-500" />
          Your Uploaded Resumes ({resumes.length})
        </h2>

        {resumes.length === 0 ? (
          <p className="text-sm text-slate-500 dark:text-slate-400 py-4">
            You haven&apos;t uploaded any resumes yet.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-xs uppercase text-slate-400">
                  <th className="py-3 pr-4">File</th>
                  <th className="py-3 pr-4">Format</th>
                  <th className="py-3 pr-4">Latest Score</th>
                  <th className="py-3 pr-4">Skills Found</th>
                  <th className="py-3 pr-4">Uploaded</th>
                  <th className="py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {resumes.map((r) => (
                  <tr key={r.id}>
                    <td className="py-3.5 pr-4 font-semibold">{r.original_filename}</td>
                    <td className="py-3.5 pr-4 uppercase text-xs font-bold text-slate-500">
                      {r.file_type}
                    </td>
                    <td className="py-3.5 pr-4">
                      {r.latest_analysis ? (
                        <span className="rounded-lg bg-indigo-50 dark:bg-indigo-950 px-2.5 py-1 text-xs font-bold text-indigo-600 dark:text-indigo-400">
                          {r.latest_analysis.overall_score} / 100
                        </span>
                      ) : (
                        '—'
                      )}
                    </td>
                    <td className="py-3.5 pr-4 text-xs text-slate-500">
                      {r.latest_analysis
                        ? `${r.latest_analysis.technical_skills.length} tech, ${r.latest_analysis.soft_skills.length} soft`
                        : '—'}
                    </td>
                    <td className="py-3.5 pr-4 text-xs text-slate-500">
                      {r.uploaded_at ? new Date(r.uploaded_at).toLocaleString() : '—'}
                    </td>
                    <td className="py-3.5 text-right">
                      <div className="inline-flex items-center gap-2">
                        {r.latest_analysis && (
                          <Link
                            to={`/analysis/${r.latest_analysis.id}`}
                            className="rounded-lg border border-slate-200 dark:border-slate-700 p-1.5 text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/40"
                            title="View Analysis"
                          >
                            <Eye className="h-4 w-4" />
                          </Link>
                        )}
                        <button
                          onClick={() => handleReanalyze(r.id)}
                          disabled={busyId === r.id}
                          className="rounded-lg border border-slate-200 dark:border-slate-700 p-1.5 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 disabled:opacity-50"
                          title="Re-analyze Resume"
                        >
                          <RefreshCw className={`h-4 w-4 ${busyId === r.id ? 'animate-spin' : ''}`} />
                        </button>
                        <button
                          onClick={() => handleDelete(r.id, r.original_filename)}
                          disabled={busyId === r.id}
                          className="rounded-lg border border-slate-200 dark:border-slate-700 p-1.5 text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40 disabled:opacity-50"
                          title="Delete Resume"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Timeline History */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <h2 className="text-lg font-bold flex items-center gap-2 mb-4">
          <History className="h-5 w-5 text-violet-500" />
          Analysis Run Timeline ({history.length})
        </h2>
        {history.length === 0 ? (
          <p className="text-sm text-slate-500">No analysis runs recorded yet.</p>
        ) : (
          <div className="space-y-3">
            {history.map((h) => (
              <div
                key={h.id}
                className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-slate-200 dark:border-slate-800 p-4"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-sm">{h.resume_filename}</span>
                    <span className="rounded-md bg-indigo-50 dark:bg-indigo-950 px-2 py-0.5 text-xs font-bold text-indigo-600 dark:text-indigo-400">
                      Score: {h.overall_score}/100
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{h.summary}</p>
                  <p className="mt-1 text-xs text-emerald-600 dark:text-emerald-400">
                    Top Match: {h.top_recommended_job || 'N/A'}{' '}
                    {h.top_compatibility ? `(${h.top_compatibility}%)` : ''}
                  </p>
                </div>
                <div className="flex items-center gap-3 shrink-0">
                  <span className="text-xs text-slate-400">
                    {h.created_at ? new Date(h.created_at).toLocaleString() : ''}
                  </span>
                  <Link
                    to={`/analysis/${h.analysis_id}`}
                    className="rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-indigo-600 hover:text-white px-3.5 py-2 text-xs font-semibold transition"
                  >
                    Open Report
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
