import React from 'react';
import { CheckCircle, XCircle, AlertTriangle, Play, Square } from 'lucide-react';

const STATUS_CONFIG = {
  completed: { icon: CheckCircle, color: 'text-emerald-400 bg-emerald-500/15 border-emerald-500/30', label: 'Completed' },
  running: { icon: Play, color: 'text-blue-400 bg-blue-500/15 border-blue-500/30', label: 'Running' },
  failed: { icon: XCircle, color: 'text-red-400 bg-red-500/15 border-red-500/30', label: 'Failed' },
  rejected: { icon: Square, color: 'text-slate-400 bg-slate-500/15 border-slate-500/30', label: 'Rejected' },
  proposed: { icon: AlertTriangle, color: 'text-amber-400 bg-amber-500/15 border-amber-500/30', label: 'Proposed' },
  approved: { icon: CheckCircle, color: 'text-emerald-400 bg-emerald-500/15 border-emerald-500/30', label: 'Approved' },
  deployed: { icon: CheckCircle, color: 'text-blue-400 bg-blue-500/15 border-blue-500/30', label: 'Deployed' },
};

export default function StatusBadge({ status }) {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.proposed;
  const Icon = config.icon;

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${config.color}`}>
      <Icon size={12} />
      {config.label}
    </span>
  );
}
