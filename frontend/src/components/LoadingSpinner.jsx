import React from 'react';
import { Loader2 } from 'lucide-react';

export default function LoadingSpinner({ label = 'Loading...', size = 'md' }) {
  const sizeClass = size === 'lg' ? 'h-9 w-9' : size === 'sm' ? 'h-4 w-4' : 'h-6 w-6';
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-8 text-slate-500 dark:text-slate-400">
      <Loader2 className={`${sizeClass} animate-spin text-indigo-600 dark:text-indigo-400`} />
      {label && <p className="text-sm font-medium">{label}</p>}
    </div>
  );
}
