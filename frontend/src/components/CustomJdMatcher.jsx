import React, { useState } from 'react';
import { CheckCircle2, ClipboardCheck, Sparkles, XCircle } from 'lucide-react';
import { jobsAPI } from '../services/api';
import { useToast } from '../context/ToastContext';

export default function CustomJdMatcher({ analysisId = null }) {
  const { showToast } = useToast();
  const [jdText, setJdText] = useState('');
  const [matching, setMatching] = useState(false);
  const [result, setResult] = useState(null);

  const handleMatch = async (e) => {
    e.preventDefault();
    if (jdText.trim().length < 15) {
      showToast('Please paste a Job Description (at least 15 characters).', 'error');
      return;
    }
    setMatching(true);
    try {
      const payload = { jd_text: jdText.trim() };
      if (analysisId) payload.analysis_id = analysisId;
      const res = await jobsAPI.customJdMatch(payload);
      setResult(res.data);
      showToast('Custom JD analysis complete!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setMatching(false);
    }
  };

  return (
    <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-bold flex items-center gap-2">
            <ClipboardCheck className="h-5 w-5 text-indigo-500" />
            Paste Custom JD — Live Job Description Matcher
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Paste any real job description to compute TF-IDF similarity, matched keywords, and missing critical keywords against your resume.
          </p>
        </div>
        {result && (
          <div className="rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-3.5 py-1.5 text-white text-center shrink-0">
            <span className="text-lg font-extrabold">{result.custom_jd_match_score}%</span>
            <span className="ml-1.5 text-[11px] uppercase tracking-wider opacity-90">JD Match</span>
          </div>
        )}
      </div>

      <form onSubmit={handleMatch} className="space-y-3">
        <textarea
          rows={4}
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
          placeholder="Paste any Job Description here (e.g., 'Looking for a Data Analyst with Python, SQL, Power BI, Excel, Statistics, and Tableau experience to build KPI dashboards...')"
          className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-4 py-3 text-sm focus:border-indigo-500 focus:outline-none"
        />
        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() =>
              setJdText(
                'We are hiring a Junior Data Analyst skilled in Python, SQL, Excel, Power BI, Statistics, and Data Visualization. Responsibilities include cleaning datasets, building interactive KPI dashboards, writing complex SQL queries, and collaborating with business teams.'
              )
            }
            className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
          >
            Load Sample JD Text
          </button>
          <button
            type="submit"
            disabled={matching}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:opacity-95 disabled:opacity-60 transition"
          >
            <Sparkles className="h-4 w-4" />
            <span>{matching ? 'Analyzing Custom JD...' : 'Match Custom JD'}</span>
          </button>
        </div>
      </form>

      {result && (
        <div className="space-y-4 pt-4 border-t border-slate-200 dark:border-slate-800">
          <div className="flex flex-wrap items-center gap-3 text-xs text-slate-600 dark:text-slate-300">
            <span className="rounded-lg bg-slate-100 dark:bg-slate-800 px-2.5 py-1 font-semibold">
              TF-IDF Similarity: {result.tfidf_similarity}%
            </span>
            <span className="rounded-lg bg-slate-100 dark:bg-slate-800 px-2.5 py-1 font-semibold">
              Skill Match: {result.skill_match_ratio}%
            </span>
            <span className="rounded-lg bg-slate-100 dark:bg-slate-800 px-2.5 py-1 font-semibold">
              Keyword Match: {result.keyword_match_ratio}%
            </span>
            <span className="text-indigo-600 dark:text-indigo-400 font-medium">{result.verdict}</span>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-xl border border-emerald-200 dark:border-emerald-800/70 bg-emerald-50/50 dark:bg-emerald-950/20 p-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-300 flex items-center gap-1.5 mb-2.5">
                <CheckCircle2 className="h-4 w-4" />
                Matched Keywords ({result.matched_keywords.length})
              </h3>
              <div className="flex flex-wrap gap-1.5">
                {result.matched_keywords.length > 0 ? (
                  result.matched_keywords.map((kw) => (
                    <span
                      key={kw}
                      className="rounded-lg bg-white dark:bg-slate-900 border border-emerald-300 dark:border-emerald-700 px-2.5 py-1 text-xs font-semibold text-emerald-700 dark:text-emerald-300"
                    >
                      {kw}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-slate-500">No overlapping keywords found.</span>
                )}
              </div>
            </div>

            <div className="rounded-xl border border-rose-200 dark:border-rose-800/70 bg-rose-50/50 dark:bg-rose-950/20 p-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-rose-700 dark:text-rose-300 flex items-center gap-1.5 mb-2.5">
                <XCircle className="h-4 w-4" />
                Missing Critical Keywords ({result.missing_critical_keywords.length})
              </h3>
              <div className="flex flex-wrap gap-1.5">
                {result.missing_critical_keywords.length > 0 ? (
                  result.missing_critical_keywords.map((kw) => (
                    <span
                      key={kw}
                      className="rounded-lg bg-white dark:bg-slate-900 border border-rose-300 dark:border-rose-700 px-2.5 py-1 text-xs font-semibold text-rose-700 dark:text-rose-300"
                    >
                      {kw}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-emerald-600 font-semibold">
                    All critical JD keywords matched!
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
