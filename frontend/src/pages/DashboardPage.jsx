import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowUpRight,
  Award,
  BookOpen,
  Briefcase,
  CheckCircle2,
  ExternalLink,
  FileText,
  Lightbulb,
  Sparkles,
  Star,
  TrendingUp,
  UploadCloud,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { resumeAPI } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';
import ScoreRing from '../components/ScoreRing';

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    resumeAPI
      .dashboard()
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading your career analytics..." size="lg" />;
  if (error) {
    return (
      <div className="rounded-2xl border border-rose-200 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/30 p-6 text-rose-700 dark:text-rose-300">
        {error}
      </div>
    );
  }

  const latest = data?.latest_analysis;
  const recommendedJobs = data?.recommended_jobs || [];
  const recommendedCourses = data?.recommended_courses || [];
  const history = data?.recent_history || [];
  const scoreTrend = data?.score_trend || [];

  const dimensionData = latest
    ? [
        { name: 'Tech Skills', score: latest.technical_skills_score },
        { name: 'Education', score: latest.education_score },
        { name: 'Projects', score: latest.project_score },
        { name: 'Experience', score: latest.experience_score },
      ]
    : [];

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-2xl border border-slate-200 dark:border-slate-800 bg-gradient-to-r from-indigo-600 via-violet-600 to-indigo-700 p-6 text-white shadow-lg">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">
            Welcome back, {data?.user?.full_name}
          </h1>
          <p className="mt-1 text-sm text-indigo-100">
            Target Role:{' '}
            <span className="font-semibold text-white">
              {data?.user?.target_role || 'Not set'}
            </span>{' '}
            &bull; Track your resume quality, skill gaps, and matched sample opportunities.
          </p>
        </div>
        <Link
          to="/upload"
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-bold text-indigo-700 shadow-md hover:bg-indigo-50 transition shrink-0"
        >
          <UploadCloud className="h-4.5 w-4.5" />
          <span>Upload Resume</span>
        </Link>
      </div>

      {/* Empty State when no resume uploaded yet */}
      {!latest ? (
        <div className="rounded-2xl border-2 border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-12 text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400">
            <FileText className="h-7 w-7" />
          </div>
          <h2 className="mt-4 text-xl font-bold">No Resumes Analyzed Yet</h2>
          <p className="mx-auto mt-2 max-w-md text-sm text-slate-500 dark:text-slate-400">
            Upload your PDF or DOCX resume to unlock AI skill extraction, estimated resume scoring,
            TF-IDF job recommendations, and personalized improvement tips.
          </p>
          <Link
            to="/upload"
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3 text-sm font-semibold text-white hover:bg-indigo-700 transition"
          >
            <UploadCloud className="h-4.5 w-4.5" />
            <span>Analyze Your First Resume</span>
          </Link>
        </div>
      ) : (
        <>
          {/* KPI Summary Cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
                <span>Resumes Analyzed</span>
                <FileText className="h-4.5 w-4.5 text-indigo-500" />
              </div>
              <div className="mt-2 text-3xl font-extrabold">{data.total_resumes_analyzed}</div>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                {data.total_uploaded_resumes} stored document(s)
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
                <span>Latest Resume Score</span>
                <Award className="h-4.5 w-4.5 text-emerald-500" />
              </div>
              <div className="mt-2 text-3xl font-extrabold text-indigo-600 dark:text-indigo-400">
                {latest.overall_score} <span className="text-base font-semibold text-slate-400">/ 100</span>
              </div>
              <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
                Estimated guidance score
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
                <span>Top Skills Found</span>
                <Sparkles className="h-4.5 w-4.5 text-violet-500" />
              </div>
              <div className="mt-2 text-3xl font-extrabold">
                {latest.technical_skills.length + latest.soft_skills.length}
              </div>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                {latest.technical_skills.length} technical &bull; {latest.soft_skills.length} soft
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
                <span>Best Job Match</span>
                <Briefcase className="h-4.5 w-4.5 text-amber-500" />
              </div>
              <div className="mt-2 text-lg font-bold truncate">
                {recommendedJobs[0]?.job?.title || 'N/A'}
              </div>
              <p className="mt-1 text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                {recommendedJobs[0]
                  ? `${recommendedJobs[0].compatibility_score}% Compatibility (Sample)`
                  : 'No matches'}
              </p>
            </div>
          </div>

          {/* Charts Row */}
          <div className="grid gap-6 lg:grid-cols-3">
            {/* Overall Score Ring + Dimension BarChart */}
            <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-lg font-bold">Latest Resume Score Breakdown</h2>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {latest.score_disclaimer}
                  </p>
                </div>
                <Link
                  to={`/analysis/${latest.id}`}
                  className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline flex items-center gap-1 shrink-0"
                >
                  Full Report <ArrowUpRight className="h-3.5 w-3.5" />
                </Link>
              </div>

              <div className="grid gap-6 sm:grid-cols-3 items-center">
                <div className="flex justify-center">
                  <ScoreRing score={latest.overall_score} />
                </div>
                <div className="sm:col-span-2 h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={dimensionData} margin={{ top: 10, right: 16, left: -16, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                      <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Bar dataKey="score" fill="#6366f1" radius={[8, 8, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Score Trend Chart */}
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm flex flex-col">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-bold flex items-center gap-2">
                  <TrendingUp className="h-4.5 w-4.5 text-indigo-500" />
                  Score Trend
                </h2>
              </div>
              <div className="flex-1 min-h-[210px]">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={scoreTrend} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <defs>
                      <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6366f1" stopOpacity={0.35} />
                        <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                    <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Area
                      type="monotone"
                      dataKey="overall_score"
                      stroke="#6366f1"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#scoreGrad)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Skills & Suggestions Row */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
              <div>
                <h2 className="text-lg font-bold flex items-center gap-2 mb-3">
                  <CheckCircle2 className="h-4.5 w-4.5 text-emerald-500" />
                  Top Extracted Skills
                </h2>
                <div className="flex flex-wrap gap-2">
                  {latest.technical_skills.length > 0 ? (
                    latest.technical_skills.map((skill) => (
                      <span
                        key={skill}
                        className="rounded-lg bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 px-2.5 py-1 text-xs font-semibold text-emerald-700 dark:text-emerald-300"
                      >
                        {skill}
                      </span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-400">No technical skills detected.</span>
                  )}
                </div>
              </div>

              <div>
                <h3 className="text-sm font-bold flex items-center gap-2 mb-2.5 text-amber-600 dark:text-amber-400">
                  <AlertTriangle className="h-4 w-4" />
                  Missing High-Demand Skills
                </h3>
                <div className="flex flex-wrap gap-2">
                  {latest.missing_skills.length > 0 ? (
                    latest.missing_skills.map((skill) => (
                      <span
                        key={skill}
                        className="rounded-lg bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 px-2.5 py-1 text-xs font-semibold text-amber-700 dark:text-amber-300"
                      >
                        {skill}
                      </span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-400">Great coverage for your target track!</span>
                  )}
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
              <h2 className="text-lg font-bold flex items-center gap-2 mb-4">
                <Lightbulb className="h-4.5 w-4.5 text-amber-500" />
                Career Improvement Suggestions
              </h2>
              <ul className="space-y-2.5">
                {latest.suggestions.map((tip, idx) => (
                  <li
                    key={idx}
                    className="flex items-start gap-2.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 p-3 text-sm text-slate-700 dark:text-slate-200"
                  >
                    <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-indigo-100 dark:bg-indigo-900 text-[11px] font-bold text-indigo-700 dark:text-indigo-300">
                      {idx + 1}
                    </span>
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Recommended Jobs & Recent History */}
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-lg font-bold">Recommended Jobs (Sample Dataset)</h2>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Ranked by TF-IDF Cosine Similarity &amp; skill overlap
                  </p>
                </div>
                <Link
                  to="/jobs"
                  className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
                >
                  View All Matches
                </Link>
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                {recommendedJobs.slice(0, 4).map((rec) => (
                  <div
                    key={rec.id || rec.job_id}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 p-4 hover:border-indigo-400 transition"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <span className="inline-block rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-slate-500">
                          {rec.job?.category} &bull; Sample
                        </span>
                        <h3 className="mt-1.5 font-bold text-sm">{rec.job?.title}</h3>
                        <p className="text-xs text-slate-500 dark:text-slate-400">
                          {rec.job?.company_name}
                        </p>
                      </div>
                      <span className="rounded-lg bg-indigo-50 dark:bg-indigo-950 px-2.5 py-1 text-xs font-extrabold text-indigo-600 dark:text-indigo-400">
                        {rec.compatibility_score}%
                      </span>
                    </div>
                    <div className="mt-3 flex items-center justify-between text-xs">
                      <span className="text-emerald-600 dark:text-emerald-400 font-medium">
                        {rec.matching_skills.length} matched
                      </span>
                      <Link
                        to={`/skill-gap?jobId=${rec.job_id}`}
                        className="font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
                      >
                        Skill Gap &rarr;
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-bold">Recent History</h2>
                <Link
                  to="/history"
                  className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
                >
                  All History
                </Link>
              </div>
              <div className="space-y-3">
                {history.slice(0, 5).map((item) => (
                  <Link
                    key={item.id}
                    to={`/analysis/${item.analysis_id}`}
                    className="block rounded-xl border border-slate-200 dark:border-slate-800 p-3 hover:bg-slate-50 dark:hover:bg-slate-800/60 transition"
                  >
                    <div className="flex items-center justify-between">
                      <span className="truncate text-sm font-semibold">{item.resume_filename}</span>
                      <span className="text-xs font-bold text-indigo-600 dark:text-indigo-400">
                        {item.overall_score}/100
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-500 dark:text-slate-400 truncate">
                      Top Match: {item.top_recommended_job || 'N/A'}
                    </p>
                  </Link>
                ))}
              </div>
            </div>
          </div>

          {/* Recommended Coursera Courses */}
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-lg font-bold flex items-center gap-2">
                  <BookOpen className="h-5 w-5 text-indigo-500" />
                  Recommended Coursera Courses
                </h2>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Matched from your Coursera CSV datasets to bridge missing skills
                </p>
              </div>
              <Link
                to="/courses"
                className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
              >
                Explore All Courses
              </Link>
            </div>
            {recommendedCourses.length > 0 ? (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {recommendedCourses.slice(0, 4).map((item, idx) => {
                  const c = item.course || item;
                  return (
                    <div
                      key={c.id || idx}
                      className="flex flex-col justify-between rounded-xl border border-slate-200 dark:border-slate-800 p-4 hover:border-indigo-400 transition"
                    >
                      <div>
                        <div className="flex items-center justify-between gap-2">
                          <span className="rounded-md bg-indigo-50 dark:bg-indigo-950/70 px-2 py-0.5 text-[10px] font-bold text-indigo-600 dark:text-indigo-300">
                            {c.level || 'Course'}
                          </span>
                          {c.rating && (
                            <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-600 dark:text-amber-400">
                              <Star className="h-3 w-3 fill-amber-400 text-amber-400" />
                              {c.rating}
                            </span>
                          )}
                        </div>
                        <h3 className="mt-2 text-sm font-bold line-clamp-2">{c.title}</h3>
                        <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{c.organization}</p>
                        {item.reason && (
                          <p className="mt-2 text-[11px] text-emerald-700 dark:text-emerald-300 line-clamp-2">
                            {item.reason}
                          </p>
                        )}
                      </div>
                      {c.course_url && (
                        <a
                          href={c.course_url}
                          target="_blank"
                          rel="noreferrer"
                          className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
                        >
                          <span>View on Coursera</span>
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-sm text-slate-500">
                Upload a resume or visit Course Recommendations to browse Coursera programs.
              </p>
            )}
          </div>
        </>
      )}
    </div>
  );
}
