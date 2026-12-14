import React, { useState, useMemo } from 'react';
import { Clock, Smartphone, Monitor, Radio, Link2, Eye, Filter, Zap, Info, ChevronRight } from 'lucide-react';
import { formatContent } from '../utils/formatters';

export default function SwimlaneTimeline({ timelineData, onSelectEvent }) {
  const [selectedDevice, setSelectedDevice] = useState('ALL');
  const [selectedChainOnly, setSelectedChainOnly] = useState(false);
  const [hoveredEvent, setHoveredEvent] = useState(null);
  const [showConnectionArcs, setShowConnectionArcs] = useState(true);

  const rawEvents = timelineData?.events || [];
  const eventChains = timelineData?.event_chains || [];

  // Parse timestamps and compute min/max time
  const { events, minTime, maxTime, timeSpan } = useMemo(() => {
    if (!rawEvents.length) return { events: [], minTime: 0, maxTime: 0, timeSpan: 1 };
    
    const parsed = rawEvents.map(e => ({
      ...e,
      dateObj: new Date(e.timestamp),
      timeVal: new Date(e.timestamp).getTime()
    })).sort((a, b) => a.timeVal - b.timeVal);

    const minT = parsed[0].timeVal;
    const maxT = parsed[parsed.length - 1].timeVal;
    const span = Math.max(maxT - minT, 1000 * 60 * 10); // at least 10 minutes

    return { events: parsed, minTime: minT, maxTime: maxT, timeSpan: span };
  }, [rawEvents]);

  // Swimlanes definitions
  const lanes = [
    { id: 'ANDROID', name: 'Pixel 7 Pro (Android 14)', icon: <Smartphone className="w-4 h-4 text-sky-600 dark:text-cyan-400" />, color: '#0284c7', y: 70 },
    { id: 'WINDOWS', name: 'Investigator Workstation (Windows 11)', icon: <Monitor className="w-4 h-4 text-purple-600 dark:text-purple-400" />, color: '#9333ea', y: 170 },
    { id: 'ALEXA_IOT', name: 'Echo Dot 5th Gen (Alexa IoT Hub)', icon: <Radio className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />, color: '#059669', y: 270 }
  ];

  const laneMap = { ANDROID: 70, WINDOWS: 170, ALEXA_IOT: 270 };

  // Calculate coordinates for SVG graph
  const graphWidth = 1000;
  const paddingX = 70;
  const usableWidth = graphWidth - paddingX * 2;

  const eventPositions = useMemo(() => {
    return events.map(evt => {
      const progress = (evt.timeVal - minTime) / timeSpan;
      const x = paddingX + progress * usableWidth;
      const y = laneMap[evt.device_type] || 70;
      return { ...evt, x, y };
    });
  }, [events, minTime, timeSpan, usableWidth]);

  // Filtered list for cards
  const filteredEvents = events.filter(e => {
    if (selectedDevice !== 'ALL' && e.device_type !== selectedDevice) return false;
    if (selectedChainOnly) {
      const chainedIds = new Set(eventChains.flatMap(c => c.artifacts));
      if (!chainedIds.has(e.artifact_id)) return false;
    }
    return true;
  });

  return (
    <div className="space-y-6 w-full">
      {/* Visual Swimlane Graph Card */}
      <div className="cyber-card p-6 w-full">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 mb-4">
          <div>
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-sky-100 text-sky-700 dark:bg-cyan-500/10 dark:text-cyan-400">
                <Clock className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white tracking-wide">
                  Visual Multi-Device Chronological Swimlane Graph
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  Interactive 2D spatio-temporal map connecting multi-device events and carved data fragments
                </p>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setShowConnectionArcs(!showConnectionArcs)}
              className={`px-3 py-1.5 rounded-lg text-xs font-mono font-medium border transition flex items-center gap-1.5 shadow-sm ${
                showConnectionArcs
                  ? 'bg-sky-50 dark:bg-cyan-500/20 text-sky-700 dark:text-cyan-300 border-sky-300 dark:border-cyan-500/50'
                  : 'bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-400 border-slate-200 dark:border-slate-800'
              }`}
            >
              <Zap className="w-3.5 h-3.5 text-amber-500" />
              Correlation Links: {showConnectionArcs ? 'ON' : 'OFF'}
            </button>

            <button
              onClick={() => setSelectedChainOnly(!selectedChainOnly)}
              className={`px-3 py-1.5 rounded-lg text-xs font-mono font-medium border transition flex items-center gap-1.5 shadow-sm ${
                selectedChainOnly
                  ? 'bg-rose-50 dark:bg-rose-500/20 text-rose-700 dark:text-rose-300 border-rose-300 dark:border-rose-500/50'
                  : 'bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-400 border-slate-200 dark:border-slate-800'
              }`}
            >
              <Link2 className="w-3.5 h-3.5 text-rose-500" />
              Event Chain Only ({eventChains.length})
            </button>
          </div>
        </div>

        {/* 2D SVG Swimlane Interactive Canvas */}
        <div className="relative w-full overflow-x-auto bg-slate-50 dark:bg-slate-950/80 rounded-xl border border-slate-200 dark:border-slate-800/80 p-2 shadow-inner">
          <svg
            viewBox={`0 0 ${graphWidth} 340`}
            className="w-full min-w-[850px] h-72 select-none"
          >
            {/* Background Lane Bands */}
            <rect x="0" y="25" width={graphWidth} height="90" fill="currentColor" className="text-sky-500/[0.04] dark:text-sky-500/[0.06]" />
            <rect x="0" y="125" width={graphWidth} height="90" fill="currentColor" className="text-purple-500/[0.04] dark:text-purple-500/[0.06]" />
            <rect x="0" y="225" width={graphWidth} height="90" fill="currentColor" className="text-emerald-500/[0.04] dark:text-emerald-500/[0.06]" />

            {/* Lane Dividing Lines */}
            <line x1="0" y1="25" x2={graphWidth} y2="25" stroke="currentColor" className="text-slate-200 dark:text-slate-800" strokeDasharray="4 4" />
            <line x1="0" y1="125" x2={graphWidth} y2="125" stroke="currentColor" className="text-slate-200 dark:text-slate-800" strokeDasharray="4 4" />
            <line x1="0" y1="225" x2={graphWidth} y2="225" stroke="currentColor" className="text-slate-200 dark:text-slate-800" strokeDasharray="4 4" />
            <line x1="0" y1="315" x2={graphWidth} y2="315" stroke="currentColor" className="text-slate-200 dark:text-slate-800" strokeDasharray="4 4" />

            {/* Lane Labels on Left */}
            <text x="18" y="65" className="fill-sky-700 dark:fill-sky-400 font-mono text-[11px] font-bold">ANDROID LANE</text>
            <text x="18" y="78" className="fill-slate-500 dark:fill-slate-400 font-sans text-[10px]">Pixel 7 Pro</text>

            <text x="18" y="165" className="fill-purple-700 dark:fill-purple-400 font-mono text-[11px] font-bold">WINDOWS LANE</text>
            <text x="18" y="178" className="fill-slate-500 dark:fill-slate-400 font-sans text-[10px]">Workstation PC</text>

            <text x="18" y="265" className="fill-emerald-700 dark:fill-emerald-400 font-mono text-[11px] font-bold">ALEXA IOT LANE</text>
            <text x="18" y="278" className="fill-slate-500 dark:fill-slate-400 font-sans text-[10px]">Echo Dot 5th Gen</text>

            {/* Time Horizontal Axis & Ticks */}
            {[0, 0.25, 0.5, 0.75, 1].map((pct, i) => {
              const tickTimeVal = minTime + pct * timeSpan;
              const tickTimeStr = new Date(tickTimeVal).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
              const xPos = paddingX + pct * usableWidth;

              return (
                <g key={i}>
                  <line x1={xPos} y1="25" x2={xPos} y2="315" stroke="currentColor" className="text-slate-200 dark:text-slate-800/60" strokeDasharray="2 4" />
                  <text x={xPos} y="16" textAnchor="middle" className="fill-slate-500 dark:fill-slate-400 font-mono text-[10px] font-semibold">
                    {tickTimeStr} UTC
                  </text>
                </g>
              );
            })}

            {/* Cross-Device Bezier Connection Curves */}
            {showConnectionArcs && eventPositions.map((evt, idx) => {
              if (idx >= eventPositions.length - 1) return null;
              const nextEvt = eventPositions[idx + 1];
              // Only draw link if different devices or within chain
              if (evt.y === nextEvt.y) return null;

              const midX = (evt.x + nextEvt.x) / 2;
              const pathD = `M ${evt.x} ${evt.y} C ${midX} ${evt.y}, ${midX} ${nextEvt.y}, ${nextEvt.x} ${nextEvt.y}`;

              return (
                <g key={`arc-${idx}`}>
                  <path
                    d={pathD}
                    fill="none"
                    stroke="#f43f5e"
                    strokeWidth="2"
                    strokeDasharray="4 3"
                    className="opacity-70 dark:opacity-80"
                  />
                  <circle cx={midX} cy={(evt.y + nextEvt.y) / 2} r="3" fill="#f43f5e" />
                </g>
              );
            })}

            {/* Event Plotted Nodes */}
            {eventPositions.map(evt => {
              const isHovered = hoveredEvent?.artifact_id === evt.artifact_id;
              const color = evt.is_recovered
                ? '#f43f5e'
                : evt.device_type === 'ANDROID'
                ? '#0284c7'
                : evt.device_type === 'WINDOWS'
                ? '#9333ea'
                : '#059669';

              return (
                <g
                  key={evt.artifact_id}
                  onClick={() => onSelectEvent && onSelectEvent(evt)}
                  onMouseEnter={() => setHoveredEvent(evt)}
                  onMouseLeave={() => setHoveredEvent(null)}
                  className="cursor-pointer transition-transform"
                >
                  {/* Outer Pulsing Ring for Carved Slack Fragment */}
                  {evt.is_recovered && (
                    <circle
                      cx={evt.x}
                      cy={evt.y}
                      r="16"
                      fill="none"
                      stroke="#f43f5e"
                      strokeWidth="2"
                      className="animate-ping opacity-75"
                    />
                  )}

                  {/* Highlight Glow Ring */}
                  {isHovered && (
                    <circle
                      cx={evt.x}
                      cy={evt.y}
                      r="18"
                      fill={color}
                      className="opacity-20"
                    />
                  )}

                  {/* Main Node Circle */}
                  <circle
                    cx={evt.x}
                    cy={evt.y}
                    r={isHovered ? '11' : '8'}
                    fill={color}
                    stroke="#ffffff"
                    strokeWidth="2.5"
                    className="shadow-md"
                  />

                  {/* Type Label Tag above Node */}
                  <text
                    x={evt.x}
                    y={evt.y - 12}
                    textAnchor="middle"
                    className="font-mono text-[9px] font-bold fill-slate-700 dark:fill-slate-300 pointer-events-none select-none"
                  >
                    {evt.artifact_type.slice(0, 10)}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        {/* Hovered Event Quick Tooltip */}
        {hoveredEvent && (
          <div className="mt-3 p-3 bg-white dark:bg-slate-900 border border-sky-300 dark:border-cyan-500/50 rounded-xl shadow-lg flex items-center justify-between gap-4 font-mono text-xs animate-fade-in">
            <div className="flex items-center gap-3">
              <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                hoveredEvent.is_recovered ? 'bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-300' : 'bg-sky-100 text-sky-700 dark:bg-cyan-500/20 dark:text-cyan-300'
              }`}>
                {hoveredEvent.is_recovered ? 'CARVED SLACK SPACE' : hoveredEvent.device_type}
              </span>
              <span className="font-bold text-slate-800 dark:text-slate-100">{hoveredEvent.artifact_type}</span>
              <span className="text-slate-600 dark:text-slate-400 font-sans truncate max-w-lg">
                {hoveredEvent.content_summary || formatContent(hoveredEvent.content)}
              </span>
            </div>
            <div className="text-right shrink-0">
              <span className="text-slate-500 text-[10px] block">TIMESTAMP</span>
              <strong className="text-sky-600 dark:text-cyan-400">{new Date(hoveredEvent.timestamp).toLocaleTimeString()} UTC</strong>
            </div>
          </div>
        )}
      </div>

      {/* Detailed Chronological Event Cards List */}
      <div className="cyber-card p-6 w-full">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <h4 className="text-base font-bold text-slate-900 dark:text-white">
              Chronological Event Stream
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Sequence of {filteredEvents.length} events ordered chronologically
            </p>
          </div>

          <div className="flex bg-slate-100 dark:bg-slate-950 p-1 rounded-lg border border-slate-200 dark:border-slate-800 text-xs font-mono">
            {['ALL', 'ANDROID', 'WINDOWS', 'ALEXA_IOT'].map(dev => (
              <button
                key={dev}
                onClick={() => setSelectedDevice(dev)}
                className={`px-3 py-1 rounded-md transition font-medium ${
                  selectedDevice === dev
                    ? 'bg-sky-600 text-white dark:bg-cyan-500 dark:text-slate-950 font-bold shadow-sm'
                    : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                {dev.replace('_IOT', '')}
              </button>
            ))}
          </div>
        </div>

        <div className="relative pl-6 border-l-2 border-slate-200 dark:border-slate-800 space-y-4">
          {filteredEvents.map(evt => {
            const timeStr = new Date(evt.timestamp).toLocaleTimeString([], {
              hour: '2-digit',
              minute: '2-digit',
              second: '2-digit',
            });

            return (
              <div
                key={evt.artifact_id}
                onClick={() => onSelectEvent && onSelectEvent(evt)}
                className="relative group cursor-pointer"
              >
                {/* Pin Node on Vertical Line */}
                <div
                  className={`absolute -left-[31px] top-3 w-4 h-4 rounded-full border-2 border-white dark:border-slate-950 transition-transform group-hover:scale-125 ${
                    evt.is_recovered
                      ? 'bg-rose-500 shadow-[0_0_8px_rgba(244,63,94,0.6)]'
                      : evt.device_type === 'ANDROID'
                      ? 'bg-sky-600 dark:bg-cyan-400 shadow-[0_0_8px_rgba(2,132,199,0.5)]'
                      : evt.device_type === 'WINDOWS'
                      ? 'bg-purple-600 dark:bg-purple-400 shadow-[0_0_8px_rgba(147,51,234,0.5)]'
                      : 'bg-emerald-600 dark:bg-emerald-400 shadow-[0_0_8px_rgba(5,150,105,0.5)]'
                  }`}
                />

                <div className="bg-slate-50 dark:bg-slate-900/80 hover:bg-white dark:hover:bg-slate-850 border border-slate-200 dark:border-slate-800 hover:border-sky-400 dark:hover:border-cyan-500/40 rounded-xl p-4 transition shadow-sm">
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded text-[11px] font-mono font-medium border bg-white dark:bg-slate-950 border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300">
                        {evt.device_type}
                      </span>
                      <span className="font-mono text-xs font-semibold text-slate-900 dark:text-slate-200">
                        {evt.artifact_type}
                      </span>
                      {evt.is_recovered && (
                        <span className="px-2 py-0.5 bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-300 border border-rose-300 dark:border-rose-500/40 rounded text-[10px] font-mono font-bold animate-pulse">
                          CARVED SLACK SPACE ({((evt.confidence || 0.94) * 100).toFixed(0)}%)
                        </span>
                      )}
                    </div>
                    <span className="text-xs font-mono font-bold text-sky-600 dark:text-cyan-400">
                      {timeStr} UTC
                    </span>
                  </div>

                  <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed font-sans">
                    {evt.content_summary || formatContent(evt.content)}
                  </p>

                  <div className="mt-2.5 pt-2 border-t border-slate-200 dark:border-slate-800/60 flex items-center justify-between text-[11px] text-slate-500 font-mono">
                    <span>Artifact ID: <code className="text-slate-700 dark:text-slate-400">{evt.artifact_id}</code></span>
                    <span className="flex items-center gap-1 text-sky-600 dark:text-cyan-400 group-hover:underline">
                      <Eye className="w-3.5 h-3.5" /> Inspect full payload <ChevronRight className="w-3 h-3" />
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
