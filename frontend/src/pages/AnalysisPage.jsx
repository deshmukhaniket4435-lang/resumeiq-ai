import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  AlertCircle,
  AlertTriangle,
  Briefcase,
  Check,
  CheckCircle2,
  Copy,
  Download,
  Info,
  Lightbulb,
  RefreshCw,
  UploadCloud,
  Wand2,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { resumeAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';
import ProgressBar from '../components/ProgressBar';
import ScoreRing from '../components/ScoreRing';
import CustomJdMatcher from '../components/CustomJdMatcher';

export default function AnalysisPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [resumes, setResumes] = useState([]);
  const [payload, setPayload] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reanalyzing, setReanalyzing] = useState(false);
  const [exportingPdf, setExportingPdf] = useState(false);
  const [copiedIdx, setCopiedIdx] = useState(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const listRes = await resumeAPI.list();
      const resumeList = listRes.data.resumes || [];
      setResumes(resumeList);

      if (id) {
        const res = await resumeAPI.getAnalysisById(id);
        setPayload(res.data);
      } else if (resumeList.length > 0) {
        const firstId = resumeList[0].id;
        const res = await resumeAPI.getById(firstId);
        setPayload(res.data);
      } else {
        setPayload(null);
      }
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [id]);

  const handleReanalyze = async () => {
    if (!payload?.resume?.id) return;
    setReanalyzing(true);
    try {
      const res = await resumeAPI.reanalyze(payload.resume.id);
      setPayload(res.data);
      showToast('Resume re-analyzed with latest profile & job catalog!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setReanalyzing(false);
    }
  };

  const handleExportPdf = async () => {
    if (!payload?.analysis?.id) return;
    setExportingPdf(true);
    try {
      const res = await resumeAPI.exportPdf(payload.analysis.id);
      const blob = new Blob([res.data], { type: 'application/pdf' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      const base = (payload?.resume?.original_filename || 'Resume').replace(/\.[^.]+$/, '');
      a.href = url;
      a.download = `ResumeIQ_Report_${base}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
      showToast('PDF report downloaded!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setExportingPdf(false);
    }
  };

  const handleCopyRewrite = (text, idx) => {
    navigator.clipboard?.writeText(text);
    setCopiedIdx(idx);
    showToast('Suggested bullet copied to clipboard!', 'success');
    setTimeout(() => setCopiedIdx(null), 1800);
  };

  if (loading) return <LoadingSpinner label="Loading AI resume evaluation..." size="lg" />;

  if (!payload || !payload.analysis) {
    return (
      <div className="rounded-2xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-12 text-center">
        <h2 className="text-xl font-bold">No Resume Analysis Found</h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          Upload a PDF or DOCX resume to view your detailed NLP breakdown and score report.
        </p>
        <Link
          to="/upload"
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white"
        >
          <UploadCloud className="h-4 w-4" />
          <span>Upload Resume</span>
        </Link>
      </div>
    );
  }

  const {
    resume,
    analysis,
    recommendations = [],
    recommended_courses = [],
    identified_roles = [],
    bullet_rewrites = [],
  } = payload;

  const radarData = [
    { subject: 'Tech Skills', score: analysis.technical_skills_score },
    { subject: 'Education', score: analysis.education_score },
    { subject: 'Projects', score: analysis.project_score },
    { subject: 'Experience', score: analysis.experience_score },
  ];

  const keywordChartData = (analysis.keywords || []).slice(0, 8);

  return (
    <div className="space-y-6">
      {/* Header & Resume Switcher */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">AI Resume Analysis Report</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Document: <span className="font-semibold text-slate-800 dark:text-slate-200">{resume?.original_filename}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {resumes.length > 1 && (
            <select
              value={analysis.id}
              onChange={(e) => navigate(`/analysis/${e.target.value}`)}
              className="rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3.5 py-2 text-sm font-medium"
            >
              {resumes.map((r) =>
                r.latest_analysis ? (
                  <option key={r.id} value={r.latest_analysis.id}>
                    {r.original_filename} ({r.latest_analysis.overall_score}/100)
                  </option>
                ) : null
              )}
            </select>
          )}
          <button
            onClick={handleExportPdf}
            disabled={exportingPdf}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 hover:opacity-95 px-4 py-2 text-sm font-semibold text-white shadow-sm disabled:opacity-60 transition"
          >
            <Download className="h-4 w-4" />
            <span>{exportingPdf ? 'Generating PDF...' : 'Export as PDF'}</span>
          </button>
          <button
            onClick={handleReanalyze}
            disabled={reanalyzing}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-4 py-2 text-sm font-semibold hover:bg-slate-50 dark:hover:bg-slate-800 disabled:opacity-60 transition"
          >
            <RefreshCw className={`h-4 w-4 ${reanalyzing ? 'animate-spin' : ''}`} />
            <span>{reanalyzing ? 'Re-analyzing...' : 'Re-analyze'}</span>
          </button>
          <Link
            to="/jobs"
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-4 py-2 text-sm font-semibold text-white transition"
          >
            <Briefcase className="h-4 w-4" />
            <span>View Matched Jobs</span>
          </Link>
        </div>
      </div>

      {/* Mandatory Disclaimer Banner */}
      <div className="flex items-start gap-3 rounded-2xl border border-indigo-200 dark:border-indigo-800/70 bg-indigo-50/70 dark:bg-indigo-950/30 p-4 text-sm text-indigo-900 dark:text-indigo-200">
        <Info className="h-5 w-5 text-indigo-600 dark:text-indigo-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold">Evaluation Notice: </span>
          {analysis.score_disclaimer}
        </div>
      </div>

      {/* Scores Overview */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm flex flex-col items-center justify-center">
          <ScoreRing score={analysis.overall_score} size={156} strokeWidth={12} label="Estimated Overall Score" />
          <div className="mt-5 grid grid-cols-2 gap-3 w-full text-center text-xs">
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-2.5">
              <span className="block text-slate-400">Word Count</span>
              <span className="font-bold text-sm">{analysis.section_metrics?.word_count || 0}</span>
            </div>
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-2.5">
              <span className="block text-slate-400">Action Verbs</span>
              <span className="font-bold text-sm">{analysis.section_metrics?.action_verbs_count || 0}</span>
            </div>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-4">
          <h2 className="text-lg font-bold">Component Scores</h2>
          <ProgressBar label="Technical Skills Score" value={analysis.technical_skills_score} />
          <ProgressBar label="Education Score" value={analysis.education_score} />
          <ProgressBar label="Project Score" value={analysis.project_score} />
          <ProgressBar label="Experience Score" value={analysis.experience_score} />
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-lg font-bold mb-2">Competency Radar</h2>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="#94a3b8" opacity={0.3} />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12 }} />
                <Radar name="Score" dataKey="score" stroke="#6366f1" fill="#6366f1" fillOpacity={0.35} />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Strengths, Weaknesses, Suggestions */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold flex items-center gap-2 text-emerald-600 dark:text-emerald-400 mb-4">
            <CheckCircle2 className="h-5 w-5" />
            Resume Strengths
          </h2>
          <ul className="space-y-2.5 text-sm">
            {analysis.strengths.map((item, idx) => (
              <li key={idx} className="rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 p-3 text-slate-700 dark:text-slate-200">
                {item}
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold flex items-center gap-2 text-rose-600 dark:text-rose-400 mb-4">
            <AlertCircle className="h-5 w-5" />
            Resume Weaknesses
          </h2>
          <ul className="space-y-2.5 text-sm">
            {analysis.weaknesses.length > 0 ? (
              analysis.weaknesses.map((item, idx) => (
                <li key={idx} className="rounded-xl bg-rose-50/70 dark:bg-rose-950/30 p-3 text-slate-700 dark:text-slate-200">
                  {item}
                </li>
              ))
            ) : (
              <li className="text-slate-400">No major weaknesses identified.</li>
            )}
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold flex items-center gap-2 text-amber-600 dark:text-amber-400 mb-4">
            <Lightbulb className="h-5 w-5" />
            Improvement Suggestions
          </h2>
          <ul className="space-y-2.5 text-sm">
            {analysis.suggestions.map((item, idx) => (
              <li key={idx} className="rounded-xl bg-amber-50/70 dark:bg-amber-950/30 p-3 text-slate-700 dark:text-slate-200">
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Missing Skills & Top Keywords */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
          <div>
            <h2 className="text-base font-bold mb-3">Detected Technical &amp; Soft Skills</h2>
            <div className="flex flex-wrap gap-2">
              {analysis.technical_skills.map((s) => (
                <span
                  key={s}
                  className="rounded-lg bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:text-indigo-300"
                >
                  {s}
                </span>
              ))}
              {analysis.soft_skills.map((s) => (
                <span
                  key={s}
                  className="rounded-lg bg-teal-50 dark:bg-teal-950/60 border border-teal-200 dark:border-teal-800 px-2.5 py-1 text-xs font-semibold text-teal-700 dark:text-teal-300"
                >
                  {s}
                </span>
              ))}
            </div>
          </div>

          <div>
            <h3 className="text-sm font-bold flex items-center gap-2 text-amber-600 dark:text-amber-400 mb-2.5">
              <AlertTriangle className="h-4 w-4" />
              Missing Skills Relative to Target Roles
            </h3>
            <div className="flex flex-wrap gap-2">
              {analysis.missing_skills.map((s) => (
                <span
                  key={s}
                  className="rounded-lg bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 px-2.5 py-1 text-xs font-semibold text-amber-700 dark:text-amber-300"
                >
                  {s}
                </span>
              ))}
            </div>
          </div>

          {recommendations.length > 0 && (
            <div className="pt-2 border-t border-slate-200 dark:border-slate-800">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 block mb-2">
                Top Compatible Roles (Sample Dataset)
              </span>
              <div className="space-y-2">
                {recommendations.slice(0, 3).map((rec) => (
                  <div key={rec.id || rec.job_id} className="flex items-center justify-between text-sm">
                    <span className="font-medium">{rec.job?.title}</span>
                    <span className="font-bold text-indigo-600 dark:text-indigo-400">
                      {rec.compatibility_score}%
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-4">Top NLP Extracted Keywords</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={keywordChartData} layout="vertical" margin={{ top: 5, right: 20, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis dataKey="keyword" type="category" width={90} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#8b5cf6" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Role Identification & Coursera Course Recommendations */}
      {(identified_roles.length > 0 || recommended_courses.length > 0) && (
        <div className="grid gap-6 lg:grid-cols-2">
          {identified_roles.length > 0 && (
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-3">
              <h2 className="text-base font-bold">
                Identified Industry Roles (from job_title_des.csv)
              </h2>
              <div className="space-y-2.5">
                {identified_roles.map((r) => (
                  <div
                    key={r.job_title}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/50 p-3"
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-bold">{r.job_title}</span>
                      <span className="rounded-md bg-indigo-100 dark:bg-indigo-950 px-2 py-0.5 text-xs font-extrabold text-indigo-700 dark:text-indigo-300">
                        {r.similarity_score}% Match
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
                      {r.sample_description_excerpt}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {recommended_courses.length > 0 && (
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-bold">Recommended Coursera Courses</h2>
                <Link to="/courses" className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline">
                  View All
                </Link>
              </div>
              <div className="space-y-2.5">
                {recommended_courses.slice(0, 4).map((item, idx) => {
                  const c = item.course || item;
                  return (
                    <div
                      key={c.id || idx}
                      className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/50 p-3"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-sm font-bold truncate">{c.title}</span>
                        <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400 shrink-0">
                          {item.match_score}% Fit
                        </span>
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5">
                        {c.organization} {c.level ? `• ${c.level}` : ''} {c.rating ? `• ★ ${c.rating}` : ''}
                      </p>
                      {item.reason && (
                        <p className="text-xs text-indigo-600 dark:text-indigo-400 mt-1">{item.reason}</p>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}

      {/* ATS Weak Bullet-Point Optimizer */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-bold flex items-center gap-2">
              <Wand2 className="h-5 w-5 text-violet-500" />
              ATS Bullet-Point Optimizer
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Scans your resume for weak/passive bullet points or missing metrics and proposes stronger action-verb + impact rewrites.
            </p>
          </div>
          <span className="rounded-lg bg-violet-50 dark:bg-violet-950/60 px-3 py-1 text-xs font-bold text-violet-700 dark:text-violet-300">
            {bullet_rewrites.length} Bullet(s) Flagged
          </span>
        </div>

        {bullet_rewrites.length > 0 ? (
          <div className="space-y-3">
            {bullet_rewrites.map((item, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 p-4 space-y-2.5"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap gap-1.5">
                    {item.issues.map((iss) => (
                      <span
                        key={iss}
                        className="rounded-md bg-amber-100 dark:bg-amber-950/60 px-2 py-0.5 text-[11px] font-semibold text-amber-800 dark:text-amber-300"
                      >
                        {iss}
                      </span>
                    ))}
                  </div>
                  <span className="text-[11px] font-bold uppercase text-slate-400">
                    {item.severity} Priority
                  </span>
                </div>

                <div className="grid gap-3 md:grid-cols-2">
                  <div className="rounded-lg border border-rose-200 dark:border-rose-800/60 bg-white dark:bg-slate-900 p-3">
                    <span className="block text-[10px] font-bold uppercase tracking-wider text-rose-500 mb-1">
                      Original Resume Line
                    </span>
                    <p className="text-xs text-slate-600 dark:text-slate-300">{item.original}</p>
                  </div>
                  <div className="rounded-lg border border-emerald-200 dark:border-emerald-800/60 bg-white dark:bg-slate-900 p-3">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400">
                        Action-Verb + Impact Rewrite
                      </span>
                      <button
                        type="button"
                        onClick={() => handleCopyRewrite(item.suggested_rewrite, idx)}
                        className="inline-flex items-center gap-1 text-[11px] font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
                      >
                        {copiedIdx === idx ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
                        <span>{copiedIdx === idx ? 'Copied' : 'Copy'}</span>
                      </button>
                    </div>
                    <p className="text-xs font-medium text-slate-800 dark:text-slate-100">
                      {item.suggested_rewrite}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-800/60 p-4 text-xs text-emerald-800 dark:text-emerald-300">
            Great job — your extracted bullet points already use strong action verbs and measurable metrics!
          </div>
        )}
      </div>

      {/* Custom JD Matcher */}
      <CustomJdMatcher analysisId={analysis.id} />
    </div>
  );
}
