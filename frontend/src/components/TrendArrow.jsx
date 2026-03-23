import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function TrendArrow({ value, showValue = true }) {
  if (value > 0) {
    return (
      <span className="inline-flex items-center gap-1 text-emerald-400">
        <TrendingUp size={16} />
        {showValue && <span className="text-sm font-medium">+{(value * 100).toFixed(1)}%</span>}
      </span>
    );
  }
  if (value < 0) {
    return (
      <span className="inline-flex items-center gap-1 text-red-400">
        <TrendingDown size={16} />
        {showValue && <span className="text-sm font-medium">{(value * 100).toFixed(1)}%</span>}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 text-slate-500">
      <Minus size={16} />
      {showValue && <span className="text-sm font-medium">0%</span>}
    </span>
  );
}
