import React from 'react';

export default function ConfigDiff({ before, after }) {
  const beforeStr = typeof before === 'string' ? before : JSON.stringify(before, null, 2);
  const afterStr = typeof after === 'string' ? after : JSON.stringify(after, null, 2);

  const beforeLines = beforeStr.split('\n');
  const afterLines = afterStr.split('\n');

  return (
    <div className="grid grid-cols-2 gap-3 text-xs font-mono">
      <div>
        <div className="text-slate-500 mb-1.5 font-sans text-xs font-medium uppercase tracking-wider">Before</div>
        <div className="bg-slate-950 border border-red-500/20 rounded-lg p-3 overflow-x-auto">
          {beforeLines.map((line, i) => (
            <div key={i} className="text-red-400/80">
              <span className="text-slate-600 mr-2 select-none">{i + 1}</span>
              {line}
            </div>
          ))}
        </div>
      </div>
      <div>
        <div className="text-slate-500 mb-1.5 font-sans text-xs font-medium uppercase tracking-wider">After</div>
        <div className="bg-slate-950 border border-emerald-500/20 rounded-lg p-3 overflow-x-auto">
          {afterLines.map((line, i) => (
            <div key={i} className="text-emerald-400/80">
              <span className="text-slate-600 mr-2 select-none">{i + 1}</span>
              {line}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
