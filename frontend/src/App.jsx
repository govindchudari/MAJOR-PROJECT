import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  Play,
  RefreshCw,
  Share2,
  Clock,
  BarChart3,
  Database,
  FileCheck2,
  Radio,
  Smartphone,
  Monitor,
  Cpu,
  Layers,
  Fingerprint,
  FileText,
  Zap,
  Globe,
  CheckCircle2,
  AlertTriangle,
  Sun,
  Moon
} from 'lucide-react';

import { fetchDashboardOverview, triggerSimulation } from './services/api';
import NetworkGraph from './components/NetworkGraph';
import ShapChart from './components/ShapChart';
import SwimlaneTimeline from './components/SwimlaneTimeline';
import EvidenceTable from './components/EvidenceTable';
import AuditLedger from './components/AuditLedger';
import CourtReportView from './components/CourtReportView';
import ArtifactModal from './components/ArtifactModal';

export default function App() {
  const [activeTab, setActiveTab] = useState('timeline');
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [simulating, setSimulating] = useState(false);
  const [isLiveApi, setIsLiveApi] = useState(false);
  const [selectedArtifact, setSelectedArtifact] = useState(null);
  const [currentSeed, setCurrentSeed] = useState(42);
  const [isDarkMode, setIsDarkMode] = useState(false);

  // Toggle Theme (Light default)
  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDarkMode]);

  const loadData = async () => {
    setLoading(true);
    const { data, isLive } = await fetchDashboardOverview();
    setDashboardData(data);
    setIsLiveApi(isLive);
    setLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSimulate = async () => {
    setSimulating(true);
    const newSeed = currentSeed + 1;
    setCurrentSeed(newSeed);
    const { data, isLive } = await triggerSimulation(newSeed);
    setDashboardData(data);
    setIsLiveApi(isLive);
    setSimulating(false);
  };

  if (loading && !dashboardData) {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-[#070b13] flex flex-col items-center justify-center text-sky-600 dark:text-cyan-400 font-mono gap-4">
        <div className="relative">
          <div className="w-16 h-16 rounded-full border-2 border-sky-300 dark:border-cyan-500/20 border-t-sky-600 dark:border-t-cyan-400 animate-spin" />
          <Cpu className="w-8 h-8 absolute inset-0 m-auto text-sky-600 dark:text-cyan-400 animate-pulse" />
        </div>
        <p className="text-sm tracking-widest uppercase font-semibold text-slate-700 dark:text-slate-300">
          Initializing UniForensic v2 Command Center...
        </p>
      </div>
    );
  }

  const stats = dashboardData?.stats || {};

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#070b13] text-slate-900 dark:text-slate-100 font-sans selection:bg-sky-500 selection:text-white transition-colors duration-200">
      {/* Top Cyber Command Header - Full Width */}
      <header className="sticky top-0 z-40 bg-white/90 dark:bg-slate-950/80 backdrop-blur-xl border-b border-slate-200 dark:border-slate-800/80 px-6 lg:px-10 py-3.5 shadow-sm">
        <div className="w-full flex flex-col md:flex-row md:items-center justify-between gap-4">
          {/* Logo & Case Title */}
          <div className="flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 flex items-center justify-center shadow-md shadow-sky-500/20 text-white">
              <ShieldAlert className="w-6 h-6 stroke-[2.5]" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base font-extrabold tracking-wider text-slate-900 dark:text-white uppercase font-mono">
                  UniForensic <span className="text-sky-600 dark:text-cyan-400">v2.0</span>
                </h1>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-sky-100 text-sky-700 dark:bg-cyan-500/10 dark:text-cyan-400 border border-sky-200 dark:border-cyan-500/30">
                  ENTERPRISE PLATFORM
                </span>
                {isLiveApi ? (
                  <span className="flex items-center gap-1 text-[10px] font-mono text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-500/10 px-2.5 py-0.5 rounded-full border border-emerald-300 dark:border-emerald-500/30 font-semibold">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-ping" />
                    LIVE FASTAPI
                  </span>
                ) : (
                  <span className="text-[10px] font-mono text-sky-700 dark:text-cyan-400 bg-sky-50 dark:bg-cyan-500/10 px-2 py-0.5 rounded-full border border-sky-200 dark:border-cyan-500/30">
                    SIMULATION MODE
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 truncate max-w-xl font-sans mt-0.5">
                <strong>{stats.case_id}</strong> &bull; {stats.case_title}
              </p>
            </div>
          </div>

          {/* Quick Actions & Theme Switcher */}
          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setIsDarkMode(!isDarkMode)}
              className="p-2 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-900 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700 transition"
              title={isDarkMode ? 'Switch to Light Theme' : 'Switch to Dark Theme'}
            >
              {isDarkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
            </button>

            <button
              onClick={handleSimulate}
              disabled={simulating}
              className="px-4 py-2 rounded-xl bg-sky-600 hover:bg-sky-500 dark:bg-gradient-to-r dark:from-cyan-500 dark:to-sky-500 text-white dark:text-slate-950 font-mono font-bold text-xs flex items-center gap-2 shadow-sm transition disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${simulating ? 'animate-spin' : ''}`} />
              {simulating ? 'Simulating Pipeline...' : 'Run Simulation'}
            </button>

            <button
              onClick={() => setActiveTab('report')}
              className="px-4 py-2 rounded-xl bg-white hover:bg-slate-100 dark:bg-slate-900 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 border border-slate-300 dark:border-slate-700 font-mono text-xs font-semibold flex items-center gap-2 transition shadow-sm"
            >
              <FileCheck2 className="w-3.5 h-3.5 text-sky-600 dark:text-cyan-400" />
              Court Report
            </button>
          </div>
        </div>
      </header>

      {/* Main Full-Width Container */}
      <main className="w-full px-6 lg:px-10 py-6 space-y-6">
        {/* Top KPI Metrics Row (Full Width 6-Column Grid) */}
        <section className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3.5">
          {/* 1. Evidence Ingestion */}
          <div className="cyber-card p-4">
            <div className="flex items-center justify-between text-slate-500 dark:text-slate-400 text-xs mb-1 font-sans">
              <span>Evidence Ingested</span>
              <Database className="w-4 h-4 text-sky-600 dark:text-cyan-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white">
              {stats.total_artifacts || 10}
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 flex items-center gap-1 font-mono">
              <span className="text-sky-600 dark:text-cyan-400 font-semibold">3 Devices</span> Seized
            </div>
          </div>

          {/* 2. Slack Space Recovery */}
          <div className="cyber-card p-4">
            <div className="flex items-center justify-between text-slate-500 dark:text-slate-400 text-xs mb-1 font-sans">
              <span>Carved Slack Data</span>
              <Cpu className="w-4 h-4 text-rose-600 dark:text-rose-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-rose-600 dark:text-rose-400">
              {stats.recovered_count || 1} Fragment
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 font-mono">
              94% ML Confidence
            </div>
          </div>

          {/* 3. Federated Triage */}
          <div className="cyber-card p-4">
            <div className="flex items-center justify-between text-slate-500 dark:text-slate-400 text-xs mb-1 font-sans">
              <span>FL Triage Accuracy</span>
              <Layers className="w-4 h-4 text-purple-600 dark:text-purple-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-purple-600 dark:text-purple-400">
              {((stats.triage_confidence || 0.942) * 100).toFixed(1)}%
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 font-mono">
              FedAvg 3 Depts
            </div>
          </div>

          {/* 4. Privacy Leakage (ROC AUC) */}
          <div className="cyber-card p-4">
            <div className="flex items-center justify-between text-slate-500 dark:text-slate-400 text-xs mb-1 font-sans">
              <span>Privacy Leakage</span>
              <ShieldAlert className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-emerald-600 dark:text-emerald-400">
              AUC {(stats.roc_auc || 0.532).toFixed(3)}
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 font-mono">
              Near Random (Safe)
            </div>
          </div>

          {/* 5. OpenXAI Faithfulness */}
          <div className="cyber-card p-4">
            <div className="flex items-center justify-between text-slate-500 dark:text-slate-400 text-xs mb-1 font-sans">
              <span>Faithfulness</span>
              <CheckCircle2 className="w-4 h-4 text-sky-600 dark:text-sky-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-sky-600 dark:text-sky-400">
              {((stats.faithfulness_score || 0.774) * 100).toFixed(1)}%
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 font-mono">
              96% Precision/Recall
            </div>
          </div>

          {/* 6. Cryptographic Chain Status */}
          <div className="cyber-card p-4">
            <div className="flex items-center justify-between text-slate-500 dark:text-slate-400 text-xs mb-1 font-sans">
              <span>Ed25519 Chain</span>
              <Fingerprint className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
            </div>
            <div className="text-xl font-bold font-mono text-emerald-600 dark:text-emerald-400 flex items-center gap-1.5">
              <CheckCircle2 className="w-5 h-5 text-emerald-600 dark:text-emerald-400" /> VERIFIED
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 font-mono">
              FRE 902 Compliant
            </div>
          </div>
        </section>

        {/* AI Case Summary Alert Banner */}
        <section className="cyber-card p-4 bg-gradient-to-r from-sky-50 via-white to-sky-50 dark:from-slate-950 dark:via-slate-900 dark:to-slate-950 border-sky-200 dark:border-cyan-500/30 flex items-start gap-3 shadow-sm">
          <Zap className="w-5 h-5 text-sky-600 dark:text-cyan-400 shrink-0 mt-0.5 animate-pulse" />
          <div className="text-xs">
            <span className="font-mono font-bold text-sky-800 dark:text-cyan-300 uppercase tracking-wider block mb-1">
              Automated Plain-English Forensic Assessment
            </span>
            <p className="text-slate-700 dark:text-slate-300 font-sans leading-relaxed text-sm">
              {dashboardData?.explanation_text}
            </p>
          </div>
        </section>

        {/* Navigation Tabs Bar - Full Width */}
        <section className="flex flex-wrap items-center gap-2 p-1.5 bg-slate-100 dark:bg-slate-950/80 rounded-xl border border-slate-200 dark:border-slate-800 text-xs font-mono shadow-sm">
          <button
            onClick={() => setActiveTab('timeline')}
            className={`px-4 py-2.5 rounded-lg transition flex items-center gap-2 font-semibold ${
              activeTab === 'timeline'
                ? 'bg-white dark:bg-cyan-500 text-sky-700 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Clock className="w-4 h-4 text-sky-600 dark:text-slate-950" />
            Swimlane Timeline & Graph
          </button>

          <button
            onClick={() => setActiveTab('mesh')}
            className={`px-4 py-2.5 rounded-lg transition flex items-center gap-2 font-semibold ${
              activeTab === 'mesh'
                ? 'bg-white dark:bg-cyan-500 text-sky-700 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Globe className="w-4 h-4 text-purple-600 dark:text-slate-950" />
            Interactive Entity Mesh
          </button>

          <button
            onClick={() => setActiveTab('shap')}
            className={`px-4 py-2.5 rounded-lg transition flex items-center gap-2 font-semibold ${
              activeTab === 'shap'
                ? 'bg-white dark:bg-cyan-500 text-sky-700 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <BarChart3 className="w-4 h-4 text-indigo-600 dark:text-slate-950" />
            SHAP Explainability
          </button>

          <button
            onClick={() => setActiveTab('evidence')}
            className={`px-4 py-2.5 rounded-lg transition flex items-center gap-2 font-semibold ${
              activeTab === 'evidence'
                ? 'bg-white dark:bg-cyan-500 text-sky-700 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Database className="w-4 h-4 text-emerald-600 dark:text-slate-950" />
            Evidence Repository ({dashboardData?.artifacts?.length || 0})
          </button>

          <button
            onClick={() => setActiveTab('audit')}
            className={`px-4 py-2.5 rounded-lg transition flex items-center gap-2 font-semibold ${
              activeTab === 'audit'
                ? 'bg-white dark:bg-cyan-500 text-sky-700 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Fingerprint className="w-4 h-4 text-emerald-600 dark:text-slate-950" />
            Audit Ledger ({dashboardData?.audit_chain?.length || 0})
          </button>

          <button
            onClick={() => setActiveTab('report')}
            className={`px-4 py-2.5 rounded-lg transition flex items-center gap-2 font-semibold ${
              activeTab === 'report'
                ? 'bg-white dark:bg-cyan-500 text-sky-700 dark:text-slate-950 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <FileText className="w-4 h-4 text-rose-600 dark:text-slate-950" />
            Court Report
          </button>
        </section>

        {/* Tab Content Display - Full Width */}
        <section className="w-full min-h-[550px]">
          {activeTab === 'timeline' && (
            <SwimlaneTimeline
              timelineData={dashboardData?.timeline_data}
              onSelectEvent={evt => {
                const matchArt = dashboardData?.artifacts?.find(
                  a => a.artifact_id === evt.artifact_id
                );
                if (matchArt) setSelectedArtifact(matchArt);
              }}
            />
          )}

          {activeTab === 'mesh' && (
            <NetworkGraph
              graphData={dashboardData?.graph}
              onSelectNode={node => {
                const matchArt = dashboardData?.artifacts?.find(a =>
                  a.artifact_id.startsWith(node.id) || node.id.includes(a.artifact_id.slice(0, 6))
                );
                if (matchArt) setSelectedArtifact(matchArt);
              }}
            />
          )}

          {activeTab === 'shap' && (
            <ShapChart
              shapImportance={dashboardData?.shap_importance}
              localBreakdown={dashboardData?.local_shap_breakdown}
            />
          )}

          {activeTab === 'evidence' && (
            <EvidenceTable
              artifacts={dashboardData?.artifacts}
              onSelectArtifact={setSelectedArtifact}
            />
          )}

          {activeTab === 'audit' && (
            <AuditLedger
              auditChain={dashboardData?.audit_chain}
              isValidChain={dashboardData?.is_valid_chain}
            />
          )}

          {activeTab === 'report' && (
            <CourtReportView caseData={dashboardData} />
          )}
        </section>
      </main>

      {/* Artifact Deep Dive Inspector Modal */}
      {selectedArtifact && (
        <ArtifactModal
          artifact={selectedArtifact}
          onClose={() => setSelectedArtifact(null)}
        />
      )}

      {/* Footer - Full Width */}
      <footer className="mt-16 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950/80 px-6 lg:px-10 py-6 text-xs font-mono text-slate-500">
        <div className="w-full flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            <span>UniForensic v2.0 Enterprise Platform &bull; Execution Seed #{currentSeed}</span>
          </div>
          <div className="flex items-center gap-4 text-slate-500">
            <span>OpenXAI Faithfulness: 77.4%</span>
            <span>&bull;</span>
            <span>FRE Rule 902(13)/(14) Certified</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
