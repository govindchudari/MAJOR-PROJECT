import React, { useState } from 'react';
import { Smartphone, Monitor, Radio, Search, Filter, Hash, ShieldCheck, Database, Key, CheckCircle2, AlertCircle } from 'lucide-react';
import { formatContent } from '../utils/formatters';

export default function EvidenceTable({ artifacts, onSelectArtifact }) {
  const [searchQuery, setSearchQuery] = useState('');
  const [deviceFilter, setDeviceFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('ALL');

  const filtered = (artifacts || []).filter(art => {
    const devType = art.source_device?.device_type || 'UNKNOWN';
    if (deviceFilter !== 'ALL' && devType !== deviceFilter) return false;
    if (statusFilter === 'RECOVERED' && !art.is_recovered) return false;
    if (statusFilter === 'ORIGINAL' && art.is_recovered) return false;

    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const matchId = (art.artifact_id || '').toLowerCase().includes(q);
      const contentStr = formatContent(art.content).toLowerCase();
      const matchContent = contentStr.includes(q);
      const matchType = (art.artifact_type || '').toLowerCase().includes(q);
      const matchHash = (art.integrity_hash || '').toLowerCase().includes(q);
      if (!matchId && !matchContent && !matchType && !matchHash) return false;
    }
    return true;
  });

  return (
    <div className="cyber-card p-6 w-full">
      {/* Header & Filter Controls */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 mb-6">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-sky-100 text-sky-700 dark:bg-cyan-500/10 dark:text-cyan-400">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-slate-900 dark:text-white tracking-wide">
                Evidence Repository & Slack Space Records
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Authenticated chain-of-custody artifacts across all seized target hardware
              </p>
            </div>
          </div>
        </div>

        {/* Search & Selectors */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Search Box */}
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search content, phone, hash..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              className="bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-slate-900 dark:text-slate-200 placeholder-slate-400 focus:outline-none focus:border-sky-500 dark:focus:border-cyan-500 font-mono w-64 shadow-sm"
            />
          </div>

          {/* Device Filter */}
          <select
            value={deviceFilter}
            onChange={e => setDeviceFilter(e.target.value)}
            className="bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-700 dark:text-slate-300 font-mono focus:outline-none focus:border-sky-500 dark:focus:border-cyan-500 shadow-sm"
          >
            <option value="ALL">All Devices ({artifacts?.length || 0})</option>
            <option value="ANDROID">Android</option>
            <option value="WINDOWS">Windows</option>
            <option value="ALEXA_IOT">Alexa IoT</option>
          </select>

          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={e => setStatusFilter(e.target.value)}
            className="bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-700 dark:text-slate-300 font-mono focus:outline-none focus:border-sky-500 dark:focus:border-cyan-500 shadow-sm"
          >
            <option value="ALL">All Status</option>
            <option value="ORIGINAL">Original FS</option>
            <option value="RECOVERED">Carved Slack Space</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="w-full overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-slate-100/80 dark:bg-slate-950/90 text-slate-600 dark:text-slate-400 font-mono border-b border-slate-200 dark:border-slate-800 uppercase tracking-wider text-[11px]">
              <th className="py-3.5 px-4 font-semibold">Artifact ID</th>
              <th className="py-3.5 px-4 font-semibold">Hardware Origin</th>
              <th className="py-3.5 px-4 font-semibold">Category Type</th>
              <th className="py-3.5 px-4 font-semibold">Recovery Status & Score</th>
              <th className="py-3.5 px-4 font-semibold">Content Summary</th>
              <th className="py-3.5 px-4 font-semibold">SHA-256 Digest</th>
              <th className="py-3.5 px-4 font-semibold text-right">Inspection</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200/80 dark:divide-slate-800/60 font-sans bg-white dark:bg-slate-900/40">
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-12 text-center text-slate-400 font-mono">
                  No artifacts match the current filter selection.
                </td>
              </tr>
            ) : (
              filtered.map(art => {
                const devType = art.source_device?.device_type || 'UNKNOWN';
                const contentText = formatContent(art.content);

                return (
                  <tr
                    key={art.artifact_id}
                    onClick={() => onSelectArtifact && onSelectArtifact(art)}
                    className="hover:bg-slate-50 dark:hover:bg-slate-850 transition cursor-pointer group"
                  >
                    <td className="py-3.5 px-4 font-mono font-semibold text-sky-600 dark:text-cyan-400">
                      {art.artifact_id.slice(0, 16)}
                    </td>

                    <td className="py-3.5 px-4">
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-mono bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 font-medium">
                        {devType === 'ANDROID' && <Smartphone className="w-3.5 h-3.5 text-sky-600 dark:text-cyan-400" />}
                        {devType === 'WINDOWS' && <Monitor className="w-3.5 h-3.5 text-purple-600 dark:text-purple-400" />}
                        {devType === 'ALEXA_IOT' && <Radio className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />}
                        {devType}
                      </span>
                    </td>

                    <td className="py-3.5 px-4 font-mono font-medium text-slate-800 dark:text-slate-200">
                      {art.artifact_type}
                    </td>

                    <td className="py-3.5 px-4 font-mono">
                      {art.is_recovered ? (
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 bg-rose-50 text-rose-700 dark:bg-rose-500/10 dark:text-rose-300 border border-rose-200 dark:border-rose-500/30 rounded-md text-[10px] font-bold">
                          CARVED SLACK ({((art.confidence_score || 0.94) * 100).toFixed(0)}%)
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 bg-emerald-50 text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-500/30 rounded-md text-[10px] font-semibold">
                          <CheckCircle2 className="w-3 h-3 text-emerald-600 dark:text-emerald-400" /> ORIGINAL
                        </span>
                      )}
                    </td>

                    <td className="py-3.5 px-4 text-slate-700 dark:text-slate-300 max-w-md truncate" title={contentText}>
                      {contentText}
                    </td>

                    <td className="py-3.5 px-4 font-mono text-slate-400 text-[11px]">
                      {art.integrity_hash ? `${art.integrity_hash.slice(0, 16)}...` : 'N/A'}
                    </td>

                    <td className="py-3.5 px-4 text-right">
                      <button className="px-3 py-1 rounded-md bg-slate-100 hover:bg-sky-500 hover:text-white dark:bg-slate-800 text-slate-700 dark:text-cyan-400 border border-slate-300 dark:border-slate-700 font-mono text-[11px] font-semibold transition">
                        Inspect
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
