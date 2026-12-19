import React from 'react';

export default function ProgressBar({ label, value = 0, hint }) {
  const pct = Math.max(0, Math.min(100, Number(value) || 0));
  const barColor =
    pct >= 75
      ? 'from-emerald-500 to-teal-500'
      : pct >= 50
      ? 'from-indigo-500 to-violet-500'
      : pct >= 30
      ? 'from-amber-500 to-orange-500'
      : 'from-rose-500 to-pink-500';

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-slate-700 dark:text-slate-200">{label}</span>
        <span className="font-bold text-slate-900 dark:text-white">
          {Math.round(pct)}%{hint ? <span className="ml-1.5 text-xs font-normal text-slate-400">{hint}</span> : null}
        </span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
        <div
          className={`h-full rounded-full bg-gradient-to-r ${barColor} transition-all duration-700 ease-out`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
