'use client';
import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import Link from 'next/link';
import { ArrowLeft, Search, Code, FileText, Image as ImageIcon, Database, Globe } from 'lucide-react';

const mockSkills = [
  { id: 'web_search', name: 'Web Search', category: 'data', version: '1.2', desc: 'Searches the web for recent info', cost: '$0.005', latency: '2s' },
  { id: 'summarize', name: 'Summarization', category: 'nlp', version: '2.0', desc: 'Summarizes text compactly', cost: '$0.001', latency: '800ms' },
  { id: 'extract_entities', name: 'Entity Extraction', category: 'nlp', version: '1.1', desc: 'Extracts names, dates, places', cost: '$0.001', latency: '600ms' },
  { id: 'image_gen', name: 'Image Generation', category: 'vision', version: '1.0', desc: 'Generates images from text', cost: '$0.02', latency: '5s' },
  { id: 'code_review', name: 'Code Review', category: 'code', version: '1.5', desc: 'Reviews code for bugs & style', cost: '$0.01', latency: '3s' },
  { id: 'sql_query', name: 'SQL Query Gen', category: 'data', version: '1.0', desc: 'Generates SQL from natural language', cost: '$0.002', latency: '1s' },
];

export default function SkillsPage() {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');

  const filteredSkills = mockSkills.filter(s => 
    (filter === 'all' || s.category === filter) && 
    (s.name.toLowerCase().includes(search.toLowerCase()) || s.desc.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-6xl mx-auto">
        <header className="flex items-center gap-4 mb-8">
          <Link href="/" className="p-2 glass glass-hover rounded-full">
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <h1 className="text-3xl font-bold gradient-text">Skill Registry</h1>
        </header>

        <div className="flex flex-col md:flex-row gap-4 mb-8">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-3 w-5 h-5 text-af-muted" />
            <input 
              type="text" 
              placeholder="Search skills..." 
              className="w-full bg-af-surface border border-af-border rounded-xl py-3 pl-10 pr-4 focus:outline-none focus:border-af-cyan"
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>
          <div className="flex gap-2 overflow-x-auto pb-2">
            {['all', 'nlp', 'data', 'vision', 'code'].map(c => (
              <button 
                key={c}
                onClick={() => setFilter(c)}
                className={`px-4 py-2 rounded-xl capitalize whitespace-nowrap transition-colors ${filter === c ? 'bg-af-cyan text-black font-bold' : 'glass glass-hover'}`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredSkills.map((skill, i) => (
            <motion.div 
              key={skill.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="glass p-6 glass-hover"
            >
              <div className="flex justify-between items-start mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-af-surface flex items-center justify-center">
                    {skill.category === 'data' && <Database className="text-af-emerald w-5 h-5" />}
                    {skill.category === 'nlp' && <FileText className="text-af-cyan w-5 h-5" />}
                    {skill.category === 'vision' && <ImageIcon className="text-af-purple w-5 h-5" />}
                    {skill.category === 'code' && <Code className="text-af-orange w-5 h-5" />}
                  </div>
                  <div>
                    <h3 className="font-bold">{skill.name}</h3>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-af-surface text-af-muted border border-af-border">v{skill.version}</span>
                  </div>
                </div>
              </div>
              <p className="text-sm text-af-muted mb-4">{skill.desc}</p>
              <div className="flex justify-between text-xs pt-4 border-t border-af-border">
                <span className="text-af-muted">Avg Cost: <span className="text-af-cyan">{skill.cost}</span></span>
                <span className="text-af-muted">Latency: <span className="text-af-purple">{skill.latency}</span></span>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}
