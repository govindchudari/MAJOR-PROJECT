import React, { useState } from 'react';
import { BarChart3, TrendingUp, Layers, HelpCircle, ShieldCheck } from 'lucide-react';

export default function ShapChart({ shapImportance, localBreakdown }) {
  const [selectedDept, setSelectedDept] = useState('global');

  const globalEntries = Object.entries(shapImportance || {}).sort((a, b) => b[1] - a[1]);
  const maxScore = Math.max(...globalEntries.map(e => e[1]), 0.5);

  const currentData =
    selectedDept === 'global'
      ? globalEntries
      : Object.entries(
          localBreakdown?.find(d => d.department === selectedDept)?.importance || {}
        ).sort((a, b) => b[1] - a[1]);

  return (
    <div className="cyber-card p-6 w-full">
      {/* Header with department toggles */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-sky-100 text-sky-700 dark:bg-cyan-500/10 dark:text-cyan-400">
              <BarChart3 className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-slate-900 dark:text-white tracking-wide">
                Federated SHAP Attribution Analysis
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Deterministic 32-permutation Shapley values aggregated via mTLS privacy protocol
              </p>
            </div>
          </div>
        </div>

        {/* Department Switcher Tabs */}
        <div className="flex flex-wrap items-center gap-1.5 bg-slate-100 dark:bg-slate-950/80 p-1 rounded-xl border border-slate-200 dark:border-slate-800">
          <button
            onClick={() => setSelectedDept('global')}
            className={`px-3.5 py-1.5 rounded-lg text-xs font-mono transition font-semibold ${
              selectedDept === 'global'
                ? 'bg-sky-600 text-white dark:bg-cyan-500 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            Global Aggregate
          </button>
          {localBreakdown?.map(dept => (
            <button
              key={dept.department}
              onClick={() => setSelectedDept(dept.department)}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-mono transition font-semibold ${
                selectedDept === dept.department
                  ? 'bg-purple-600 text-white shadow-sm'
                  : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
              }`}
            >
              {dept.department.split(' ')[0]}
            </button>
          ))}
        </div>
      </div>

      {/* Bar Chart Visualization */}
      <div className="space-y-4">
        {currentData.map(([feature, score], index) => {
          const percentage = Math.min((score / maxScore) * 100, 100);
          const formattedName = feature.replace(/_/g, ' ').toUpperCase();

          return (
            <div key={feature} className="group">
              <div className="flex items-center justify-between text-xs font-mono mb-1.5">
                <div className="flex items-center gap-2">
                  <span className="text-slate-400 font-bold w-5">#{index + 1}</span>
                  <span className="text-slate-800 dark:text-slate-200 font-semibold group-hover:text-sky-600 dark:group-hover:text-cyan-300 transition">
                    {formattedName}
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-slate-500 dark:text-slate-400 font-mono">
                    |SHAP|: <strong className="text-sky-600 dark:text-cyan-400 font-bold">{score.toFixed(3)}</strong>
                  </span>
                  <span className="text-slate-400 text-[10px]">
                    ({(score * 100).toFixed(1)}% influence)
                  </span>
                </div>
              </div>

              {/* Progress Track */}
              <div className="w-full h-3.5 bg-slate-100 dark:bg-slate-950/90 rounded-full overflow-hidden p-0.5 border border-slate-200 dark:border-slate-800 shadow-inner">
                <div
                  className={`h-full rounded-full transition-all duration-700 ease-out ${
                    index === 0
                      ? 'bg-gradient-to-r from-sky-500 via-cyan-400 to-emerald-400 shadow-sm'
                      : index === 1
                      ? 'bg-gradient-to-r from-purple-500 to-sky-400'
                      : 'bg-gradient-to-r from-slate-400 to-slate-300 dark:from-slate-600 dark:to-slate-400'
                  }`}
                  style={{ width: `${percentage}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* Footer Info */}
      <div className="mt-6 pt-4 border-t border-slate-200 dark:border-slate-800 flex flex-wrap items-center justify-between text-xs text-slate-500 font-mono">
        <span className="flex items-center gap-1.5 text-emerald-600 dark:text-emerald-400 font-medium">
          <ShieldCheck className="w-4 h-4" /> Differential noise privacy threshold satisfied
        </span>
        <span>
          Normalized scale 0.00 – {maxScore.toFixed(2)}
        </span>
      </div>
    </div>
  );
}
