'use client';

import SwarmVisualizer from '@/components/SwarmVisualizer';
import Marketplace from '@/components/Marketplace';
import { Activity, Database, Shield, Zap, ShoppingCart, LayoutGrid, ArrowRight } from 'lucide-react';
import { useState } from 'react';
import Link from 'next/link';

export default function Home() {
  const [activeView, setActiveView] = useState<'dashboard' | 'marketplace'>('dashboard');

  return (
    <main className="min-h-screen bg-[#020202] text-white selection:bg-purple-500/30">
      {/* Dynamic Background */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden opacity-30">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-900/20 rounded-full blur-[120px]"></div>
        <div className="absolute bottom-[10%] right-[-10%] w-[30%] h-[30%] bg-purple-900/10 rounded-full blur-[100px]"></div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-12 lg:py-20 relative z-10 space-y-8">
        {/* Header */}
        <header className="flex flex-col md:flex-row md:items-end justify-between gap-8 pb-8 border-b border-white/5">
          <div className="space-y-4">
            <h1 className="text-6xl lg:text-8xl font-black italic tracking-tighter leading-none">
              CONTEXT<span className="text-white/40">VAULT</span>
            </h1>
            <p className="max-w-md text-sm text-white/40 font-medium leading-relaxed uppercase tracking-[0.1em]">
              Active context modules with x402 Bazaar chained micropayments
            </p>
          </div>

          <div className="flex flex-col md:flex-row gap-4">
            {/* View Switcher */}
            <div className="bg-white/5 backdrop-blur-xl border border-white/10 p-1.5 rounded-2xl flex">
              <button
                onClick={() => setActiveView('dashboard')}
                className={`flex items-center gap-2 px-6 py-3 rounded-xl transition-all font-bold text-[10px] uppercase tracking-widest ${activeView === 'dashboard' ? 'bg-white text-black shadow-lg shadow-white/10' : 'text-white/40 hover:text-white hover:bg-white/5'}`}
              >
                <LayoutGrid size={14} /> Dashboard
              </button>
              <button
                onClick={() => setActiveView('marketplace')}
                className={`flex items-center gap-2 px-6 py-3 rounded-xl transition-all font-bold text-[10px] uppercase tracking-widest ${activeView === 'marketplace' ? 'bg-white text-black shadow-lg shadow-white/10' : 'text-white/40 hover:text-white hover:bg-white/5'}`}
              >
                <ShoppingCart size={14} /> Marketplace
              </button>
            </div>

            <div className="flex gap-4">
              <div className="hidden lg:flex bg-white/5 backdrop-blur-xl border border-white/10 p-5 rounded-2xl items-center gap-4 hover:border-white/20 transition-all group">
                <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center text-green-500 group-hover:scale-110 transition-transform">
                  <Activity size={20} />
                </div>
                <div>
                  <p className="text-[10px] text-white/30 font-bold uppercase tracking-widest">Global Heartbeat</p>
                  <p className="text-xl font-black text-white/90 tracking-tight">412ms <span className="text-xs text-white/20 font-normal">AVG</span></p>
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Main Interface */}
        <section className="min-h-[600px] animate-in fade-in duration-1000">
          {activeView === 'dashboard' ? <SwarmVisualizer /> : <Marketplace />}
        </section>

        {/* Key Feature Stats Grid */}
        <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { label: 'Network Latency', value: '4ms', icon: Zap, color: 'text-yellow-500', bg: 'bg-yellow-500/10' },
            { label: 'Active Synapses', value: '1.2k', icon: Database, color: 'text-blue-500', bg: 'bg-blue-500/10' },
            { label: 'Uptime Reliability', value: '99.98%', icon: Shield, color: 'text-purple-500', bg: 'bg-purple-500/10' },
            { label: 'Memory Persistence', value: 'Infinite', icon: Activity, color: 'text-green-500', bg: 'bg-green-500/10' },
          ].map((item, i) => (
            <div key={i} className="group bg-white/5 border border-white/5 hover:border-white/20 p-8 rounded-3xl transition-all hover:-translate-y-1">
              <div className={`w-12 h-12 ${item.bg} ${item.color} rounded-2xl flex items-center justify-center mb-6`}>
                <item.icon size={24} />
              </div>
              <p className="text-3xl font-black text-white group-hover:text-blue-400 transition-colors uppercase italic">{item.value}</p>
              <p className="text-[10px] text-white/30 font-bold uppercase tracking-[0.2em] mt-2">{item.label}</p>
            </div>
          ))}
        </section>

        {/* Footer Meta */}
        <footer className="pt-12 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-6 text-[10px] font-mono text-white/20 tracking-widest uppercase">
          <p>© 2026 CONTEXTVAULT :: MONGODB ATLAS HACKATHON EDITION</p>
          <div className="flex gap-8">
            <a href="#" className="hover:text-white transition-colors">Documentation</a>
            <a href="#" className="hover:text-white transition-colors">API Keys</a>
            <a href="#" className="hover:text-white transition-colors">System Status</a>
          </div>
        </footer>
      </div>
    </main>
  );
}
