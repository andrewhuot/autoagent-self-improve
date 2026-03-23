import React from 'react';

export default function QualityBadge({ score, size = 'md' }) {
  const pct = Math.round(score * 100);

  let colorClasses;
  if (score >= 0.8) {
    colorClasses = 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';
  } else if (score >= 0.6) {
    colorClasses = 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
  } else {
    colorClasses = 'bg-red-500/20 text-red-400 border-red-500/30';
  }

  const sizeClasses = size === 'lg'
    ? 'text-3xl font-bold px-5 py-3'
    : size === 'sm'
      ? 'text-xs font-medium px-2 py-0.5'
      : 'text-sm font-semibold px-3 py-1';

  return (
    <span className={`inline-flex items-center rounded-full border ${colorClasses} ${sizeClasses}`}>
      {pct}%
    </span>
  );
}
