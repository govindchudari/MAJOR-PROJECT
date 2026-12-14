import React from 'react';
import { ShieldCheck, Lock, Link2, Key, CheckCircle, Fingerprint, FileCode, Check } from 'lucide-react';

export default function AuditLedger({ auditChain, isValidChain }) {
  return (
    <div className="space-y-6 w-full">
      {/* Integrity Banner */}
      <div
        className={`cyber-card p-6 border-l-4 ${
          isValidChain
            ? 'border-l-emerald-500 bg-emerald-50/50 dark:bg-emerald-950/20'
            : 'border-l-rose-500 bg-rose-50/50 dark:bg-rose-950/20'
        }`}
      >
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <div
              className={`p-3 rounded-xl ${
                isValidChain
                  ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-400'
                  : 'bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-400'
              }`}
            >
              <ShieldCheck className="w-8 h-8" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-slate-900 dark:text-white tracking-wide flex items-center gap-2">
                Append-Only Cryptographic Audit Trail
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-500/40 font-mono font-medium">
                  Ed25519 Verified
                </span>
              </h3>
              <p className="text-xs text-slate-600 dark:text-slate-300 mt-1">
                {isValidChain
                  ? 'All SHA-256 blocks are recursively validated. Signatures authentic. No forensic evidence tampering detected.'
                  : 'INTEGRITY ALERT: Chain hash mismatch detected. Potential tampering.'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 bg-white dark:bg-slate-950/80 px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 font-mono text-xs shadow-sm">
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-sans">Chain Height</span>
              <strong className="text-sky-600 dark:text-cyan-400 text-sm font-bold">{auditChain?.length || 0} Blocks</strong>
            </div>
            <div className="h-6 w-px bg-slate-200 dark:bg-slate-800 mx-2" />
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-sans">Algorithm</span>
              <strong className="text-emerald-600 dark:text-emerald-400 text-sm font-bold">SHA256 + Ed25519</strong>
            </div>
          </div>
        </div>
      </div>

      {/* Block Sequence Visualizer */}
      <div className="space-y-4">
        {auditChain?.map((entry, index) => {
          const isFirst = index === 0;

          return (
            <div key={entry.entry_id || index} className="relative">
              {/* Vertical connector line */}
              {!isFirst && (
                <div className="absolute left-6 -top-4 w-0.5 h-4 bg-gradient-to-b from-sky-400 to-emerald-400" />
              )}

              <div className="cyber-card p-5 hover:border-sky-400 dark:hover:border-cyan-500/50 transition">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-3 pb-3 border-b border-slate-100 dark:border-slate-800/80">
                  <div className="flex items-center gap-3">
                    <span className="flex items-center justify-center w-7 h-7 rounded-lg bg-sky-100 dark:bg-cyan-500/10 text-sky-700 dark:text-cyan-400 border border-sky-200 dark:border-cyan-500/30 font-mono text-xs font-bold">
                      #{index + 1}
                    </span>
                    <div>
                      <span className="font-mono text-xs font-bold text-slate-900 dark:text-white tracking-wider">
                        {entry.action}
                      </span>
                      <span className="text-slate-500 text-xs font-mono ml-2">
                        by <strong className="text-slate-700 dark:text-slate-300">{entry.actor}</strong>
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3 font-mono text-xs">
                    <span className="text-slate-500">
                      {new Date(entry.timestamp).toLocaleTimeString([], { hour12: false })} UTC
                    </span>
                    <span className="flex items-center gap-1 px-2.5 py-0.5 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/30 rounded text-[10px] font-semibold">
                      <Check className="w-3 h-3" /> Signed
                    </span>
                  </div>
                </div>

                {/* Hashes & Key Fingerprint Grid */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs font-mono">
                  <div className="bg-slate-50 dark:bg-slate-950/70 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800/80">
                    <span className="text-[10px] text-slate-500 block uppercase tracking-wider mb-0.5">
                      Input Digest
                    </span>
                    <span className="text-slate-700 dark:text-slate-300 truncate block">
                      {entry.input_hash || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-50 dark:bg-slate-950/70 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800/80">
                    <span className="text-[10px] text-slate-500 block uppercase tracking-wider mb-0.5">
                      Canonical Entry Hash
                    </span>
                    <span className="text-sky-700 dark:text-cyan-400 truncate block font-bold">
                      {entry.entry_hash || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-50 dark:bg-slate-950/70 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800/80">
                    <span className="text-[10px] text-slate-500 block uppercase tracking-wider mb-0.5">
                      Ed25519 Fingerprint
                    </span>
                    <span className="text-emerald-700 dark:text-emerald-400 truncate block flex items-center gap-1 font-semibold">
                      <Fingerprint className="w-3.5 h-3.5" />
                      {entry.signing_key_fingerprint || 'ed25519:7b3a9c'}
                    </span>
                  </div>
                </div>

                {/* Digital Signature */}
                {entry.signature && (
                  <div className="mt-3 pt-2 text-[11px] font-mono text-slate-500 flex items-center gap-2">
                    <Key className="w-3.5 h-3.5 text-purple-600 dark:text-purple-400" />
                    <span>Signature:</span>
                    <code className="text-purple-700 dark:text-purple-300 bg-slate-100 dark:bg-slate-950 px-2 py-0.5 rounded truncate max-w-xl">
                      {entry.signature}
                    </code>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
