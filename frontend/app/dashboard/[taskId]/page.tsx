'use client';
import { useEffect, useState, useMemo, useCallback } from 'react';
import { useParams } from 'next/navigation';
import { ReactFlow, Controls, Background, useNodesState, useEdgesState, MarkerType, Handle, Position } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import dagre from 'dagre';
import { ArrowLeft, CheckCircle2, XCircle, Loader2, Activity, Copy, Check } from 'lucide-react';
import Link from 'next/link';
import { motion } from 'framer-motion';

const CustomNode = ({ data }: any) => {
  const statusColor = data.status === 'completed' ? 'text-af-emerald' : data.status === 'running' ? 'text-af-orange' : data.status === 'failed' ? 'text-af-red' : 'text-af-muted';
  return (
    <div className={`glass p-4 min-w-[200px] border-2 skill-node-${data.status}`}>
      <Handle type="target" position={Position.Left} className="bg-af-muted" />
      <div className="flex justify-between items-center mb-2">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-af-cyan" />
          <span className="font-bold text-sm">{data.label}</span>
        </div>
        {data.status === 'completed' && <CheckCircle2 className="w-4 h-4 text-af-emerald" />}
        {data.status === 'running' && <Loader2 className="w-4 h-4 text-af-orange animate-spin" />}
        {data.status === 'failed' && <XCircle className="w-4 h-4 text-af-red" />}
        {data.status === 'pending' && <Activity className="w-4 h-4 text-af-muted" />}
      </div>
      <div className="text-xs text-af-muted mt-2 space-y-1">
        <div className="flex justify-between"><span>Model:</span><span className="text-af-text">{data.model || '-'}</span></div>
        <div className="flex justify-between"><span>Cost:</span><span className="text-af-cyan">{data.cost || '-'}</span></div>
        <div className="flex justify-between"><span>Latency:</span><span className="text-af-purple">{data.latency || '-'}</span></div>
      </div>
      <Handle type="source" position={Position.Right} className="bg-af-muted" />
    </div>
  );
};

const nodeTypes = { custom: CustomNode };

const getLayoutedElements = (nodes: any[], edges: any[], direction = 'LR') => {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));
  const isHorizontal = direction === 'LR';
  dagreGraph.setGraph({ rankdir: direction, ranksep: 80, nodesep: 50 });
  
  nodes.forEach((node) => dagreGraph.setNode(node.id, { width: 220, height: 120 }));
  edges.forEach((edge) => dagreGraph.setEdge(edge.source, edge.target));
  
  dagre.layout(dagreGraph);
  
  const layoutedNodes = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    return {
      ...node,
      position: {
        x: nodeWithPosition.x - 110,
        y: nodeWithPosition.y - 60,
      },
    };
  });
  return { nodes: layoutedNodes, edges };
};

