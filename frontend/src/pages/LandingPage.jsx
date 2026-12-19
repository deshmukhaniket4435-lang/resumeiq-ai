import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  Briefcase,
  CheckCircle2,
  FileText,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  Target,
  UploadCloud,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const FEATURES = [
  {
    icon: UploadCloud,
    title: 'PDF & DOCX Resume Parsing',
    desc: 'Drag-and-drop upload with real PyMuPDF & python-docx extraction for contact details, education, projects, experience, and skills.',
    color: 'from-indigo-500 to-blue-500',
  },
  {
    icon: BarChart3,
    title: 'NLP Scoring & Placement Insights',
    desc: 'Calculates estimated resume scores with actionable tips, plus a dedicated Placement Analytics module across 9,000 student records.',
    color: 'from-violet-500 to-purple-500',
  },
  {
    icon: Briefcase,
    title: 'TF-IDF Job & Role Matching',
    desc: 'Uses Scikit-learn TF-IDF and Cosine Similarity across 40+ sample jobs (10 CS categories) and 2,277 role descriptions.',
    color: 'from-emerald-500 to-teal-500',
  },
  {
    icon: Target,
    title: 'Skill Gap & Coursera Roadmap',
    desc: 'Compares your extracted skills against target roles and recommends relevant Coursera courses from integrated CSV datasets.',
    color: 'from-amber-500 to-orange-500',
  },
];

