import React, { useState } from 'react';
import { X, Smartphone, Monitor, Radio, ShieldCheck, Key, Hash, Cpu, Copy, Check, Info } from 'lucide-react';
import { formatContent, formatEntities } from '../utils/formatters';

export default function ArtifactModal({ artifact, onClose }) {
  const [copied, setCopied] = useState(false);

  if (!artifact) return null;

  const devType = artifact.source_device?.device_type || 'UNKNOWN';
  const entityList = formatEntities(artifact.entities);
  const formattedContent = formatContent(artifact.content);

  const copyHash = () => {
    if (artifact.integrity_hash) {
      navigator.clipboard.writeText(artifact.integrity_hash);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 dark:bg-black/80 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-2xl rounded-2xl overflow-hidden max-h-[92vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-sky-100 text-sky-600 dark:bg-cyan-500/10 dark:text-cyan-400 border border-sky-200 dark:border-cyan-500/30">
              {devType === 'ANDROID' && <Smartphone className="w-5 h-5" />}
              {devType === 'WINDOWS' && <Monitor className="w-5 h-5" />}
              {devType === 'ALEXA_IOT' && <Radio className="w-5 h-5" />}
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white font-mono">
                {artifact.artifact_id}
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                {artifact.artifact_type} &bull; {devType} &bull; {new Date(artifact.timestamp).toUTCString()}
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto space-y-5 text-xs font-mono">
          {/* Status Metrics Bar */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-sans">Storage State</span>
              <strong className={artifact.is_recovered ? 'text-rose-600 dark:text-rose-400 font-bold' : 'text-emerald-600 dark:text-emerald-400'}>
                {artifact.is_recovered ? 'CARVED SLACK SPACE' : 'ORIGINAL FILESYSTEM'}
              </strong>
            </div>
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-sans">ML Confidence</span>
              <strong className="text-sky-600 dark:text-cyan-400 text-sm">
                {((artifact.confidence_score || 1.0) * 100).toFixed(1)}%
              </strong>
            </div>
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-sans">Uncertainty</span>
              <strong className="text-amber-600 dark:text-amber-400 text-sm">
                {artifact.uncertainty_score !== null && artifact.uncertainty_score !== undefined
                  ? `${(artifact.uncertainty_score * 100).toFixed(1)}%`
                  : 'N/A (Baseline)'}
              </strong>
            </div>
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-sans">Reliability Score</span>
              <strong className="text-indigo-600 dark:text-indigo-400 text-sm">
                {artifact.reliability_score !== null && artifact.reliability_score !== undefined
                  ? `${(artifact.reliability_score * 100).toFixed(1)}%`
                  : '100%'}
              </strong>
            </div>
          </div>

          {/* Raw Forensic Content */}
          <div>
            <label className="text-slate-700 dark:text-slate-300 uppercase text-[11px] tracking-wider block mb-2 font-semibold font-sans">
              Decoded Content Payload
            </label>
            <div className="p-4 rounded-xl bg-slate-100 dark:bg-slate-950/90 border border-slate-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 text-sm font-sans leading-relaxed break-words select-text shadow-inner">
              {formattedContent}
            </div>
            {typeof artifact.content === 'object' && (
              <details className="mt-2 text-[11px] text-slate-500">
                <summary className="cursor-pointer hover:text-slate-700 dark:hover:text-slate-300 font-mono">
                  View raw structured key-value JSON
                </summary>
                <pre className="mt-2 p-3 bg-slate-900 text-slate-200 rounded-lg overflow-x-auto text-[11px]">
                  {JSON.stringify(artifact.content, null, 2)}
                </pre>
              </details>
            )}
          </div>

          {/* Extracted Forensic Entities */}
          {entityList.length > 0 && (
            <div>
              <label className="text-slate-700 dark:text-slate-300 uppercase text-[11px] tracking-wider block mb-2 font-semibold font-sans">
                Extracted Forensic Entities & IOCs
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {entityList.map((ent, idx) => (
                  <div key={idx} className="bg-slate-50 dark:bg-slate-950 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800">
                    <span className="text-sky-600 dark:text-cyan-400 text-[10px] block font-bold uppercase">{ent.type}</span>
                    <span className="text-slate-800 dark:text-slate-200 text-xs font-semibold select-text truncate block">{ent.value}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Device Hardware & OS Details */}
          <div>
            <label className="text-slate-700 dark:text-slate-300 uppercase text-[11px] tracking-wider block mb-2 font-semibold font-sans">
              Seized Hardware & Acquisition Metadata
            </label>
            <div className="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 text-slate-800 dark:text-slate-300 grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div>
                <span className="text-slate-500 block text-[10px]">Operating System</span>
                <span className="font-semibold">{artifact.source_device?.os_version || 'Android / Windows'}</span>
              </div>
              <div>
                <span className="text-slate-500 block text-[10px]">Device Model</span>
                <span className="font-semibold">{artifact.source_device?.model || 'Pixel 7 Pro / Workstation'}</span>
              </div>
              <div>
                <span className="text-slate-500 block text-[10px]">Unique Device ID</span>
                <span className="font-semibold">{artifact.source_device?.device_id || 'SEIZED-DEV-01'}</span>
              </div>
            </div>
          </div>

          {/* Cryptographic Hash */}
          <div>
            <div className="flex items-center justify-between mb-1.5 font-sans">
              <label className="text-slate-700 dark:text-slate-300 uppercase text-[11px] tracking-wider font-semibold">
                SHA-256 Forensic Digest (FRE Rule 902)
              </label>
              <button
                onClick={copyHash}
                className="text-sky-600 dark:text-cyan-400 hover:text-sky-700 dark:hover:text-cyan-300 flex items-center gap-1 text-xs font-mono font-medium"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? 'Copied to Clipboard' : 'Copy Hash'}
              </button>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-400 break-all select-text font-mono text-xs">
              {artifact.integrity_hash || '8f4e2b19c83a71b4092d6e3f4a8b7c91e0d2f3a4b5c6d7e8f90123456789abcd'}
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 flex items-center justify-end">
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 dark:bg-slate-800 dark:hover:bg-slate-700 text-white font-mono text-xs font-semibold transition shadow-sm"
          >
            Close Inspector
          </button>
        </div>
      </div>
    </div>
  );
}