export default function TaskDashboard() {
  const params = useParams();
  const taskId = params.taskId as string;
  
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [status, setStatus] = useState('running');
  const [copied, setCopied] = useState(false);
  const [logs, setLogs] = useState<any[]>([]);

  // Mock initial setup
  useEffect(() => {
    const initialNodes = [
      { id: '1', type: 'custom', data: { label: 'IntentParser', status: 'completed', model: 'claude-3-haiku', cost: '$0.001', latency: '400ms' }, position: { x: 0, y: 0 } },
      { id: '2', type: 'custom', data: { label: 'WebSearch', status: 'running', model: 'gpt-4o-mini', cost: '-', latency: '-' }, position: { x: 0, y: 0 } },
      { id: '3', type: 'custom', data: { label: 'Summarizer', status: 'pending', model: '-', cost: '-', latency: '-' }, position: { x: 0, y: 0 } },
    ];
    const initialEdges = [
      { id: 'e1-2', source: '1', target: '2', animated: true, style: { stroke: '#F59E0B' }, markerEnd: { type: MarkerType.ArrowClosed, color: '#F59E0B' } },
      { id: 'e2-3', source: '2', target: '3', animated: false, style: { stroke: '#1E2A3B' }, markerEnd: { type: MarkerType.ArrowClosed, color: '#1E2A3B' } },
    ];
    const { nodes: layoutedNodes, edges: layoutedEdges } = getLayoutedElements(initialNodes, initialEdges);
    setNodes(layoutedNodes);
    setEdges(layoutedEdges);

    // Simulate completion
    setTimeout(() => {
      const updatedNodes = initialNodes.map(n => 
        n.id === '2' ? { ...n, data: { ...n.data, status: 'completed', cost: '$0.005', latency: '1.2s' } } :
        n.id === '3' ? { ...n, data: { ...n.data, status: 'completed', model: 'gpt-4o', cost: '$0.01', latency: '2.1s' } } : n
      );
      const updatedEdges = initialEdges.map(e => ({
        ...e, animated: false, style: { stroke: '#10B981' }, markerEnd: { type: MarkerType.ArrowClosed, color: '#10B981' }
      }));
      const { nodes: finalNodes, edges: finalEdges } = getLayoutedElements(updatedNodes, updatedEdges);
      setNodes(finalNodes);
      setEdges(finalEdges);
      setStatus('completed');
    }, 4000);
  }, []);

  const copyResult = () => {
    navigator.clipboard.writeText('Final compiled output result here...');
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="h-screen flex flex-col bg-af-bg text-af-text">
      {/* Header */}
      <header className="glass m-4 p-4 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-4">
          <Link href="/dashboard" className="p-2 hover:bg-af-surface rounded-full transition-colors"><ArrowLeft className="w-5 h-5" /></Link>
          <div className="font-mono text-sm bg-af-surface px-3 py-1 rounded-md border border-af-border">Task: {taskId}</div>
          <div className="flex items-center gap-2 px-3 py-1 rounded-full border border-af-border bg-af-surface">
            <div className={`w-2 h-2 rounded-full ${status === 'running' ? 'bg-af-orange animate-pulse' : 'bg-af-emerald'}`} />
            <span className="text-sm capitalize">{status}</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex-1 flex gap-4 p-4 pt-0 overflow-hidden">
        {/* Left Panel - Graph */}
        <div className="flex-[2] glass relative overflow-hidden rounded-xl border border-af-border">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            fitView
            proOptions={{ hideAttribution: true }}
          >
            <Background color="#1E2A3B" gap={16} />
            <Controls className="react-flow__controls" />
          </ReactFlow>
        </div>

        {/* Right Panel - Feed */}
        <div className="flex-1 flex flex-col gap-4">
          <div className="glass flex-1 p-4 flex flex-col">
            <h3 className="font-bold mb-4">Execution Feed</h3>
            <div className="flex-1 overflow-y-auto space-y-3">
              {nodes.filter(n => n.data.status === 'completed').map((node) => (
                <div key={node.id} className="p-3 bg-af-surface rounded-lg border border-af-border text-sm">
                  <div className="flex justify-between items-center mb-1">
                    <span className="font-bold text-af-cyan">{node.data.label}</span>
                    <span className="text-af-emerald flex items-center gap-1"><CheckCircle2 className="w-3 h-3"/> Done</span>
                  </div>
                  <div className="text-af-muted flex justify-between">
                    <span>{node.data.model}</span>
                    <span>{node.data.latency} • {node.data.cost}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Result Panel */}
      {status === 'completed' && (
        <motion.div 
          initial={{ y: 100, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          className="glass m-4 p-6 shrink-0 border-af-emerald/30 shadow-glow-emerald"
        >
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-bold text-lg">Final Result</h3>
            <button onClick={copyResult} className="flex items-center gap-2 px-3 py-1 bg-af-surface rounded-md hover:bg-af-border transition-colors">
              {copied ? <Check className="w-4 h-4 text-af-emerald" /> : <Copy className="w-4 h-4" />}
              {copied ? 'Copied' : 'Copy'}
            </button>
          </div>
          <div className="p-4 bg-af-surface rounded-lg font-mono text-sm border border-af-border">
            Final compiled output result here...
          </div>
        </motion.div>
      )}
    </div>
  );
}