const CATEGORIES = [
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

export default function LandingPage() {
  const { isAuthenticated } = useAuth();
  const { isDark, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 border-b border-slate-200/80 dark:border-slate-800/80 bg-white/80 dark:bg-slate-950/80 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white shadow-md shadow-indigo-500/25">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <span className="text-lg font-extrabold tracking-tight bg-gradient-to-r from-indigo-600 to-violet-600 dark:from-indigo-400 dark:to-violet-400 bg-clip-text text-transparent">
                ResumeIQ
              </span>
              <span className="hidden sm:inline-block ml-2 rounded-full bg-indigo-50 dark:bg-indigo-950/70 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-600 dark:text-indigo-300">
                B.Sc. CS Final Year Project
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={toggleTheme}
              className="rounded-xl border border-slate-200 dark:border-slate-800 p-2 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
              aria-label="Toggle theme"
            >
              {isDark ? <Sun className="h-4.5 w-4.5 text-amber-400" /> : <Moon className="h-4.5 w-4.5" />}
            </button>
            {isAuthenticated ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2 text-sm font-semibold text-white shadow-md shadow-indigo-500/25 hover:opacity-95 transition"
              >
                <span>Open Dashboard</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-xl px-4 py-2 text-sm font-semibold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2 text-sm font-semibold text-white shadow-md shadow-indigo-500/25 hover:opacity-95 transition"
                >
                  <span>Get Started</span>
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden py-16 sm:py-24">
        <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-indigo-500/15 via-transparent to-transparent" />
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-indigo-200 dark:border-indigo-800/80 bg-indigo-50/80 dark:bg-indigo-950/60 px-4 py-1.5 text-xs font-semibold text-indigo-700 dark:text-indigo-300 mb-6">
            <Sparkles className="h-3.5 w-3.5" />
            <span>Powered by NLP, NLTK, TF-IDF Vectorization &amp; Cosine Similarity</span>
          </div>

          <h1 className="mx-auto max-w-4xl text-4xl font-extrabold tracking-tight sm:text-5xl lg:text-6xl text-slate-900 dark:text-white leading-tight">
            AI-Based Resume Analyzer &amp;{' '}
            <span className="bg-gradient-to-r from-indigo-600 via-violet-600 to-teal-500 bg-clip-text text-transparent">
              Intelligent Job Recommendation
            </span>{' '}
            System
          </h1>

          <p className="mx-auto mt-6 max-w-2xl text-base sm:text-lg text-slate-600 dark:text-slate-300">
            Upload your PDF or DOCX resume to extract verified skills, receive transparent AI
            strengths &amp; score breakdowns, discover compatible career tracks, and close your skill
            gaps with guided learning resources.
          </p>

          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <Link
              to={isAuthenticated ? '/upload' : '/register'}
              className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-indigo-600 to-violet-600 px-7 py-3.5 text-base font-semibold text-white shadow-xl shadow-indigo-500/25 hover:scale-[1.01] transition"
            >
              <UploadCloud className="h-5 w-5" />
              <span>{isAuthenticated ? 'Upload & Analyze Resume' : 'Create Free Student Account'}</span>
            </Link>
            <Link
              to="/login"
              className="inline-flex items-center gap-2 rounded-2xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-7 py-3.5 text-base font-semibold text-slate-800 dark:text-slate-100 hover:bg-slate-50 dark:hover:bg-slate-800 transition"
            >
              <FileText className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              <span>Try Demo Account</span>
            </Link>
          </div>

          {/* Highlight Metrics */}
          <div className="mx-auto mt-14 grid max-w-4xl grid-cols-2 gap-4 sm:grid-cols-4">
            {[
              { label: 'Supported Formats', value: 'PDF & DOCX' },
              { label: 'Coursera Catalog', value: '623 Courses' },
              { label: 'Sample Job Roles', value: '40 Openings' },
              { label: 'Career Categories', value: '10 Domains' },
            ].map((stat) => (
              <div
                key={stat.label}
                className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 p-4 shadow-sm"
              >
                <div className="text-xl font-extrabold text-indigo-600 dark:text-indigo-400">
                  {stat.value}
                </div>
                <div className="mt-1 text-xs font-medium text-slate-500 dark:text-slate-400">
                  {stat.label}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Core Capabilities */}
      <section className="py-14 bg-white dark:bg-slate-900/40 border-y border-slate-200 dark:border-slate-800">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-extrabold tracking-tight">End-to-End Career Intelligence</h2>
            <p className="mt-2 text-slate-600 dark:text-slate-400">
              Built with a full Flask REST API, SQLAlchemy SQLite database, and Scikit-learn ML pipeline.
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {FEATURES.map((feat) => {
              const Icon = feat.icon;
              return (
                <div
                  key={feat.title}
                  className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-900 p-6 hover:shadow-lg transition"
                >
                  <div
                    className={`mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br ${feat.color} text-white shadow-md`}
                  >
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="text-lg font-bold mb-2">{feat.title}</h3>
                  <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                    {feat.desc}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Supported Categories */}
      <section className="py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="rounded-3xl border border-slate-200 dark:border-slate-800 bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 p-8 sm:p-12 text-white shadow-2xl">
            <div className="grid gap-8 lg:grid-cols-2 items-center">
              <div>
                <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-indigo-200 mb-4">
                  <ShieldCheck className="h-4 w-4" />
                  <span>Transparent &amp; Truthful Extraction</span>
                </div>
                <h2 className="text-3xl font-extrabold tracking-tight">
                  10 Career Domains Powered by Sample Job Datasets
                </h2>
                <p className="mt-3 text-sm sm:text-base text-slate-300 leading-relaxed">
                  Every recommendation displays matched skills, missing skills, TF-IDF similarity,
                  and a clear sample-data label. Resume scores are estimated guidance metrics — never
                  fabricated or presented as official hiring decisions.
                </p>
                <div className="mt-6 space-y-2 text-sm text-indigo-100">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                    <span>Zero invented skills or hallucinated experience</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                    <span>Private per-user resume storage &amp; role-based Admin Panel</span>
                  </div>
                </div>
              </div>

              <div className="flex flex-wrap gap-2.5">
                {CATEGORIES.map((cat) => (
                  <span
                    key={cat}
                    className="rounded-xl border border-white/15 bg-white/10 px-4 py-2 text-sm font-medium text-white backdrop-blur-sm"
                  >
                    {cat}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-200 dark:border-slate-800 py-8 text-center text-xs text-slate-500 dark:text-slate-400">
        ResumeIQ — AI-Based Resume Analyzer &amp; Intelligent Job Recommendation System &bull; B.Sc. Computer Science Final Year Project
      </footer>
    </div>
  );
}
