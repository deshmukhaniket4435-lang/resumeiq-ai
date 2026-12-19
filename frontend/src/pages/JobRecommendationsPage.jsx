import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Briefcase,
  Building2,
  CheckCircle2,
  Database,
  MapPin,
  Search,
  Sparkles,
  Target,
  UploadCloud,
  XCircle,
} from 'lucide-react';
import { jobsAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';
import CustomJdMatcher from '../components/CustomJdMatcher';

const CATEGORIES = [
  'All',
  'Data Analyst',
  'Python Developer',
  'Web Developer',
  'Full Stack Developer',
  'Software Developer',
  'Data Scientist',
  'Machine Learning Engineer',
  'Business Analyst',
  'SQL Developer',
  'Power BI Developer',
];

export default function JobRecommendationsPage() {
  const { showToast } = useToast();
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [search, setSearch] = useState('');
  const [recommendations, setRecommendations] = useState([]);
  const [identifiedRoles, setIdentifiedRoles] = useState([]);
  const [fallbackJobs, setFallbackJobs] = useState([]);
  const [hasAnalysis, setHasAnalysis] = useState(true);
  const [resumeFilename, setResumeFilename] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    jobsAPI
      .recommendations({ category: selectedCategory })
      .then((res) => {
        const recs = res.data.recommendations || [];
        if (recs.length === 0 && !res.data.analysis_id) {
          setHasAnalysis(false);
          return jobsAPI.list({ category: selectedCategory }).then((jRes) => {
            setFallbackJobs(jRes.data.jobs || []);
          });
        }
        setHasAnalysis(true);
        setResumeFilename(res.data.resume_filename || '');
        setRecommendations(recs);
        setIdentifiedRoles(res.data.identified_roles || []);
      })
      .catch((err) => showToast(err.message, 'error'))
      .finally(() => setLoading(false));
  }, [selectedCategory, showToast]);

  const filteredRecs = recommendations.filter((rec) => {
    if (!search.trim()) return true;
    const q = search.toLowerCase();
    return (
      rec.job.title.toLowerCase().includes(q) ||
      rec.job.company_name.toLowerCase().includes(q) ||
      rec.job.description.toLowerCase().includes(q) ||
      rec.job.required_skills.some((s) => s.toLowerCase().includes(q))
    );
  });

  const filteredFallback = fallbackJobs.filter((job) => {
    if (!search.trim()) return true;
    const q = search.toLowerCase();
    return (
      job.title.toLowerCase().includes(q) ||
      job.company_name.toLowerCase().includes(q) ||
      job.required_skills.some((s) => s.toLowerCase().includes(q))
    );
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">Intelligent Job Recommendations</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {hasAnalysis
              ? `Ranked for "${resumeFilename}" using Scikit-learn TF-IDF Vectorization & Cosine Similarity.`
              : 'Browse sample job openings across 10 Computer Science career categories.'}
          </p>
        </div>
        {!hasAnalysis && (
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white"
          >
            <UploadCloud className="h-4 w-4" />
            <span>Upload Resume for AI Ranking</span>
          </Link>
        )}
      </div>

      {/* Explicit Sample Dataset Banner */}
      <div className="flex items-start gap-3 rounded-2xl border border-amber-200 dark:border-amber-800/70 bg-amber-50/70 dark:bg-amber-950/30 p-4 text-sm text-amber-900 dark:text-amber-200">
        <Database className="h-5 w-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold">Sample Dataset Notice: </span>
          All job openings displayed here are curated sample job descriptions across 10 Computer Science
          categories stored in the local database for academic demonstration — not live external job
          postings. Industry role identification below uses <code className="text-xs font-semibold">job_title_des.csv</code>.
        </div>
      </div>

      {/* Identified Industry Roles from job_title_des.csv */}
      {hasAnalysis && identifiedRoles.length > 0 && (
        <div className="rounded-2xl border border-indigo-200 dark:border-indigo-800/70 bg-white dark:bg-slate-900 p-5 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-indigo-500" />
              AI Role Identification (TF-IDF match on 2,277 records in job_title_des.csv)
            </h2>
            <span className="text-[11px] font-medium text-slate-400">Dataset Role Classifier</span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
            {identifiedRoles.map((role) => (
              <div
                key={role.job_title}
                className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/50 p-3"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold truncate">{role.job_title}</span>
                  <span className="rounded-md bg-indigo-100 dark:bg-indigo-950 px-1.5 py-0.5 text-[11px] font-extrabold text-indigo-700 dark:text-indigo-300">
                    {role.similarity_score}%
                  </span>
                </div>
                <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
                  {role.dataset_records_count} dataset profiles
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Custom Job Description Matcher */}
      {hasAnalysis && <CustomJdMatcher />}

      {/* Search & Category Filter */}
      <div className="space-y-3">
        <div className="relative max-w-md">
          <Search className="absolute left-3.5 top-3 h-4.5 w-4.5 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by job title, skill, or company..."
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 pl-10 pr-4 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
          />
        </div>

        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold border transition ${
                selectedCategory === cat
                  ? 'border-indigo-600 bg-indigo-600 text-white shadow-sm'
                  : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:border-indigo-400'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Calculating TF-IDF & Cosine Similarity rankings..." />
      ) : hasAnalysis ? (
        <div className="grid gap-5 md:grid-cols-2">
          {filteredRecs.map((rec) => {
            const job = rec.job;
            return (
              <div
                key={job.id}
                className="flex flex-col justify-between rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm hover:shadow-md transition"
              >
                <div className="space-y-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="rounded-md bg-indigo-50 dark:bg-indigo-950/70 px-2.5 py-0.5 text-[11px] font-bold text-indigo-600 dark:text-indigo-300">
                          {job.category}
                        </span>
                        <span className="rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-semibold uppercase text-slate-500">
                          Sample Data
                        </span>
                      </div>
                      <h2 className="mt-2 text-lg font-bold">{job.title}</h2>
                      <div className="mt-1 flex flex-wrap items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
                        <span className="flex items-center gap-1">
                          <Building2 className="h-3.5 w-3.5" /> {job.company_name}
                        </span>
                        <span className="flex items-center gap-1">
                          <MapPin className="h-3.5 w-3.5" /> {job.location}
                        </span>
                      </div>
                    </div>

                    <div className="text-right shrink-0">
                      <div className="rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 px-3 py-1.5 text-white shadow-sm">
                        <span className="block text-lg font-extrabold leading-none">
                          {rec.compatibility_score}%
                        </span>
                        <span className="text-[10px] uppercase tracking-wider opacity-85">Match</span>
                      </div>
                      <span className="mt-1 block text-[11px] text-slate-400">
                        TF-IDF: {rec.tfidf_similarity}% &bull; Skill: {rec.skill_match_ratio}%
                      </span>
                      <span className="block text-[10px] text-slate-400">
                        Edu: {rec.education_match_score ?? 80}% &bull; Exp: {rec.experience_match_score ?? 80}%
                      </span>
                    </div>
                  </div>

                  <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                    {job.description}
                  </p>

                  {/* Matching Skills */}
                  <div>
                    <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 flex items-center gap-1 mb-1.5">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Matching Skills ({rec.matching_skills.length})
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {rec.matching_skills.length > 0 ? (
                        rec.matching_skills.map((s) => (
                          <span
                            key={s}
                            className="rounded-md bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 px-2 py-0.5 text-xs font-medium text-emerald-700 dark:text-emerald-300"
                          >
                            {s}
                          </span>
                        ))
                      ) : (
                        <span className="text-xs text-slate-400">No direct skill matches yet</span>
                      )}
                    </div>
                  </div>

                  {/* Missing Skills */}
                  <div>
                    <span className="text-xs font-semibold text-rose-600 dark:text-rose-400 flex items-center gap-1 mb-1.5">
                      <XCircle className="h-3.5 w-3.5" />
                      Missing Skills ({rec.missing_skills.length})
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {rec.missing_skills.length > 0 ? (
                        rec.missing_skills.map((s) => (
                          <span
                            key={s}
                            className="rounded-md bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 px-2 py-0.5 text-xs font-medium text-rose-700 dark:text-rose-300"
                          >
                            {s}
                          </span>
                        ))
                      ) : (
                        <span className="text-xs text-emerald-500 font-medium">All required skills matched!</span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="mt-5 pt-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-xs">
                  <span className="text-slate-500 dark:text-slate-400">
                    {job.experience_level}
                  </span>
                  <Link
                    to={`/skill-gap?jobId=${job.id}`}
                    className="inline-flex items-center gap-1.5 font-bold text-indigo-600 dark:text-indigo-400 hover:underline"
                  >
                    <Target className="h-3.5 w-3.5" />
                    <span>Analyze Skill Gap &amp; Learn</span>
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {filteredFallback.map((job) => (
            <div
              key={job.id}
              className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-3"
            >
              <div className="flex items-center gap-2">
                <span className="rounded-md bg-indigo-50 dark:bg-indigo-950/70 px-2.5 py-0.5 text-[11px] font-bold text-indigo-600 dark:text-indigo-300">
                  {job.category}
                </span>
                <span className="rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-semibold uppercase text-slate-500">
                  Sample Data
                </span>
              </div>
              <h2 className="text-lg font-bold">{job.title}</h2>
              <p className="text-xs text-slate-500">{job.company_name} &bull; {job.location}</p>
              <p className="text-sm text-slate-600 dark:text-slate-300">{job.description}</p>
              <div className="flex flex-wrap gap-1.5">
                {job.required_skills.map((s) => (
                  <span key={s} className="rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-xs">
                    {s}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
