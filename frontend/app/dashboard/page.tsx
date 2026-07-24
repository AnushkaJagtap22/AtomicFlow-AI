'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, Activity, DollarSign, Zap, Hash } from 'lucide-react';
import { motion } from 'framer-motion';

export default function DashboardPage() {
  const [tasks, setTasks] = useState<any[]>([]);

  useEffect(() => {
    // Mock fetching tasks
    setTasks([
      { id: 'tsk_123', input: 'Summarize news and translate to Spanish', status: 'completed', cost: '$0.015', tokens: 1200, skills: ['Search', 'Summarize', 'Translate'] },
      { id: 'tsk_124', input: 'Analyze codebase for security flaws', status: 'running', cost: '$0.045', tokens: 4500, skills: ['ReadFiles', 'AnalyzeCode'] },
      { id: 'tsk_125', input: 'Generate hero image for landing page', status: 'failed', cost: '$0.002', tokens: 150, skills: ['GeneratePrompt', 'ImageGen'] },
    ]);
  }, []);

  return (
    <div className="min-h-screen p-6 max-w-6xl mx-auto">
      <header className="flex items-center gap-4 mb-8">
        <Link href="/" className="p-2 glass glass-hover rounded-full">
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <h1 className="text-3xl font-bold gradient-text">Task Dashboard</h1>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        {[
          { icon: Hash, label: 'Total Tasks', value: '1,284', color: 'text-af-cyan' },
          { icon: Activity, label: 'Success Rate', value: '98.5%', color: 'text-af-emerald' },
          { icon: Zap, label: 'Avg Latency', value: '2.4s', color: 'text-af-purple' },
          { icon: DollarSign, label: 'Total Spend', value: '$45.20', color: 'text-af-orange' },
        ].map((stat, i) => (
          <div key={i} className="glass p-6">
            <div className="flex items-center gap-3 mb-2">
              <stat.icon className={`w-5 h-5 ${stat.color}`} />
              <span className="text-af-muted text-sm">{stat.label}</span>
            </div>
            <div className="text-2xl font-bold">{stat.value}</div>
          </div>
        ))}
      </div>

      <div className="glass overflow-hidden">
        <div className="p-6 border-b border-af-border">
          <h2 className="font-bold">Recent Executions</h2>
        </div>
        <div className="divide-y divide-af-border">
          {tasks.map((task) => (
            <Link href={`/dashboard/${task.id}`} key={task.id} className="block hover:bg-af-surface/50 transition-colors p-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`w-2 h-2 rounded-full ${
                    task.status === 'completed' ? 'bg-af-emerald glow-emerald' : 
                    task.status === 'running' ? 'bg-af-orange glow-purple animate-pulse' : 
                    'bg-af-red'
                  }`} />
                  <div>
                    <div className="font-medium mb-1 truncate max-w-md">{task.input}</div>
                    <div className="flex gap-2 text-xs text-af-muted">
                      <span>{task.id}</span>
                      <span>•</span>
                      <span>{task.skills.join(', ')}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-6 text-sm">
                  <div className="text-right">
                    <div className="font-mono text-af-cyan">{task.cost}</div>
                    <div className="text-xs text-af-muted">{task.tokens} tkns</div>
                  </div>
                  <div className={`px-3 py-1 rounded-full text-xs border ${
                    task.status === 'completed' ? 'border-af-emerald text-af-emerald' : 
                    task.status === 'running' ? 'border-af-orange text-af-orange' : 
                    'border-af-red text-af-red'
                  }`}>
                    {task.status.toUpperCase()}
                  </div>
                </div>
              </div>
            </Link>
          ))}
          {tasks.length === 0 && (
            <div className="p-12 text-center text-af-muted">
              No tasks found. <Link href="/" className="text-af-cyan hover:underline">Submit a new task</Link>.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
