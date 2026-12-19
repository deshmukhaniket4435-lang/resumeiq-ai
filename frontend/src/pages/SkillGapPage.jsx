import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Award,
  BookOpen,
  CheckCircle2,
  ExternalLink,
  Lightbulb,
  Plus,
  Star,
  Target,
  X,
  XCircle,
} from 'lucide-react';
import { jobsAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';
import ProgressBar from '../components/ProgressBar';

export default function SkillGapPage() {
  const [searchParams] = useSearchParams();
  const initialJobId = searchParams.get('jobId');
  const parsedInitialJobId = initialJobId && /^\d+$/.test(initialJobId) ? Number(initialJobId) : '';
  const { showToast } = useToast();

  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState(parsedInitialJobId);
  const [mode, setMode] = useState('resume'); // 'resume' or 'custom'
  const [customSkills, setCustomSkills] = useState(['Python', 'Excel', 'SQL', 'HTML']);
  const [skillInput, setSkillInput] = useState('');
  const [gapResult, setGapResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    jobsAPI
      .list()
      .then((res) => {
        const list = res.data.jobs || [];
        setJobs(list);
        if (!parsedInitialJobId && list.length > 0) {
          setSelectedJobId(list[0].id);
        }
      })
      .catch((err) => showToast(err.message, 'error'))
      .finally(() => setLoading(false));
  }, [parsedInitialJobId, showToast]);

  const runComparison = async (jobIdToRun = selectedJobId, currentMode = mode, skillsArr = customSkills) => {
    if (!jobIdToRun) return;
    setAnalyzing(true);
    try {
      const payload =
        currentMode === 'custom'
          ? { job_id: Number(jobIdToRun), skills: skillsArr }
          : { job_id: Number(jobIdToRun) };
      const res = await jobsAPI.skillGap(payload);
      setGapResult(res.data);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setAnalyzing(false);
    }
  };

  useEffect(() => {
    if (selectedJobId) {
      runComparison(selectedJobId, mode, customSkills);
    }
  }, [selectedJobId, mode]);

  const addCustomSkill = (e) => {
    e.preventDefault();
    const trimmed = skillInput.trim();
    if (!trimmed) return;
    if (!customSkills.some((s) => s.toLowerCase() === trimmed.toLowerCase())) {
      const updated = [...customSkills, trimmed];
      setCustomSkills(updated);
      if (mode === 'custom') runComparison(selectedJobId, 'custom', updated);
    }
    setSkillInput('');
  };

  const removeCustomSkill = (skill) => {
    const updated = customSkills.filter((s) => s !== skill);
    setCustomSkills(updated);
    if (mode === 'custom') runComparison(selectedJobId, 'custom', updated);
  };

  if (loading) return <LoadingSpinner label="Loading target jobs and skills catalog..." size="lg" />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight">Skill Gap Analysis &amp; Learning Roadmap</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Compare your resume skills (or test custom skills) against any target job role to uncover
          missing requirements and study guides.
        </p>
      </div>

      {/* Controls Card */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Target Job Role (Sample Dataset)
            </label>
            <select
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(Number(e.target.value))}
              className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:outline-none"
            >
              {jobs.map((job) => (
                <option key={job.id} value={job.id}>
                  [{job.category}] {job.title} — {job.company_name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Candidate Skill Source
            </label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setMode('resume')}
                className={`rounded-xl px-3.5 py-2.5 text-sm font-semibold border transition ${
                  mode === 'resume'
                    ? 'border-indigo-600 bg-indigo-600 text-white'
                    : 'border-slate-300 dark:border-slate-700 text-slate-600 dark:text-slate-300'
                }`}
              >
                Latest Analyzed Resume
              </button>
              <button
                type="button"
                onClick={() => setMode('custom')}
                className={`rounded-xl px-3.5 py-2.5 text-sm font-semibold border transition ${
                  mode === 'custom'
                    ? 'border-indigo-600 bg-indigo-600 text-white'
                    : 'border-slate-300 dark:border-slate-700 text-slate-600 dark:text-slate-300'
                }`}
              >
                Custom Skill Simulator
              </button>
            </div>
          </div>
        </div>

        {mode === 'custom' && (
          <div className="border-t border-slate-200 dark:border-slate-800 pt-4 space-y-3">
            <form onSubmit={addCustomSkill} className="flex gap-2 max-w-md">
              <input
                type="text"
                value={skillInput}
                onChange={(e) => setSkillInput(e.target.value)}
                placeholder="Add a skill (e.g. Power BI, React)..."
                className="flex-1 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
              />
              <button
                type="submit"
                className="inline-flex items-center gap-1 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
              >
                <Plus className="h-4 w-4" /> Add
              </button>
            </form>
            <div className="flex flex-wrap gap-2">
              {customSkills.map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 px-3 py-1 text-xs font-semibold text-indigo-700 dark:text-indigo-300"
                >
                  {skill}
                  <button type="button" onClick={() => removeCustomSkill(skill)}>
                    <X className="h-3.5 w-3.5" />
                  </button>
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Gap Analysis Output */}
      {analyzing ? (
        <LoadingSpinner label="Comparing skill requirements..." />
      ) : gapResult ? (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <span className="inline-block rounded-md bg-indigo-50 dark:bg-indigo-950 px-2.5 py-0.5 text-xs font-bold text-indigo-600 dark:text-indigo-300">
                  {gapResult.job.category} &bull; {gapResult.source}
                </span>
                <h2 className="mt-1.5 text-xl font-bold">{gapResult.job.title}</h2>
                <p className="text-xs text-slate-500">{gapResult.job.company_name}</p>
              </div>
              <div className="text-left sm:text-right">
                <span className="text-3xl font-extrabold text-indigo-600 dark:text-indigo-400">
                  {gapResult.match_percentage}%
                </span>
                <span className="block text-xs text-slate-400">Skill Readiness</span>
              </div>
            </div>

            <ProgressBar
              label="Required Skills Coverage"
              value={gapResult.match_percentage}
              hint={`(${gapResult.matched_skills.length} of ${gapResult.required_skills.length} matched)`}
            />

            <div className="grid gap-5 md:grid-cols-2 pt-2">
              <div className="rounded-xl border border-emerald-200 dark:border-emerald-800/70 bg-emerald-50/50 dark:bg-emerald-950/20 p-4">
                <h3 className="text-sm font-bold text-emerald-700 dark:text-emerald-300 flex items-center gap-2 mb-3">
                  <CheckCircle2 className="h-4.5 w-4.5" />
                  Matched Skills ({gapResult.matched_skills.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {gapResult.matched_skills.length > 0 ? (
                    gapResult.matched_skills.map((s) => (
                      <span
                        key={s}
                        className="rounded-lg bg-white dark:bg-slate-900 border border-emerald-300 dark:border-emerald-700 px-2.5 py-1 text-xs font-semibold text-emerald-700 dark:text-emerald-300"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">
                      No matching skills found yet for this role.
                    </span>
                  )}
                </div>
              </div>

              <div className="rounded-xl border border-rose-200 dark:border-rose-800/70 bg-rose-50/50 dark:bg-rose-950/20 p-4">
                <h3 className="text-sm font-bold text-rose-700 dark:text-rose-300 flex items-center gap-2 mb-3">
                  <XCircle className="h-4.5 w-4.5" />
                  Missing Skills ({gapResult.missing_skills.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {gapResult.missing_skills.length > 0 ? (
                    gapResult.missing_skills.map((s) => (
                      <span
                        key={s}
                        className="rounded-lg bg-white dark:bg-slate-900 border border-rose-300 dark:border-rose-700 px-2.5 py-1 text-xs font-semibold text-rose-700 dark:text-rose-300"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-emerald-600 font-semibold">
                      Zero skill gaps — you meet all listed requirements!
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Learning Recommendations */}
          {gapResult.learning_recommendations.length > 0 && (
            <div className="space-y-4">
              <h2 className="text-lg font-bold flex items-center gap-2">
                <BookOpen className="h-5 w-5 text-indigo-500" />
                Personalized Learning Recommendations
              </h2>

              <div className="grid gap-4 md:grid-cols-2">
                {gapResult.learning_recommendations.map((rec) => (
                  <div
                    key={rec.skill}
                    className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm space-y-3"
                  >
                    <div className="flex items-center justify-between">
                      <h3 className="text-base font-bold">{rec.skill}</h3>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                          rec.priority.startsWith('High')
                            ? 'bg-rose-50 dark:bg-rose-950/50 text-rose-600 dark:text-rose-300'
                            : 'bg-amber-50 dark:bg-amber-950/50 text-amber-600 dark:text-amber-300'
                        }`}
                      >
                        {rec.priority}
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 dark:text-slate-300">{rec.description}</p>

                    <div className="space-y-1.5">
                      <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                        Recommended Resources
                      </span>
                      {rec.resources.map((res, idx) => (
                        <a
                          key={idx}
                          href={res.url}
                          target="_blank"
                          rel="noreferrer"
                          className="flex items-center justify-between rounded-xl bg-slate-50 dark:bg-slate-800/70 px-3 py-2 text-xs font-medium hover:bg-indigo-50 dark:hover:bg-indigo-950/40 transition"
                        >
                          <span>
                            {res.title}{' '}
                            <span className="text-slate-400">({res.platform})</span>
                          </span>
                          <ExternalLink className="h-3.5 w-3.5 text-indigo-500 shrink-0" />
                        </a>
                      ))}
                    </div>

                    <div className="flex items-start gap-2 rounded-xl bg-amber-50/60 dark:bg-amber-950/20 p-3 text-xs text-amber-900 dark:text-amber-200">
                      <Lightbulb className="h-4 w-4 text-amber-500 shrink-0 mt-0.5" />
                      <span>{rec.practice_tip}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Coursera Dataset Course Recommendations */}
          {gapResult.coursera_courses?.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-bold flex items-center gap-2">
                  <Award className="h-5 w-5 text-violet-500" />
                  Recommended Coursera Courses for Missing Skills
                </h2>
                <span className="text-xs text-slate-400">From local Coursera CSV dataset</span>
              </div>
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {gapResult.coursera_courses.map((item) => {
                  const c = item.course;
                  return (
                    <div
                      key={c.id}
                      className="flex flex-col justify-between rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm space-y-3"
                    >
                      <div className="space-y-2">
                        <div className="flex items-center justify-between gap-2">
                          <span className="rounded-md bg-indigo-50 dark:bg-indigo-950/70 px-2 py-0.5 text-[10px] font-bold text-indigo-600 dark:text-indigo-300">
                            {c.level || 'Course'}
                          </span>
                          {c.rating && (
                            <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-600 dark:text-amber-400">
                              <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                              {c.rating}
                            </span>
                          )}
                        </div>
                        <h3 className="text-sm font-bold leading-snug">{c.title}</h3>
                        <p className="text-xs text-slate-500">{c.organization}</p>
                        <p className="text-xs text-emerald-700 dark:text-emerald-300">{item.reason}</p>
                        <div className="flex flex-wrap gap-1 pt-1">
                          {(c.skills_covered || []).slice(0, 5).map((sk) => (
                            <span
                              key={sk}
                              className="rounded bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 text-[10px] font-medium text-slate-600 dark:text-slate-300"
                            >
                              {sk}
                            </span>
                          ))}
                        </div>
                      </div>
                      {c.course_url && (
                        <a
                          href={c.course_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-xs font-bold text-indigo-600 dark:text-indigo-400 hover:underline pt-2 border-t border-slate-100 dark:border-slate-800"
                        >
                          <span>Open Coursera Course</span>
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
}
