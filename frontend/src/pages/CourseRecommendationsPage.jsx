import React, { useEffect, useState } from 'react';
import {
  Award,
  BookOpen,
  Clock,
  Database,
  ExternalLink,
  Plus,
  Search,
  Sparkles,
  Star,
  Users,
  X,
} from 'lucide-react';
import { coursesAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';

export default function CourseRecommendationsPage() {
  const { showToast } = useToast();
  const [loading, setLoading] = useState(true);
  const [recs, setRecs] = useState([]);
  const [levels, setLevels] = useState([]);
  const [missingSkills, setMissingSkills] = useState([]);
  const [customSkills, setCustomSkills] = useState([]);
  const [skillInput, setSkillInput] = useState('');
  const [targetRole, setTargetRole] = useState('');
  const [selectedLevel, setSelectedLevel] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [totalCatalog, setTotalCatalog] = useState(0);
  const [usingCustom, setUsingCustom] = useState(false);

  const loadRecommendations = async (opts = {}) => {
    setLoading(true);
    try {
      const payload = {
        level: opts.level !== undefined ? opts.level : selectedLevel,
        search: opts.search !== undefined ? opts.search : searchQuery,
        target_role: opts.targetRole !== undefined ? opts.targetRole : targetRole,
      };
      if (opts.useCustom ?? usingCustom) {
        payload.missing_skills = opts.skills ?? customSkills;
      }
      const res = await coursesAPI.recommendCustom(payload);
      setRecs(res.data.recommendations || []);
      setLevels(res.data.levels || []);
      setTotalCatalog(res.data.total_catalog || 0);
      if (!(opts.useCustom ?? usingCustom)) {
        const ms = res.data.missing_skills_used || [];
        setMissingSkills(ms);
        setCustomSkills(ms);
        setTargetRole(res.data.target_role || '');
      }
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRecommendations({ useCustom: false });
  }, []);

  const handleAddSkill = (e) => {
    e.preventDefault();
    const trimmed = skillInput.trim();
    if (!trimmed) return;
    if (!customSkills.some((s) => s.toLowerCase() === trimmed.toLowerCase())) {
      const updated = [...customSkills, trimmed];
      setCustomSkills(updated);
      setUsingCustom(true);
      loadRecommendations({ useCustom: true, skills: updated });
    }
    setSkillInput('');
  };

  const handleRemoveSkill = (skill) => {
    const updated = customSkills.filter((s) => s !== skill);
    setCustomSkills(updated);
    setUsingCustom(true);
    loadRecommendations({ useCustom: true, skills: updated });
  };

  const handleFilterChange = (newLevel, newSearch = searchQuery) => {
    setSelectedLevel(newLevel);
    setSearchQuery(newSearch);
    loadRecommendations({ level: newLevel, search: newSearch });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">Coursera Course Recommendations</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Personalized courses from your Coursera dataset ({totalCatalog} verified programs) matched to
            missing resume skills, target job role, and career interests.
          </p>
        </div>
      </div>

      {/* Dataset Transparency Notice */}
      <div className="flex items-start gap-3 rounded-2xl border border-indigo-200 dark:border-indigo-800/70 bg-indigo-50/70 dark:bg-indigo-950/30 p-4 text-sm text-indigo-950 dark:text-indigo-200">
        <Database className="h-5 w-5 text-indigo-600 dark:text-indigo-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold">Integrated Coursera Dataset: </span>
          All course titles, skills covered, levels, ratings, and URLs are loaded directly from{' '}
          <code className="text-xs font-semibold">coursera_course_dataset_v2_no_null.csv</code> and{' '}
          <code className="text-xs font-semibold">coursera_course_dataset_v3.csv</code>. Fields absent
          from a row are never fabricated.
        </div>
      </div>

      {/* Controls & Missing Skills Filter */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
        <div className="grid gap-4 md:grid-cols-3">
          <div className="md:col-span-2">
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Search Coursera Catalog
            </label>
            <div className="relative">
              <Search className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleFilterChange(selectedLevel, searchQuery)}
                placeholder="Search by course title, Python, Power BI, SQL, Google, IBM..."
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 pl-10 pr-24 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
              />
              <button
                type="button"
                onClick={() => handleFilterChange(selectedLevel, searchQuery)}
                className="absolute right-1.5 top-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 px-3 py-1.5 text-xs font-semibold text-white transition"
              >
                Apply
              </button>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Course Level
            </label>
            <select
              value={selectedLevel}
              onChange={(e) => handleFilterChange(e.target.value, searchQuery)}
              className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:outline-none"
            >
              <option value="All">All Levels</option>
              {levels.map((lvl) => (
                <option key={lvl} value={lvl}>
                  {lvl}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Missing / Target Skills Chips */}
        <div className="border-t border-slate-200 dark:border-slate-800 pt-4 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Targeting Missing Skills ({customSkills.length}) {targetRole ? `• Role: ${targetRole}` : ''}
            </span>
            {usingCustom && (
              <button
                type="button"
                onClick={() => {
                  setUsingCustom(false);
                  setCustomSkills(missingSkills);
                  loadRecommendations({ useCustom: false });
                }}
                className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
              >
                Reset to Resume Missing Skills
              </button>
            )}
          </div>

          <div className="flex flex-wrap gap-2">
            {customSkills.map((skill) => (
              <span
                key={skill}
                className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:text-indigo-300"
              >
                {skill}
                <button
                  type="button"
                  onClick={() => handleRemoveSkill(skill)}
                  className="hover:text-rose-500"
                  aria-label={`Remove ${skill}`}
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </span>
            ))}
            {customSkills.length === 0 && (
              <span className="text-xs text-slate-400">
                Add skills below (e.g. Power BI, Statistics, Docker) to personalize recommendations.
              </span>
            )}
          </div>

          <form onSubmit={handleAddSkill} className="flex gap-2 max-w-md">
            <input
              type="text"
              value={skillInput}
              onChange={(e) => setSkillInput(e.target.value)}
              placeholder="Add skill to learn (e.g. Power BI, SQL, TensorFlow)..."
              className="flex-1 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            />
            <button
              type="submit"
              className="inline-flex items-center gap-1 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-4 py-2 text-sm font-semibold text-white transition"
            >
              <Plus className="h-4 w-4" />
              <span>Add</span>
            </button>
          </form>
        </div>
      </div>

      {/* Recommendations Grid */}
      {loading ? (
        <LoadingSpinner label="Matching Coursera courses to your skill gaps..." size="lg" />
      ) : recs.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-12 text-center">
          <BookOpen className="mx-auto h-10 w-10 text-slate-400" />
          <h2 className="mt-3 text-lg font-bold">No Matching Courses Found</h2>
          <p className="mt-1 text-sm text-slate-500">
            Try clearing the level filter or broadening your search terms.
          </p>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {recs.map((item) => {
            const c = item.course;
            return (
              <div
                key={c.id}
                className="flex flex-col justify-between rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm hover:shadow-md transition"
              >
                <div className="space-y-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex flex-wrap gap-1.5">
                      {c.level && (
                        <span className="rounded-md bg-indigo-50 dark:bg-indigo-950/70 px-2.5 py-0.5 text-[11px] font-bold text-indigo-600 dark:text-indigo-300">
                          {c.level}
                        </span>
                      )}
                      {c.course_type && (
                        <span className="rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-slate-600 dark:text-slate-300">
                          {c.course_type}
                        </span>
                      )}
                    </div>
                    <span className="rounded-lg bg-gradient-to-r from-indigo-600 to-violet-600 px-2.5 py-1 text-xs font-extrabold text-white shrink-0">
                      {item.match_score}% Fit
                    </span>
                  </div>

                  <div>
                    <h2 className="text-base font-bold leading-snug">{c.title}</h2>
                    <p className="mt-1 text-xs font-semibold text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                      <Award className="h-3.5 w-3.5 text-indigo-500" />
                      {c.organization}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
                    {c.rating !== null && c.rating !== undefined && (
                      <span className="inline-flex items-center gap-1 font-semibold text-amber-600 dark:text-amber-400">
                        <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                        {c.rating} {c.review_count ? `(${c.review_count})` : ''}
                      </span>
                    )}
                    {c.duration && (
                      <span className="inline-flex items-center gap-1">
                        <Clock className="h-3.5 w-3.5" />
                        {c.duration}
                      </span>
                    )}
                    {c.students_enrolled && (
                      <span className="inline-flex items-center gap-1">
                        <Users className="h-3.5 w-3.5" />
                        {c.students_enrolled}
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed line-clamp-4">
                    {c.description || 'Course description not provided in source CSV; review covered skills below.'}
                  </p>

                  {item.matched_missing_skills?.length > 0 && (
                    <div className="rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-800/70 p-2.5 text-xs text-emerald-800 dark:text-emerald-300 flex items-start gap-2">
                      <Sparkles className="h-3.5 w-3.5 shrink-0 mt-0.5 text-emerald-600" />
                      <span>{item.reason}</span>
                    </div>
                  )}

                  <div>
                    <span className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                      Skills Covered
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {(c.skills_covered || []).slice(0, 6).map((sk) => (
                        <span
                          key={sk}
                          className="rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-slate-700 dark:text-slate-300"
                        >
                          {sk}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="mt-5 pt-3 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-xs">
                  <span className="text-slate-400">Coursera Dataset</span>
                  {c.course_url ? (
                    <a
                      href={c.course_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 font-bold text-indigo-600 dark:text-indigo-400 hover:underline"
                    >
                      <span>Open Course</span>
                      <ExternalLink className="h-3.5 w-3.5" />
                    </a>
                  ) : (
                    <span className="text-slate-400 italic">URL not in dataset</span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
