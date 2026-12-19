import React, { useEffect, useState } from 'react';
import {
  Award,
  BarChart3,
  Briefcase,
  Calculator,
  Database,
  GraduationCap,
  IndianRupee,
  Sparkles,
  TrendingUp,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { placementAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';

const PIE_COLORS = ['#10b981', '#f43f5e'];

const TARGET_ROLES = [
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

export default function PlacementAnalyticsPage() {
  const { showToast } = useToast();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [branch, setBranch] = useState('All');
  const [collegeTier, setCollegeTier] = useState('All');
  const [companyType, setCompanyType] = useState('All');

  // Expected Salary Predictor state
  const [predForm, setPredForm] = useState({
    cgpa: 7.8,
    technical_skills_count: 6,
    projects_count: 2,
    internships_count: 1,
    target_role: 'Data Analyst',
  });
  const [autoFilledFrom, setAutoFilledFrom] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [predicting, setPredicting] = useState(false);

  const runSalaryPrediction = async (formValues) => {
    setPredicting(true);
    try {
      const pRes = await placementAPI.predictSalary(formValues);
      setPrediction(pRes.data);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setPredicting(false);
    }
  };

  const fetchAnalytics = async (b = branch, t = collegeTier, c = companyType, initPredictor = false) => {
    setLoading(true);
    try {
      const res = await placementAPI.analytics({
        branch: b,
        college_tier: t,
        company_type: c,
      });
      setData(res.data);
      if (initPredictor && res.data?.predictor_defaults) {
        const defs = res.data.predictor_defaults;
        const nextForm = {
          cgpa: defs.cgpa,
          technical_skills_count: defs.technical_skills_count,
          projects_count: defs.projects_count,
          internships_count: defs.internships_count,
          target_role: defs.target_role || 'Data Analyst',
        };
        setPredForm(nextForm);
        setAutoFilledFrom(defs.auto_filled_from_resume || null);
        runSalaryPrediction(nextForm);
      }
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics('All', 'All', 'All', true);
  }, []);

  const handleFilter = (nextBranch, nextTier, nextComp) => {
    setBranch(nextBranch);
    setCollegeTier(nextTier);
    setCompanyType(nextComp);
    fetchAnalytics(nextBranch, nextTier, nextComp);
  };

  if (loading && !data) {
    return <LoadingSpinner label="Analyzing 9,000 student placement records..." size="lg" />;
  }

  const summary = data?.summary || {};
  const filters = data?.filters || { branches: [], college_tiers: [], company_types: [] };
  const placementPieData = [
    { name: 'Placed', value: summary.placed_count || 0 },
    { name: 'Not Placed', value: summary.unplaced_count || 0 },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">Student Placement &amp; Salary Analytics</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Standalone historical dataset insights exploring placement rates, salary distributions,
            and technical skill impact across {data?.total_dataset_rows?.toLocaleString() || 9000} student records.
          </p>
        </div>
      </div>

      {/* Clear Separation Notice */}
      <div className="flex items-start gap-3 rounded-2xl border border-violet-200 dark:border-violet-800/70 bg-violet-50/70 dark:bg-violet-950/30 p-4 text-sm text-violet-950 dark:text-violet-200">
        <Database className="h-5 w-5 text-violet-600 dark:text-violet-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold">Dedicated Analytics Module: </span>
          Powered by <code className="text-xs font-semibold">student_placement_salary_elite_v2.csv</code>.
          This macro placement analytics module is separate from your individual resume analysis and job
          matching scores.
        </div>
      </div>

      {/* Interactive Expected Salary Estimator (₹ LPA) */}
      <div className="rounded-2xl border border-indigo-200 dark:border-indigo-800/70 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold flex items-center gap-2">
              <Calculator className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              Expected Salary Estimator (₹ LPA)
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Trained on <code className="text-[11px]">student_placement_salary_elite_v2.csv</code> using Scikit-learn RandomForestRegressor.
              {autoFilledFrom && (
                <span className="ml-1 font-semibold text-indigo-600 dark:text-indigo-400">
                  Auto-filled from &ldquo;{autoFilledFrom}&rdquo;
                </span>
              )}
            </p>
          </div>
          {prediction && (
            <div className="rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2 text-white shadow-sm shrink-0">
              <span className="block text-[10px] uppercase tracking-wider opacity-85">
                Estimated Package Range
              </span>
              <span className="text-lg font-extrabold">
                ₹{prediction.range_low_lpa} – ₹{prediction.range_high_lpa} LPA
              </span>
            </div>
          )}
        </div>

        <div className="grid gap-6 lg:grid-cols-2 items-center">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              runSalaryPrediction(predForm);
            }}
            className="space-y-4"
          >
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1">
                  CGPA ({predForm.cgpa})
                </label>
                <input
                  type="range"
                  min="5.0"
                  max="10.0"
                  step="0.1"
                  value={predForm.cgpa}
                  onChange={(e) => setPredForm({ ...predForm, cgpa: Number(e.target.value) })}
                  className="w-full accent-indigo-600"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1">
                  Technical Skills Count ({predForm.technical_skills_count})
                </label>
                <input
                  type="range"
                  min="1"
                  max="20"
                  step="1"
                  value={predForm.technical_skills_count}
                  onChange={(e) =>
                    setPredForm({ ...predForm, technical_skills_count: Number(e.target.value) })
                  }
                  className="w-full accent-indigo-600"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1">
                  Projects Completed ({predForm.projects_count})
                </label>
                <input
                  type="number"
                  min="0"
                  max="10"
                  value={predForm.projects_count}
                  onChange={(e) =>
                    setPredForm({ ...predForm, projects_count: Number(e.target.value) })
                  }
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1">
                  Internships ({predForm.internships_count})
                </label>
                <input
                  type="number"
                  min="0"
                  max="5"
                  value={predForm.internships_count}
                  onChange={(e) =>
                    setPredForm({ ...predForm, internships_count: Number(e.target.value) })
                  }
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>
            </div>

            <div className="flex flex-col sm:flex-row gap-3 items-end">
              <div className="flex-1 w-full">
                <label className="block text-xs font-semibold text-slate-500 mb-1">Target Role</label>
                <select
                  value={predForm.target_role}
                  onChange={(e) => setPredForm({ ...predForm, target_role: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2 text-sm font-medium"
                >
                  {TARGET_ROLES.map((r) => (
                    <option key={r} value={r}>
                      {r}
                    </option>
                  ))}
                </select>
              </div>
              <button
                type="submit"
                disabled={predicting}
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-5 py-2.5 text-sm font-semibold text-white transition shrink-0 w-full sm:w-auto"
              >
                <Sparkles className="h-4 w-4" />
                <span>{predicting ? 'Estimating...' : 'Estimate Salary'}</span>
              </button>
            </div>

            {prediction && (
              <div className="flex flex-wrap gap-3 text-xs text-slate-600 dark:text-slate-300">
                <span className="rounded-lg bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 px-2.5 py-1 font-semibold text-emerald-700 dark:text-emerald-300">
                  Point Estimate: ₹{prediction.predicted_lpa} LPA
                </span>
                <span className="rounded-lg bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200 dark:border-indigo-800 px-2.5 py-1 font-semibold text-indigo-700 dark:text-indigo-300">
                  Cohort Placement Rate: {prediction.placement_probability_pct}%
                </span>
              </div>
            )}
          </form>

          <div className="h-56 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 p-3">
            {prediction ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={prediction.benchmarks || []}>
                  <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                  <XAxis dataKey="label" tick={{ fontSize: 10 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="salary_lpa" name="Salary (₹ LPA)" fill="#6366f1" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">
                Adjust inputs and click Estimate Salary to compare against dataset benchmarks.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Academic Branch
            </label>
            <select
              value={branch}
              onChange={(e) => handleFilter(e.target.value, collegeTier, companyType)}
              className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:outline-none"
            >
              <option value="All">All Branches</option>
              {filters.branches.map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              College Tier
            </label>
            <select
              value={collegeTier}
              onChange={(e) => handleFilter(branch, e.target.value, companyType)}
              className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:outline-none"
            >
              <option value="All">All College Tiers</option>
              {filters.college_tiers.map((t) => (
                <option key={t} value={String(t)}>
                  Tier {t}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Company Type (Placed)
            </label>
            <select
              value={companyType}
              onChange={(e) => handleFilter(branch, collegeTier, e.target.value)}
              className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:outline-none"
            >
              <option value="All">All Records (Placed &amp; Unplaced)</option>
              {filters.company_types.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* KPI Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
            <span>Placement Rate</span>
            <TrendingUp className="h-4.5 w-4.5 text-emerald-500" />
          </div>
          <div className="mt-2 text-3xl font-extrabold text-emerald-600 dark:text-emerald-400">
            {summary.placement_rate}%
          </div>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            {summary.placed_count?.toLocaleString()} placed / {summary.total_students?.toLocaleString()} students
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
            <span>Average Salary (Placed)</span>
            <IndianRupee className="h-4.5 w-4.5 text-indigo-500" />
          </div>
          <div className="mt-2 text-3xl font-extrabold">{summary.avg_salary_lpa} LPA</div>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Median: {summary.median_salary_lpa} LPA &bull; Max: {summary.max_salary_lpa} LPA
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
            <span>Avg CGPA (Placed)</span>
            <GraduationCap className="h-4.5 w-4.5 text-violet-500" />
          </div>
          <div className="mt-2 text-3xl font-extrabold">{summary.avg_cgpa_placed}</div>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Unplaced Avg CGPA: {summary.avg_cgpa_unplaced}
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400">
            <span>Avg Resume Score (Dataset)</span>
            <Award className="h-4.5 w-4.5 text-amber-500" />
          </div>
          <div className="mt-2 text-3xl font-extrabold">{summary.avg_resume_score_placed}</div>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Unplaced Avg: {summary.avg_resume_score_unplaced}
          </p>
        </div>
      </div>

      {/* Row 1: Placement Split & Salary Distribution */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Placement Outcome Breakdown</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Placed vs. unplaced student counts in filtered cohort
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={placementPieData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={85}
                  paddingAngle={4}
                >
                  {placementPieData.map((entry, idx) => (
                    <Cell key={entry.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Salary Distribution (Placed Students, LPA)</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Frequency distribution across compensation bands
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.salary_distribution || []}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                <XAxis dataKey="range" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="students" name="Placed Students" fill="#6366f1" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Row 2: Skills vs Salary & Skill Count Impact */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Technical Skills vs. Average Salary (LPA)</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Comparing average placed package with vs. without each skill
          </p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.skills_vs_salary || []}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                <XAxis dataKey="skill" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="with_skill_avg_salary" name="With Skill (LPA)" fill="#10b981" radius={[6, 6, 0, 0]} />
                <Bar dataKey="without_skill_avg_salary" name="Without Skill (LPA)" fill="#94a3b8" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Skill Count (0–4) vs. Placement Rate &amp; Salary</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Higher combined skill breadth correlates with stronger placement outcomes
          </p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data?.skill_count_vs_salary || []}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                <XAxis dataKey="skill_score" tick={{ fontSize: 12 }} />
                <YAxis yAxisId="left" tick={{ fontSize: 12 }} domain={[0, 100]} />
                <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Line
                  yAxisId="left"
                  type="monotone"
                  dataKey="placement_rate"
                  name="Placement Rate (%)"
                  stroke="#8b5cf6"
                  strokeWidth={3}
                />
                <Line
                  yAxisId="right"
                  type="monotone"
                  dataKey="avg_salary_lpa"
                  name="Avg Salary (LPA)"
                  stroke="#10b981"
                  strokeWidth={3}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Row 3: Branch Placement & Job Role / Company Type Salaries */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Placement Rate &amp; Salary by Branch</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Academic branch comparison across dataset records
          </p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.placement_by_branch || []}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                <XAxis dataKey="branch" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="placement_rate" name="Placement Rate (%)" fill="#6366f1" radius={[6, 6, 0, 0]} />
                <Bar dataKey="avg_salary_lpa" name="Avg Salary (LPA)" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Average Salary by Job Role &amp; Company Type</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Compensation comparison for placed graduates
          </p>
          <div className="space-y-4">
            <div className="h-40">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.salary_by_role || []} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis dataKey="job_role" type="category" width={120} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="avg_salary_lpa" name="Avg Salary (LPA)" fill="#0ea5e9" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2 border-t border-slate-200 dark:border-slate-800">
              {(data?.salary_by_company_type || []).map((c) => (
                <div key={c.company_type} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-3">
                  <div className="text-[11px] font-semibold text-slate-400 flex items-center gap-1">
                    <Briefcase className="h-3 w-3" /> {c.company_type}
                  </div>
                  <div className="mt-1 text-base font-extrabold">{c.avg_salary_lpa} LPA</div>
                  <div className="text-[11px] text-slate-500">{c.count.toLocaleString()} offers</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Row 4: Internships & Backlogs Impact */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Internships vs. Placement Rate</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            How internship count impacts placement conversion
          </p>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.internships_impact || []}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                <XAxis dataKey="internships" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="placement_rate" name="Placement Rate (%)" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h2 className="text-base font-bold mb-1">Backlogs vs. Placement Rate</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Impact of active/historical backlogs on placement rate
          </p>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.backlogs_impact || []}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                <XAxis dataKey="backlogs" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="placement_rate" name="Placement Rate (%)" fill="#f43f5e" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
