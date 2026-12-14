import React, { useEffect, useRef, useState } from 'react';
import { ZoomIn, ZoomOut, RotateCcw, Filter, Globe } from 'lucide-react';

export default function NetworkGraph({ graphData, onSelectNode }) {
  const containerRef = useRef(null);
  const canvasRef = useRef(null);
  const [nodes, setNodes] = useState([]);
  const [links, setLinks] = useState([]);
  const [hoveredNode, setHoveredNode] = useState(null);
  const [selectedNodeId, setSelectedNodeId] = useState(null);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragNode, setDragNode] = useState(null);
  const [lastMousePos, setLastMousePos] = useState({ x: 0, y: 0 });
  const [filters, setFilters] = useState({ device: true, artifact: true, entity: true });

  // Handle dynamic canvas sizing to full container width
  useEffect(() => {
    function updateDimensions() {
      if (containerRef.current && canvasRef.current) {
        canvasRef.current.width = containerRef.current.clientWidth || 1200;
        canvasRef.current.height = 560;
      }
    }
    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  // Initialize node positions
  useEffect(() => {
    if (!graphData || !graphData.nodes) return;

    const width = containerRef.current?.clientWidth || 1200;
    const height = 560;
    const centerX = width / 2;
    const centerY = height / 2;

    const initializedNodes = graphData.nodes.map((n, i) => {
      let angle = (i / graphData.nodes.length) * 2 * Math.PI;
      let radius = n.type === 'device' ? 120 : n.type === 'artifact' ? 220 : 310;
      const x = centerX + radius * Math.cos(angle) + (Math.random() - 0.5) * 40;
      const y = centerY + radius * Math.sin(angle) + (Math.random() - 0.5) * 40;

      return {
        ...n,
        x,
        y,
        radius: n.type === 'device' ? 26 : n.type === 'artifact' ? 18 : 14,
        color:
          n.type === 'device'
            ? '#0284c7' // Blue/Cyan
            : n.type === 'artifact'
            ? '#8b5cf6' // Violet
            : '#059669', // Emerald
      };
    });

    setNodes(initializedNodes);
    setLinks(graphData.links || []);
  }, [graphData]);

  // Canvas drawing loop
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;

    const isDarkMode = document.documentElement.classList.contains('dark');

    ctx.clearRect(0, 0, width, height);
    ctx.save();
    ctx.translate(pan.x, pan.y);
    ctx.scale(zoom, zoom);

    // Subtle background grid
    ctx.strokeStyle = isDarkMode ? 'rgba(30, 41, 59, 0.4)' : 'rgba(226, 232, 240, 0.8)';
    ctx.lineWidth = 0.5;
    const gridSize = 40;
    for (let x = -width; x < width * 2; x += gridSize) {
      ctx.beginPath();
      ctx.moveTo(x, -height);
      ctx.lineTo(x, height * 2);
      ctx.stroke();
    }
    for (let y = -height; y < height * 2; y += gridSize) {
      ctx.beginPath();
      ctx.moveTo(-width, y);
      ctx.lineTo(width * 2, y);
      ctx.stroke();
    }

    const nodeMap = new Map(nodes.map(n => [n.id, n]));

    // Draw Links
    links.forEach(link => {
      const source = nodeMap.get(link.source);
      const target = nodeMap.get(link.target);
      if (!source || !target) return;
      if (!filters[source.type] || !filters[target.type]) return;

      const isHighlighted =
        hoveredNode && (hoveredNode.id === source.id || hoveredNode.id === target.id);

      ctx.beginPath();
      ctx.moveTo(source.x, source.y);
      ctx.lineTo(target.x, target.y);

      if (link.relation === 'CROSS_DEVICE_CORRELATION' || link.relation === 'CORRELATED_LINK') {
        ctx.strokeStyle = isHighlighted ? '#e11d48' : isDarkMode ? 'rgba(244, 63, 94, 0.6)' : 'rgba(225, 29, 72, 0.5)';
        ctx.lineWidth = isHighlighted ? 3 : 2;
        ctx.setLineDash([5, 5]);
      } else {
        ctx.strokeStyle = isHighlighted
          ? '#0284c7'
          : isDarkMode
          ? 'rgba(100, 116, 139, 0.4)'
          : 'rgba(148, 163, 184, 0.6)';
        ctx.lineWidth = isHighlighted ? 2.5 : 1.2;
        ctx.setLineDash([]);
      }
      ctx.stroke();
      ctx.setLineDash([]);

      if (isHighlighted || link.similarity) {
        const midX = (source.x + target.x) / 2;
        const midY = (source.y + target.y) / 2;
        ctx.fillStyle = link.similarity ? '#e11d48' : isDarkMode ? '#cbd5e1' : '#475569';
        ctx.font = 'bold 10px JetBrains Mono, monospace';
        ctx.textAlign = 'center';
        const label = link.similarity ? `Corr: ${(link.similarity * 100).toFixed(0)}%` : link.relation;
        ctx.fillText(label, midX, midY - 4);
      }
    });

    // Draw Nodes
    nodes.forEach(node => {
      if (!filters[node.type]) return;

      const isHovered = hoveredNode && hoveredNode.id === node.id;
      const isSelected = selectedNodeId === node.id;

      // Outer glow for hovered or selected
      if (isHovered || isSelected) {
        ctx.beginPath();
        ctx.arc(node.x, node.y, node.radius + 8, 0, Math.PI * 2);
        ctx.fillStyle = isSelected ? 'rgba(2, 132, 199, 0.25)' : 'rgba(139, 92, 246, 0.2)';
        ctx.fill();
      }

      // Main Node Circle
      ctx.beginPath();
      ctx.arc(node.x, node.y, node.radius, 0, Math.PI * 2);
      ctx.fillStyle = node.color;
      ctx.shadowColor = node.color;
      ctx.shadowBlur = isHovered || isSelected ? 12 : 3;
      ctx.fill();
      ctx.shadowBlur = 0;

      // Inner border
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = isDarkMode ? '#0f172a' : '#ffffff';
      ctx.stroke();

      // Node label
      ctx.fillStyle = isDarkMode
        ? isHovered || isSelected ? '#ffffff' : '#cbd5e1'
        : isHovered || isSelected ? '#0f172a' : '#334155';
      ctx.font = node.type === 'device' ? 'bold 12px Inter, sans-serif' : '11px Inter, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(node.label, node.x, node.y + node.radius + 15);

      // Node badge text inside
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 10px JetBrains Mono, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const badge = node.type === 'device' ? 'DEV' : node.type === 'artifact' ? 'ART' : 'ENT';
      ctx.fillText(badge, node.x, node.y);
    });

    ctx.restore();
  }, [nodes, links, hoveredNode, selectedNodeId, zoom, pan, filters]);

  // Mouse handlers for dragging & zooming
  const handleMouseDown = e => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const mouseX = (e.clientX - rect.left - pan.x) / zoom;
    const mouseY = (e.clientY - rect.top - pan.y) / zoom;

    const clickedNode = nodes.find(n => {
      if (!filters[n.type]) return false;
      const dist = Math.hypot(n.x - mouseX, n.y - mouseY);
      return dist <= n.radius + 4;
    });

    if (clickedNode) {
      setDragNode(clickedNode);
      setSelectedNodeId(clickedNode.id);
      if (onSelectNode) onSelectNode(clickedNode);
    } else {
      setIsDragging(true);
      setLastMousePos({ x: e.clientX, y: e.clientY });
    }
  };

  const handleMouseMove = e => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const mouseX = (e.clientX - rect.left - pan.x) / zoom;
    const mouseY = (e.clientY - rect.top - pan.y) / zoom;

    if (dragNode) {
      setNodes(prev =>
        prev.map(n => (n.id === dragNode.id ? { ...n, x: mouseX, y: mouseY } : n))
      );
    } else if (isDragging) {
      const dx = e.clientX - lastMousePos.x;
      const dy = e.clientY - lastMousePos.y;
      setPan(prev => ({ x: prev.x + dx, y: prev.y + dy }));
      setLastMousePos({ x: e.clientX, y: e.clientY });
    } else {
      const found = nodes.find(n => {
        if (!filters[n.type]) return false;
        return Math.hypot(n.x - mouseX, n.y - mouseY) <= n.radius + 4;
      });
      setHoveredNode(found || null);
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
    setDragNode(null);
  };

  const handleWheel = e => {
    e.preventDefault();
    const zoomFactor = e.deltaY < 0 ? 1.1 : 0.9;
    setZoom(prev => Math.min(Math.max(prev * zoomFactor, 0.4), 3));
  };

  return (
    <div ref={containerRef} className="relative w-full h-[560px] bg-slate-50 dark:bg-slate-950/90 rounded-2xl border border-slate-200 dark:border-slate-800 overflow-hidden shadow-sm">
      <canvas
        ref={canvasRef}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onWheel={handleWheel}
        className="w-full h-full cursor-grab active:cursor-grabbing"
      />

      {/* Floating Toolbar Controls */}
      <div className="absolute top-4 right-4 flex items-center gap-2 bg-white/90 dark:bg-slate-900/90 backdrop-blur-md px-3.5 py-2 rounded-xl border border-slate-200 dark:border-slate-700 shadow-md text-xs font-mono">
        <button
          onClick={() => setZoom(z => Math.min(z * 1.2, 3))}
          className="p-1 text-slate-500 hover:text-sky-600 dark:hover:text-cyan-400 transition"
          title="Zoom In"
        >
          <ZoomIn className="w-4 h-4" />
        </button>
        <button
          onClick={() => setZoom(z => Math.max(z * 0.8, 0.4))}
          className="p-1 text-slate-500 hover:text-sky-600 dark:hover:text-cyan-400 transition"
          title="Zoom Out"
        >
          <ZoomOut className="w-4 h-4" />
        </button>
        <button
          onClick={() => { setZoom(1); setPan({ x: 0, y: 0 }); }}
          className="p-1 text-slate-500 hover:text-sky-600 dark:hover:text-cyan-400 transition"
          title="Reset View"
        >
          <RotateCcw className="w-4 h-4" />
        </button>
        <div className="h-4 w-px bg-slate-200 dark:bg-slate-700 mx-1" />
        <span className="text-sky-600 dark:text-cyan-400 font-bold">{Math.round(zoom * 100)}%</span>
      </div>

      {/* Filter Toggles */}
      <div className="absolute bottom-4 left-4 flex flex-wrap items-center gap-2 bg-white/90 dark:bg-slate-900/90 backdrop-blur-md px-3.5 py-2 rounded-xl border border-slate-200 dark:border-slate-700 shadow-md text-xs">
        <span className="text-slate-500 flex items-center gap-1 font-mono uppercase tracking-wider text-[11px] mr-1">
          <Filter className="w-3.5 h-3.5 text-sky-600 dark:text-cyan-400" /> Filter:
        </span>
        <button
          onClick={() => setFilters(f => ({ ...f, device: !f.device }))}
          className={`px-3 py-1 rounded-md font-mono transition flex items-center gap-1.5 border ${
            filters.device
              ? 'bg-sky-50 dark:bg-cyan-500/20 text-sky-700 dark:text-cyan-300 border-sky-300 dark:border-cyan-500/50 font-bold'
              : 'bg-slate-100 dark:bg-slate-800 text-slate-400 border-slate-200 dark:border-slate-700'
          }`}
        >
          <span className="w-2 h-2 rounded-full bg-sky-600 dark:bg-cyan-400 inline-block" /> Devices
        </button>
        <button
          onClick={() => setFilters(f => ({ ...f, artifact: !f.artifact }))}
          className={`px-3 py-1 rounded-md font-mono transition flex items-center gap-1.5 border ${
            filters.artifact
              ? 'bg-purple-50 dark:bg-purple-500/20 text-purple-700 dark:text-purple-300 border-purple-300 dark:border-purple-500/50 font-bold'
              : 'bg-slate-100 dark:bg-slate-800 text-slate-400 border-slate-200 dark:border-slate-700'
          }`}
        >
          <span className="w-2 h-2 rounded-full bg-purple-600 dark:bg-purple-400 inline-block" /> Artifacts
        </button>
        <button
          onClick={() => setFilters(f => ({ ...f, entity: !f.entity }))}
          className={`px-3 py-1 rounded-md font-mono transition flex items-center gap-1.5 border ${
            filters.entity
              ? 'bg-emerald-50 dark:bg-emerald-500/20 text-emerald-700 dark:text-emerald-300 border-emerald-300 dark:border-emerald-500/50 font-bold'
              : 'bg-slate-100 dark:bg-slate-800 text-slate-400 border-slate-200 dark:border-slate-700'
          }`}
        >
          <span className="w-2 h-2 rounded-full bg-emerald-600 dark:bg-emerald-400 inline-block" /> Entities
        </button>
      </div>

      {/* Legend & Instructions */}
      <div className="absolute top-4 left-4 pointer-events-none bg-white/90 dark:bg-slate-900/80 backdrop-blur-sm px-3.5 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 text-xs shadow-sm">
        <div className="flex items-center gap-2 text-sky-600 dark:text-cyan-400 font-bold mb-0.5">
          <Globe className="w-4 h-4" /> Cross-Device Correlation Mesh
        </div>
        <p className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">
          Drag nodes &bull; Scroll to zoom &bull; Click to inspect artifact
        </p>
      </div>
    </div>
  );
}
