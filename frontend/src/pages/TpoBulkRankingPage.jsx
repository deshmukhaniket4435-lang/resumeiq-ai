import React, { useEffect, useRef, useState } from 'react';
import {
  Download,
  FileSpreadsheet,
  FolderOpen,
  Sparkles,
  Trophy,
  UploadCloud,
  Users,
  X,
} from 'lucide-react';
import { jobsAPI, tpoAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';

export default function TpoBulkRankingPage() {
  const { showToast } = useToast();
  const fileInputRef = useRef(null);

  const [sourceMode, setSourceMode] = useState('upload'); // 'upload' | 'folder'
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [folderInfo, setFolderInfo] = useState({ available: false, folder: '', count: 0 });
  const [folderLimit, setFolderLimit] = useState(20);
  const [jobs, setJobs] = useState([]);
  const [targetMode, setTargetMode] = useState('job'); // 'job' | 'custom_jd'
  const [selectedJobId, setSelectedJobId] = useState('');
  const [customJd, setCustomJd] = useState('');
  const [ranking, setRanking] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    Promise.all([jobsAPI.list(), tpoAPI.folderInfo()])
      .then(([jRes, fRes]) => {
        const jobList = jRes.data.jobs || [];
        setJobs(jobList);
        if (jobList.length > 0) setSelectedJobId(String(jobList[0].id));
        setFolderInfo(fRes.data || { available: false, folder: '', count: 0 });
      })
      .catch((err) => showToast(err.message, 'error'));
  }, [showToast]);

  const handleFilePick = (fileList) => {
    const valid = Array.from(fileList || []).filter((f) =>
      ['pdf', 'docx'].includes(f.name.split('.').pop()?.toLowerCase())
    );
    if (valid.length === 0) {
      showToast('Please select valid PDF or DOCX resume files.', 'error');
      return;
    }
    setSelectedFiles(valid);
  };

  const handleRunRanking = async () => {
    if (sourceMode === 'upload' && selectedFiles.length === 0) {
      showToast('Please select at least one PDF or DOCX resume to rank.', 'error');
      return;
    }
    if (targetMode === 'custom_jd' && customJd.trim().length < 15) {
      showToast('Please enter a Custom JD of at least 15 characters.', 'error');
      return;
    }

    setRanking(true);
    try {
      const fd = new FormData();
      if (targetMode === 'job' && selectedJobId) {
        fd.append('job_id', selectedJobId);
      } else if (targetMode === 'custom_jd') {
        fd.append('custom_jd', customJd.trim());
      }

      if (sourceMode === 'folder') {
        fd.append('scan_local', 'true');
        fd.append('limit', String(folderLimit));
      } else {
        selectedFiles.forEach((f) => fd.append('files', f));
      }

      const res = await tpoAPI.rank(fd);
      setResult(res.data);
      showToast(`Ranked ${res.data.total_processed} candidate(s) successfully!`, 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setRanking(false);
    }
  };

  const handleDownloadCsv = () => {
    if (!result?.candidates?.length) return;
    const headers = [
      'Rank',
      'Candidate Name',
      'Email',
      'Filename',
      'ATS Score',
      'Match %',
      'Key Skills',
      'Matched Skills',
      'Missing Skills',
    ];
    const escapeCsv = (val) => `"${String(val ?? '').replace(/"/g, '""')}"`;
    const rows = result.candidates.map((c) => [
      c.rank,
      c.candidate_name,
      c.email,
      c.filename,
      c.ats_score,
      c.match_percentage,
      (c.key_skills || []).join('; '),
      (c.matched_skills || []).join('; '),
      (c.missing_skills || []).join('; '),
    ]);
    const csvContent = [headers.map(escapeCsv).join(','), ...rows.map((r) => r.map(escapeCsv).join(','))].join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ResumeIQ_TPO_Shortlist_${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    showToast('Shortlist CSV downloaded!', 'success');
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 dark:bg-indigo-950/70 px-3 py-1 text-xs font-bold text-indigo-600 dark:text-indigo-300 mb-2">
            <Users className="h-3.5 w-3.5" />
            College Placement Cell Mode
          </span>
          <h1 className="text-2xl font-extrabold tracking-tight">TPO Bulk Resume Ranking</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Batch-rank multiple student resumes (or scan your local Resumes dataset folder) against any target role or custom JD.
          </p>
        </div>
        {result?.candidates?.length > 0 && (
          <button
            type="button"
            onClick={handleDownloadCsv}
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition shrink-0"
          >
            <Download className="h-4 w-4" />
            <span>Download Shortlist CSV</span>
          </button>
        )}
      </div>

      {/* Configuration Card */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
        <div className="grid gap-5 md:grid-cols-2">
          {/* Candidate Source */}
          <div className="space-y-3">
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400">
              1. Resume Batch Source
            </label>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setSourceMode('upload')}
                className={`flex-1 inline-flex items-center justify-center gap-2 rounded-xl border px-3 py-2.5 text-xs font-bold transition ${
                  sourceMode === 'upload'
                    ? 'border-indigo-600 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300'
                    : 'border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300'
                }`}
              >
                <UploadCloud className="h-4 w-4" />
                Upload Multiple Files
              </button>
              <button
                type="button"
                onClick={() => setSourceMode('folder')}
                disabled={!folderInfo.available}
                className={`flex-1 inline-flex items-center justify-center gap-2 rounded-xl border px-3 py-2.5 text-xs font-bold transition disabled:opacity-50 ${
                  sourceMode === 'folder'
                    ? 'border-indigo-600 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300'
                    : 'border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300'
                }`}
              >
                <FolderOpen className="h-4 w-4" />
                Scan Resumes Folder ({folderInfo.count})
              </button>
            </div>

            {sourceMode === 'upload' ? (
              <div className="space-y-2">
                <div
                  onClick={() => fileInputRef.current?.click()}
                  className="cursor-pointer rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-700 hover:border-indigo-400 p-5 text-center transition"
                >
                  <input
                    ref={fileInputRef}
                    type="file"
                    multiple
                    accept=".pdf,.docx"
                    className="hidden"
                    onChange={(e) => handleFilePick(e.target.files)}
                  />
                  <UploadCloud className="mx-auto h-7 w-7 text-indigo-500" />
                  <p className="mt-2 text-xs font-semibold">
                    Click to select multiple PDF or DOCX resumes ({selectedFiles.length} selected)
                  </p>
                </div>
                {selectedFiles.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {selectedFiles.slice(0, 6).map((f) => (
                      <span
                        key={f.name}
                        className="inline-flex items-center gap-1 rounded-lg bg-slate-100 dark:bg-slate-800 px-2 py-1 text-[11px] font-medium"
                      >
                        {f.name}
                      </span>
                    ))}
                    {selectedFiles.length > 6 && (
                      <span className="text-[11px] text-slate-400">+{selectedFiles.length - 6} more</span>
                    )}
                    <button
                      type="button"
                      onClick={() => setSelectedFiles([])}
                      className="text-[11px] text-rose-500 hover:underline inline-flex items-center gap-0.5"
                    >
                      <X className="h-3 w-3" /> Clear
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/50 p-4 space-y-2">
                <p className="text-xs font-medium text-slate-600 dark:text-slate-300">
                  Source: <code className="text-[11px] font-semibold">{folderInfo.folder}</code> ({folderInfo.count} resumes detected)
                </p>
                <div className="flex items-center gap-3">
                  <label className="text-xs font-semibold text-slate-500">Batch size:</label>
                  <select
                    value={folderLimit}
                    onChange={(e) => setFolderLimit(Number(e.target.value))}
                    className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-1.5 text-xs font-semibold"
                  >
                    <option value={10}>Top 10 Resumes (Fast)</option>
                    <option value={20}>20 Resumes</option>
                    <option value={50}>50 Resumes</option>
                    <option value={100}>100 Resumes</option>
                  </select>
                </div>
              </div>
            )}
          </div>

          {/* Target Criteria */}
          <div className="space-y-3">
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400">
              2. Target Role or Custom Job Description
            </label>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setTargetMode('job')}
                className={`flex-1 rounded-xl border px-3 py-2.5 text-xs font-bold transition ${
                  targetMode === 'job'
                    ? 'border-indigo-600 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300'
                    : 'border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300'
                }`}
              >
                Select Target Job
              </button>
              <button
                type="button"
                onClick={() => setTargetMode('custom_jd')}
                className={`flex-1 rounded-xl border px-3 py-2.5 text-xs font-bold transition ${
                  targetMode === 'custom_jd'
                    ? 'border-indigo-600 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300'
                    : 'border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300'
                }`}
              >
                Paste Custom JD
              </button>
            </div>

            {targetMode === 'job' ? (
              <select
                value={selectedJobId}
                onChange={(e) => setSelectedJobId(e.target.value)}
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:outline-none"
              >
                {jobs.map((j) => (
                  <option key={j.id} value={j.id}>
                    [{j.category}] {j.title} — {j.company_name}
                  </option>
                ))}
              </select>
            ) : (
              <textarea
                rows={4}
                value={customJd}
                onChange={(e) => setCustomJd(e.target.value)}
                placeholder="Paste placement drive Job Description (e.g., Java, Spring Boot, SQL, React, REST API)..."
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
              />
            )}
          </div>
        </div>

        <div className="flex justify-end pt-2 border-t border-slate-200 dark:border-slate-800">
          <button
            type="button"
            onClick={handleRunRanking}
            disabled={ranking}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-6 py-2.5 text-sm font-semibold text-white shadow-md hover:opacity-95 disabled:opacity-60 transition"
          >
            <Sparkles className="h-4 w-4" />
            <span>{ranking ? 'Parsing & Ranking Candidates...' : 'Rank Candidates Now'}</span>
          </button>
        </div>
      </div>

      {/* Leaderboard */}
      {ranking ? (
        <LoadingSpinner label="Running PyMuPDF / python-docx parsing & TF-IDF candidate ranking..." size="lg" />
      ) : result ? (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold flex items-center gap-2">
                <Trophy className="h-5 w-5 text-amber-500" />
                Candidate Shortlist Leaderboard ({result.total_processed} Ranked)
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Benchmark: <span className="font-semibold">{result.target_label}</span>
                {result.skipped_files?.length > 0 ? ` • ${result.skipped_files.length} skipped` : ''}
              </p>
            </div>
            <button
              type="button"
              onClick={handleDownloadCsv}
              className="inline-flex items-center gap-2 rounded-xl border border-emerald-300 dark:border-emerald-700 bg-emerald-50 dark:bg-emerald-950/40 px-4 py-2 text-xs font-bold text-emerald-700 dark:text-emerald-300 hover:bg-emerald-100 transition"
            >
              <FileSpreadsheet className="h-4 w-4" />
              <span>Export Shortlist CSV</span>
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-xs uppercase text-slate-400">
                  <th className="py-3 pr-3">Rank</th>
                  <th className="py-3 pr-4">Candidate</th>
                  <th className="py-3 pr-4">ATS Score</th>
                  <th className="py-3 pr-4">Key Skills</th>
                  <th className="py-3 text-right">Match %</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {result.candidates.map((c) => (
                  <tr key={`${c.rank}-${c.filename}`} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                    <td className="py-3.5 pr-3">
                      <span
                        className={`inline-flex h-7 w-7 items-center justify-center rounded-full text-xs font-extrabold ${
                          c.rank === 1
                            ? 'bg-amber-100 text-amber-700 dark:bg-amber-950 dark:text-amber-300'
                            : c.rank <= 3
                            ? 'bg-indigo-100 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300'
                            : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
                        }`}
                      >
                        #{c.rank}
                      </span>
                    </td>
                    <td className="py-3.5 pr-4">
                      <div className="font-bold">{c.candidate_name}</div>
                      <div className="text-xs text-slate-400">
                        {c.email} &bull; {c.filename}
                      </div>
                    </td>
                    <td className="py-3.5 pr-4">
                      <span className="rounded-lg bg-slate-100 dark:bg-slate-800 px-2.5 py-1 text-xs font-bold">
                        {c.ats_score} / 100
                      </span>
                    </td>
                    <td className="py-3.5 pr-4">
                      <div className="flex flex-wrap gap-1 max-w-md">
                        {(c.key_skills || []).slice(0, 5).map((sk) => (
                          <span
                            key={sk}
                            className="rounded-md bg-indigo-50 dark:bg-indigo-950/60 px-2 py-0.5 text-[11px] font-medium text-indigo-700 dark:text-indigo-300"
                          >
                            {sk}
                          </span>
                        ))}
                        {c.skills_count > 5 && (
                          <span className="text-[11px] text-slate-400">+{c.skills_count - 5}</span>
                        )}
                      </div>
                    </td>
                    <td className="py-3.5 text-right">
                      <span className="rounded-lg bg-gradient-to-r from-indigo-600 to-violet-600 px-2.5 py-1 text-xs font-extrabold text-white">
                        {c.match_percentage}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : null}
    </div>
  );
}
