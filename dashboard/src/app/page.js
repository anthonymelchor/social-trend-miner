'use client';

import React, { useState, useEffect } from 'react';
import { TrendingUp, Youtube, Instagram, Music2, Filter, Zap, ExternalLink, Calendar } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function Dashboard() {
  const [content, setContent] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/data/gold_reports.json')
      .then(res => res.json())
      .then(data => {
        setContent(data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Error loading data:", err);
        setLoading(false);
      });
  }, []);

  const filteredContent = filter === 'all' 
    ? content 
    : content.filter(item => item.platform.toLowerCase() === filter);

  const stats = {
    total: content.length,
    highViral: content.filter(i => i.viral_score > 80).length,
    platforms: [...new Set(content.map(i => i.platform))].length
  };

  return (
    <main className="min-h-screen p-8 bg-black text-white">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-12">
        <div className="flex justify-between items-end mb-8">
          <div>
            <h1 className="text-6xl font-black mb-2 tracking-tighter viral-gradient">
              VIRAL HUNTER 3.0
            </h1>
            <p className="text-zinc-500 text-lg">Social Media Intelligence & Trend Mining</p>
          </div>
          <div className="flex gap-4">
            {['all', 'youtube', 'tiktok', 'instagram'].map(p => (
              <button 
                key={p}
                onClick={() => setFilter(p)}
                className={`px-4 py-2 rounded-full border text-sm font-medium transition-all ${
                  filter === p ? 'bg-white text-black border-white' : 'border-zinc-800 text-zinc-400 hover:border-zinc-600'
                }`}
              >
                {p.toUpperCase()}
              </button>
            ))}
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          {[
            { label: 'Identified Trends', value: stats.total, icon: <TrendingUp className="w-5 h-5"/> },
            { label: 'High Potential', value: stats.highViral, icon: <Zap className="w-5 h-5"/> },
            { label: 'Active Platforms', value: stats.platforms, icon: <Filter className="w-5 h-5"/> }
          ].map((stat, i) => (
            <div key={i} className="glass-card p-6 flex items-center justify-between">
              <div>
                <p className="text-zinc-500 text-sm mb-1">{stat.label}</p>
                <h3 className="text-4xl font-black">{stat.value}</h3>
              </div>
              <div className="p-3 bg-zinc-900 rounded-lg">{stat.icon}</div>
            </div>
          ))}
        </div>

        {/* Content Grid */}
        <motion.div layout className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <AnimatePresence>
            {filteredContent.map((item, idx) => (
              <motion.div
                layout
                key={idx}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                className="glass-card overflow-hidden group"
              >
                <div className="p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div className="bg-zinc-900 p-2 rounded-md">
                      {item.platform === 'youtube' && <Youtube className="w-5 h-5 text-red-600"/>}
                      {item.platform === 'tiktok' && <Music2 className="w-5 h-5 text-cyan-400"/>}
                      {item.platform === 'instagram' && <Instagram className="w-5 h-5 text-pink-500"/>}
                    </div>
                    <div className="px-3 py-1 bg-white text-black text-xs font-black rounded">
                      SCORE: {item.viral_score}
                    </div>
                  </div>
                  
                  <h3 className="text-xl font-bold mb-4 line-clamp-2 leading-tight group-hover:text-zinc-300">
                    {item.title}
                  </h3>

                  <div className="flex items-center gap-4 text-zinc-500 text-sm mb-6">
                    <span className="flex items-center gap-1"><TrendingUp className="w-4 h-4"/> {item.views.toLocaleString()} views</span>
                    <span className="flex items-center gap-1"><Calendar className="w-4 h-4"/> {item.date}</span>
                  </div>

                  <div className="space-y-4">
                    <div className="p-3 bg-zinc-900/50 rounded-lg border border-zinc-800">
                      <p className="text-xs text-zinc-400 uppercase font-bold mb-1">Hook Detectado</p>
                      <p className="text-sm text-zinc-200">"{item.ai_analysis.hook}"</p>
                    </div>
                    
                    <div className="flex flex-wrap gap-2">
                      {item.ai_analysis.tags.slice(0, 3).map(tag => (
                        <span key={tag} className="text-[10px] bg-zinc-800 px-2 py-1 rounded text-zinc-400">
                          #{tag}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
                
                <a href={item.url} target="_blank" className="block w-full py-4 text-center bg-zinc-900 hover:bg-white hover:text-black font-bold transition-all flex items-center justify-center gap-2">
                  VER VIDEO <ExternalLink className="w-4 h-4"/>
                </a>
              </motion.div>
            ))}
          </AnimatePresence>
        </motion.div>
      </div>
    </main>
  );
}
