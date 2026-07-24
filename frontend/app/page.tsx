'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import { Zap, Brain, GitBranch, Cpu, TrendingUp, Play, Loader2, ChevronRight, Star } from 'lucide-react';
import Link from 'next/link';

export default function Home() {
  const router = useRouter();
  const [input, setInput] = useState('');
  const [budget, setBudget] = useState(0.15);
  const [quality, setQuality] = useState(80);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (!input.trim()) return;
    setIsLoading(true);
    setError(null);
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          input: input,
          budget_limit: budget,
          quality_priority: quality / 100,
        }),
      });
      if (!res.ok) throw new Error('Failed to create task');
      const data = await res.json();
      router.push(`/dashboard/${data.task_id}`);
    } catch (err: any) {
      setError(err.message || 'An error occurred');
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
      handleSubmit();
    }
  };

  return (
    <div className="min-h-screen text-af-text font-sans">
      {/* Navbar */}
      <nav className="fixed top-0 w-full glass z-50 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Zap className="text-af-cyan h-6 w-6" />
          <span className="font-bold text-xl gradient-text">AtomicFlow</span>
        </div>
        <div className="flex gap-6">
          <Link href="/dashboard" className="hover:text-af-cyan transition-colors">Dashboard</Link>
          <Link href="/skills" className="hover:text-af-cyan transition-colors">Skills Registry</Link>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="pt-32 pb-20 px-6 max-w-5xl mx-auto flex flex-col items-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-12"
        >
          <h1 className="text-5xl md:text-7xl font-bold mb-6">
            Atomic AI Skills.<br />
            <span className="gradient-text">Dynamic Execution.</span>
          </h1>
          <p className="text-af-muted text-xl max-w-2xl mx-auto">
            Decompose every AI task into atomic skills. Dynamic execution graphs optimized for cost, latency, and accuracy.
          </p>
        </motion.div>

        {/* Task Input Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="w-full glass p-8 mb-16"
        >
          <textarea
            className="w-full bg-af-surface border border-af-border rounded-xl p-4 text-lg focus:outline-none focus:border-af-cyan min-h-[150px] mb-6 resize-none"
            placeholder="Describe your complex task here... (e.g. Analyze these three URLs, extract key claims, and verify them against recent news)"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
          />
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
            <div>
              <label className="flex justify-between text-sm mb-2 text-af-muted">
                <span>Max Budget</span>
                <span className="text-af-cyan">${budget.toFixed(2)}</span>
              </label>
              <input
                type="range"
                min="0.01" max="0.50" step="0.01"
                value={budget}
                onChange={(e) => setBudget(parseFloat(e.target.value))}
                className="w-full accent-af-cyan"
              />
            </div>
            <div>
              <label className="flex justify-between text-sm mb-2 text-af-muted">
                <span>Quality Priority</span>
                <span className="text-af-purple">{quality}%</span>
              </label>
              <input
                type="range"
                min="0" max="100"
                value={quality}
                onChange={(e) => setQuality(parseInt(e.target.value))}
                className="w-full accent-af-purple"
              />
            </div>
          </div>

          {error && <div className="text-af-red mb-4 text-sm">{error}</div>}

          <div className="flex flex-col sm:flex-row justify-between items-center gap-4">
            <div className="flex flex-wrap gap-2">
              {['Data Extraction', 'Code Review', 'Fact Checking', 'Sentiment Analysis'].map((demo) => (
                <button
                  key={demo}
                  onClick={() => setInput(`Perform ${demo.toLowerCase()} on...`)}
                  className="px-3 py-1 text-sm rounded-full bg-af-surface border border-af-border hover:border-af-cyan transition-colors"
                >
                  {demo}
                </button>
              ))}
            </div>
            <button
              onClick={handleSubmit}
              disabled={isLoading || !input.trim()}
              className="px-8 py-3 bg-gradient-to-r from-af-cyan to-af-purple rounded-xl font-bold flex items-center gap-2 hover:opacity-90 disabled:opacity-50 transition-opacity whitespace-nowrap"
            >
              {isLoading ? <Loader2 className="animate-spin w-5 h-5" /> : <Play className="w-5 h-5" />}
              {isLoading ? 'Executing...' : 'Execute Task'}
            </button>
          </div>
        </motion.div>

        {/* Features Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="w-full"
        >
          <h2 className="text-3xl font-bold mb-8 text-center">How It Works</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              { icon: Brain, title: 'Intent Parsing', desc: 'Decomposes intent into atomic skills.' },
              { icon: GitBranch, title: 'Dynamic DAG', desc: 'Builds optimal execution graphs on the fly.' },
              { icon: Cpu, title: 'Model Routing', desc: 'Selects the best model for each atomic skill.' },
              { icon: TrendingUp, title: 'Cost Optimization', desc: 'Balances budget and quality requirements.' },
            ].map((feature, i) => (
              <div key={i} className="glass p-6 text-center glass-hover">
                <div className="w-12 h-12 rounded-full bg-af-surface flex items-center justify-center mx-auto mb-4">
                  <feature.icon className="text-af-cyan w-6 h-6" />
                </div>
                <h3 className="font-bold mb-2">{feature.title}</h3>
                <p className="text-sm text-af-muted">{feature.desc}</p>
              </div>
            ))}
          </div>
        </motion.div>
      </main>
    </div>
  );
}
