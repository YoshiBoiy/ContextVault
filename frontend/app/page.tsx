'use client';

import { useState, useEffect } from 'react';
import { Search, Filter, ArrowRight } from 'lucide-react';
import { api, Module, ModuleSearchResult } from '@/lib/api';
import ModuleCard from '@/components/ModuleCard';
import Link from 'next/link';

export default function Home() {
  const [modules, setModules] = useState<Module[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<ModuleSearchResult[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState<string>('');
  const [sort, setSort] = useState('rating');

  useEffect(() => {
    loadModules();
  }, [category, sort]);

  const loadModules = async () => {
    try {
      setLoading(true);
      const response = await api.listModules(1, 20, category || undefined, sort);
      setModules(response.modules);
    } catch (error) {
      console.error('Failed to load modules:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      setSearchResults([]);
      setIsSearching(false);
      loadModules();
      return;
    }

    try {
      setIsSearching(true);
      const response = await api.searchModules(searchQuery, 20);
      setSearchResults(response.results);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setIsSearching(false);
    }
  };

  const displayModules = isSearching ? searchResults : modules;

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
          <div className="flex gap-3">
            <Link
              href="/logs"
              className="px-6 py-3 bg-white/10 hover:bg-white/20 text-white font-bold rounded-xl transition-colors flex items-center gap-2"
            >
              Purchase Logs
            </Link>
            <Link
              href="/demo"
              className="px-6 py-3 bg-blue-500 hover:bg-blue-600 text-white font-bold rounded-xl transition-colors flex items-center gap-2"
            >
              Run Demo
              <ArrowRight size={18} />
            </Link>
          </div>
        </header>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="flex gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-white/40" size={20} />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search modules by description, tags, or category..."
              className="w-full pl-12 pr-4 py-4 bg-white/5 border border-white/10 rounded-xl text-white placeholder-white/30 focus:outline-none focus:border-blue-500/50 transition-colors"
            />
          </div>
          <button
            type="submit"
            disabled={isSearching}
            className="px-8 py-4 bg-blue-500 hover:bg-blue-600 text-white font-bold rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isSearching ? 'Searching...' : 'Search'}
          </button>
        </form>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <Filter size={16} className="text-white/40" />
            <span className="text-sm text-white/60">Filter:</span>
          </div>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500/50"
          >
            <option value="">All Categories</option>
            <option value="compliance">Compliance</option>
            <option value="validation">Validation</option>
          </select>
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500/50"
          >
            <option value="rating">Rating</option>
            <option value="price">Price</option>
            <option value="recency">Recency</option>
          </select>
        </div>

        {/* Module Grid */}
        {loading ? (
          <div className="text-center py-20 text-white/40">Loading modules...</div>
        ) : displayModules.length === 0 ? (
          <div className="text-center py-20 text-white/40">
            {isSearching ? 'No modules found matching your search.' : 'No modules available.'}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {displayModules.map((module) => (
              <ModuleCard
                key={module.module_id}
                module={module as Module}
              />
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
