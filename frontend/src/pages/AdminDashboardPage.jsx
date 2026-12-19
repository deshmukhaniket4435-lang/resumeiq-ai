import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  Briefcase,
  Edit3,
  FileText,
  FolderKanban,
  Plus,
  ShieldCheck,
  Trash2,
  Users,
  X,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { adminAPI } from '../services/api';
import { useToast } from '../context/ToastContext';
import LoadingSpinner from '../components/LoadingSpinner';

const EMPTY_JOB = {
  title: '',
  company_name: '',
  category: 'Data Analyst',
  location: 'Remote / Hybrid',
  experience_level: 'Entry Level (0-2 yrs)',
  salary_range: '',
  description: '',
  required_skills_text: 'Python, SQL, Excel',
  is_sample: true,
  is_active: true,
};

export default function AdminDashboardPage() {
  const { showToast } = useToast();
  const [tab, setTab] = useState('analytics'); // analytics | jobs | categories | users
  const [analytics, setAnalytics] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [users, setUsers] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);

  // Job Modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [editingJobId, setEditingJobId] = useState(null);
  const [jobForm, setJobForm] = useState(EMPTY_JOB);
  const [savingJob, setSavingJob] = useState(false);

  // Category rename state
  const [renameForm, setRenameForm] = useState({ old_name: '', new_name: '' });

  const loadAll = async () => {
    setLoading(true);
    try {
      const [aRes, jRes, uRes, cRes] = await Promise.all([
        adminAPI.analytics(),
        adminAPI.jobs(),
        adminAPI.users(),
        adminAPI.categories(),
      ]);
      setAnalytics(aRes.data);
      setJobs(jRes.data.jobs || []);
      setUsers(uRes.data.users || []);
      setCategories(cRes.data.categories || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const openCreateModal = () => {
    setEditingJobId(null);
    setJobForm(EMPTY_JOB);
    setModalOpen(true);
  };

  const openEditModal = (job) => {
    setEditingJobId(job.id);
    setJobForm({
      title: job.title,
      company_name: job.company_name,
      category: job.category,
      location: job.location,
      experience_level: job.experience_level,
      salary_range: job.salary_range || '',
      description: job.description,
      required_skills_text: (job.required_skills || []).join(', '),
      is_sample: job.is_sample,
      is_active: job.is_active,
    });
    setModalOpen(true);
  };

  const handleSaveJob = async (e) => {
    e.preventDefault();
    const skills = jobForm.required_skills_text
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

    if (skills.length === 0) {
      showToast('Please enter at least one required skill (comma-separated).', 'error');
      return;
    }

    setSavingJob(true);
    try {
      const payload = {
        title: jobForm.title,
        company_name: jobForm.company_name,
        category: jobForm.category,
        location: jobForm.location,
        experience_level: jobForm.experience_level,
        salary_range: jobForm.salary_range,
        description: jobForm.description,
        required_skills: skills,
        is_sample: jobForm.is_sample,
        is_active: jobForm.is_active,
      };
      if (editingJobId) {
        await adminAPI.updateJob(editingJobId, payload);
        showToast('Job updated successfully.', 'success');
      } else {
        await adminAPI.createJob(payload);
        showToast('Job created successfully.', 'success');
      }
      setModalOpen(false);
      await loadAll();
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setSavingJob(false);
    }
  };

  const handleDeleteJob = async (jobId, title) => {
    if (!window.confirm(`Delete job "${title}"?`)) return;
    try {
      await adminAPI.deleteJob(jobId);
      showToast('Job deleted.', 'info');
      await loadAll();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleToggleUser = async (u) => {
    try {
      await adminAPI.toggleUserStatus(u.id, !u.is_active);
      showToast(`User ${u.full_name} ${!u.is_active ? 'activated' : 'deactivated'}.`, 'success');
      await loadAll();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleRenameCategory = async (e) => {
    e.preventDefault();
    try {
      const res = await adminAPI.renameCategory(renameForm);
      showToast(res.data.message, 'success');
      setRenameForm({ old_name: '', new_name: '' });
      await loadAll();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  if (loading) return <LoadingSpinner label="Loading Admin Control Center..." size="lg" />;

  const summary = analytics?.summary || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 rounded-full bg-violet-50 dark:bg-violet-950/60 px-3 py-1 text-xs font-bold text-violet-700 dark:text-violet-300 mb-1.5">
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Role-Based Admin Panel</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight">System Administration &amp; Analytics</h1>
        </div>

        <button
          onClick={openCreateModal}
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition"
        >
          <Plus className="h-4 w-4" />
          <span>Add Job Opening</span>
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {[
          { label: 'Registered Users', val: summary.total_users, icon: Users },
          { label: 'Uploaded Resumes', val: summary.total_resumes, icon: FileText },
          { label: 'Total Analyses', val: summary.total_analyses, icon: BarChart3 },
          { label: 'Avg Resume Score', val: `${summary.average_resume_score || 0}/100`, icon: ShieldCheck },
          { label: 'Active Jobs', val: `${summary.active_jobs}/${summary.total_jobs}`, icon: Briefcase },
        ].map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm"
            >
              <div className="flex items-center justify-between text-xs font-semibold uppercase text-slate-400">
                <span>{card.label}</span>
                <Icon className="h-4 w-4 text-indigo-500" />
              </div>
              <div className="mt-2 text-2xl font-extrabold">{card.val ?? 0}</div>
            </div>
          );
        })}
      </div>

      {/* Navigation Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
        {[
          { id: 'analytics', label: 'Analytics & Recent Runs', icon: BarChart3 },
          { id: 'jobs', label: `Manage Jobs (${jobs.length})`, icon: Briefcase },
          { id: 'categories', label: `Categories (${categories.length})`, icon: FolderKanban },
          { id: 'users', label: `Registered Users (${users.length})`, icon: Users },
        ].map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition ${
                tab === t.id
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 hover:border-indigo-400'
              }`}
            >
              <Icon className="h-4 w-4" />
              <span>{t.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab 1: Analytics */}
      {tab === 'analytics' && (
        <div className="space-y-6">
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
              <h2 className="text-base font-bold mb-4">Jobs per Category</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics?.jobs_by_category || []} margin={{ top: 5, right: 15, left: -15, bottom: 35 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                    <XAxis dataKey="category" angle={-25} textAnchor="end" interval={0} tick={{ fontSize: 10 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
              <h2 className="text-base font-bold mb-4">Top Extracted Skills Across Users</h2>
              {(analytics?.top_extracted_skills || []).length === 0 ? (
                <p className="text-sm text-slate-400 py-10 text-center">
                  Skill frequency chart will populate as users analyze resumes.
                </p>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.top_extracted_skills} layout="vertical" margin={{ top: 5, right: 15, left: 20, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                      <XAxis type="number" tick={{ fontSize: 11 }} />
                      <YAxis dataKey="skill" type="category" width={95} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#10b981" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
            <h2 className="text-base font-bold mb-4">Recent Resume Analyses</h2>
            {(analytics?.recent_analyses || []).length === 0 ? (
              <p className="text-sm text-slate-400">No resume analyses recorded yet.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 dark:border-slate-800 text-xs uppercase text-slate-400">
                      <th className="py-2.5 pr-4">User</th>
                      <th className="py-2.5 pr-4">Resume File</th>
                      <th className="py-2.5 pr-4">Score</th>
                      <th className="py-2.5">Analyzed At</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {analytics.recent_analyses.map((a) => (
                      <tr key={a.id}>
                        <td className="py-3 pr-4">
                          <span className="font-semibold block">{a.user_name}</span>
                          <span className="text-xs text-slate-400">{a.user_email}</span>
                        </td>
                        <td className="py-3 pr-4">{a.resume_filename}</td>
                        <td className="py-3 pr-4 font-bold text-indigo-600 dark:text-indigo-400">
                          {a.overall_score}/100
                        </td>
                        <td className="py-3 text-xs text-slate-500">
                          {a.analyzed_at ? new Date(a.analyzed_at).toLocaleString() : '—'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Tab 2: Manage Jobs */}
      {tab === 'jobs' && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-xs uppercase text-slate-400">
                  <th className="py-3 pr-4">Title &amp; Company</th>
                  <th className="py-3 pr-4">Category</th>
                  <th className="py-3 pr-4">Required Skills</th>
                  <th className="py-3 pr-4">Status</th>
                  <th className="py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {jobs.map((job) => (
                  <tr key={job.id}>
                    <td className="py-3.5 pr-4">
                      <span className="font-bold block">{job.title}</span>
                      <span className="text-xs text-slate-500">{job.company_name}</span>
                    </td>
                    <td className="py-3.5 pr-4 text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                      {job.category}
                    </td>
                    <td className="py-3.5 pr-4 max-w-xs">
                      <div className="flex flex-wrap gap-1">
                        {job.required_skills.slice(0, 5).map((s) => (
                          <span key={s} className="rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[11px]">
                            {s}
                          </span>
                        ))}
                        {job.required_skills.length > 5 && (
                          <span className="text-[11px] text-slate-400">+{job.required_skills.length - 5}</span>
                        )}
                      </div>
                    </td>
                    <td className="py-3.5 pr-4">
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                          job.is_active
                            ? 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300'
                            : 'bg-slate-100 dark:bg-slate-800 text-slate-500'
                        }`}
                      >
                        {job.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="py-3.5 text-right">
                      <div className="inline-flex items-center gap-2">
                        <button
                          onClick={() => openEditModal(job)}
                          className="rounded-lg border border-slate-200 dark:border-slate-700 p-1.5 text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/40"
                          title="Edit Job"
                        >
                          <Edit3 className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => handleDeleteJob(job.id, job.title)}
                          className="rounded-lg border border-slate-200 dark:border-slate-700 p-1.5 text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40"
                          title="Delete Job"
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
        </div>
      )}

      {/* Tab 3: Manage Categories */}
      {tab === 'categories' && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
            <h2 className="text-base font-bold mb-4">Active Job Categories</h2>
            <div className="space-y-2.5">
              {categories.map((c) => (
                <div
                  key={c.category}
                  className="flex items-center justify-between rounded-xl border border-slate-200 dark:border-slate-800 px-4 py-3"
                >
                  <span className="font-semibold text-sm">{c.category}</span>
                  <span className="rounded-lg bg-indigo-50 dark:bg-indigo-950 px-2.5 py-1 text-xs font-bold text-indigo-600 dark:text-indigo-400">
                    {c.job_count} job(s)
                  </span>
                </div>
              ))}
            </div>
          </div>

          <form
            onSubmit={handleRenameCategory}
            className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-4 h-fit"
          >
            <h2 className="text-base font-bold">Rename Category Across Jobs</h2>
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-400 mb-1.5">
                Existing Category
              </label>
              <select
                required
                value={renameForm.old_name}
                onChange={(e) => setRenameForm({ ...renameForm, old_name: e.target.value })}
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm"
              >
                <option value="">Select category...</option>
                {categories.map((c) => (
                  <option key={c.category} value={c.category}>
                    {c.category}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-400 mb-1.5">
                New Category Name
              </label>
              <input
                type="text"
                required
                value={renameForm.new_name}
                onChange={(e) => setRenameForm({ ...renameForm, new_name: e.target.value })}
                placeholder="e.g. Cloud & DevOps Engineer"
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3.5 py-2.5 text-sm"
              />
            </div>
            <button
              type="submit"
              className="rounded-xl bg-indigo-600 hover:bg-indigo-700 px-5 py-2.5 text-sm font-semibold text-white"
            >
              Rename Category
            </button>
          </form>
        </div>
      )}

      {/* Tab 4: Registered Users */}
      {tab === 'users' && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-xs uppercase text-slate-400">
                  <th className="py-3 pr-4">Name &amp; Email</th>
                  <th className="py-3 pr-4">Role</th>
                  <th className="py-3 pr-4">Target Role</th>
                  <th className="py-3 pr-4">Resumes / Runs</th>
                  <th className="py-3 pr-4">Status</th>
                  <th className="py-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {users.map((u) => (
                  <tr key={u.id}>
                    <td className="py-3.5 pr-4">
                      <span className="font-bold block">{u.full_name}</span>
                      <span className="text-xs text-slate-500">{u.email}</span>
                    </td>
                    <td className="py-3.5 pr-4 uppercase text-xs font-bold">{u.role}</td>
                    <td className="py-3.5 pr-4 text-xs">{u.target_role || '—'}</td>
                    <td className="py-3.5 pr-4 text-xs">
                      {u.resumes_count} resumes / {u.analyses_count} analyses
                    </td>
                    <td className="py-3.5 pr-4">
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                          u.is_active
                            ? 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300'
                            : 'bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300'
                        }`}
                      >
                        {u.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="py-3.5 text-right">
                      {u.role !== 'admin' && (
                        <button
                          onClick={() => handleToggleUser(u)}
                          className="rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800"
                        >
                          {u.is_active ? 'Deactivate' : 'Activate'}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Add / Edit Job Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 backdrop-blur-sm p-4">
          <div className="w-full max-w-2xl rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-2xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200 dark:border-slate-800">
              <h2 className="text-lg font-bold">
                {editingJobId ? 'Update Job Opening' : 'Add New Job Opening'}
              </h2>
              <button onClick={() => setModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="h-5 w-5" />
              </button>
            </div>

            <form onSubmit={handleSaveJob} className="mt-4 space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-semibold uppercase text-slate-400 mb-1">Job Title</label>
                  <input
                    type="text"
                    required
                    value={jobForm.title}
                    onChange={(e) => setJobForm({ ...jobForm, title: e.target.value })}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold uppercase text-slate-400 mb-1">Company Name</label>
                  <input
                    type="text"
                    required
                    value={jobForm.company_name}
                    onChange={(e) => setJobForm({ ...jobForm, company_name: e.target.value })}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold uppercase text-slate-400 mb-1">Category</label>
                  <input
                    type="text"
                    required
                    value={jobForm.category}
                    onChange={(e) => setJobForm({ ...jobForm, category: e.target.value })}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold uppercase text-slate-400 mb-1">Location</label>
                  <input
                    type="text"
                    value={jobForm.location}
                    onChange={(e) => setJobForm({ ...jobForm, location: e.target.value })}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase text-slate-400 mb-1">
                  Required Skills (comma-separated)
                </label>
                <input
                  type="text"
                  required
                  value={jobForm.required_skills_text}
                  onChange={(e) => setJobForm({ ...jobForm, required_skills_text: e.target.value })}
                  placeholder="Python, SQL, Power BI, Excel"
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase text-slate-400 mb-1">
                  Job Description
                </label>
                <textarea
                  rows={3}
                  required
                  value={jobForm.description}
                  onChange={(e) => setJobForm({ ...jobForm, description: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>

              <div className="flex items-center gap-6 text-sm">
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={jobForm.is_active}
                    onChange={(e) => setJobForm({ ...jobForm, is_active: e.target.checked })}
                  />
                  <span>Active Listing</span>
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={jobForm.is_sample}
                    onChange={(e) => setJobForm({ ...jobForm, is_sample: e.target.checked })}
                  />
                  <span>Mark as Sample Data</span>
                </label>
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="rounded-xl border border-slate-300 dark:border-slate-700 px-4 py-2 text-sm font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingJob}
                  className="rounded-xl bg-indigo-600 hover:bg-indigo-700 px-5 py-2 text-sm font-semibold text-white disabled:opacity-60"
                >
                  {savingJob ? 'Saving...' : editingJobId ? 'Update Job' : 'Create Job'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
