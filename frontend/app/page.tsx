'use client';

import { useState, useEffect } from 'react';
import { Search, Filter, ArrowRight } from 'lucide-react';
import { api, ContextPack, ContextItem } from '@/lib/api';
import ContextPackCard from '@/components/ContextPackCard';
import Link from 'next/link';

export default function Home() {
  const [packs, setPacks] = useState<ContextPack[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<ContextItem[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [loading, setLoading] = useState(true);
  const [space, setSpace] = useState<string>('');

  useEffect(() => {
    loadContextPacks();
  }, [space]);

  const loadContextPacks = async () => {
    try {
      setLoading(true);
      const response = await api.listContextPacks(space || undefined, 100);
      setPacks(response.packs);
    } catch (error: any) {
      console.error('Failed to load context packs:', error);
      // Handle 402 Payment Required
      if (error.status === 402 || error.paymentRequired) {
        console.warn('Payment required - x402 middleware is active. Set NEXT_PUBLIC_USE_X402_PROTECTED=false to use direct backend.');
        setPacks([]);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      setSearchResults([]);
      setIsSearching(false);
      loadContextPacks();
      return;
    }

    try {
      setIsSearching(true);
      console.log('🔍 Searching for:', searchQuery);
      console.log('🔍 API URL:', process.env.NEXT_PUBLIC_API_URL || 'using default (/api)');
      const response = await api.searchContextItems(searchQuery, 20);
      console.log('✅ Search response received:', { 
        count: response.results?.length || 0, 
        fallback: response.fallback,
        query: response.query,
        limit: response.limit
      });
      console.log('✅ First result:', response.results?.[0] ? {
        _id: response.results[0]._id,
        title: response.results[0].title,
        type: response.results[0].type,
        score: response.results[0].score,
        content_preview: response.results[0].content_text?.substring(0, 50) + '...'
      } : 'No results');
      
      // Set search results - results should persist after isSearching becomes false
      setSearchResults(response.results || []);
      console.log('✅ Search results set:', response.results?.length || 0, 'items');
    } catch (error: any) {
      console.error('❌ Search failed:', error);
      console.error('Error details:', { 
        message: error.message, 
        status: error.status, 
        isNetworkError: error.isNetworkError,
        url: (error as any).url || 'unknown'
      });
      if (error.status === 402 || error.paymentRequired) {
        console.warn('Payment required for search');
        setSearchResults([]);
      } else if (error.isNetworkError) {
        console.error('Network error - backend may not be running or CORS issue');
        console.error('Check that backend is running on http://localhost:8000');
        console.error('Check that NEXT_PUBLIC_API_URL is set in .env.local');
        setSearchResults([]);
      } else {
        setSearchResults([]);
      }
    } finally {
      setIsSearching(false);
      console.log('✅ Search complete. isSearching set to false. Results count:', searchResults.length);
    }
  };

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
              Context packs for agent-to-agent knowledge sharing
            </p>
          </div>
          <Link
            href="/demo"
            className="px-6 py-3 bg-blue-500 hover:bg-blue-600 text-white font-bold rounded-xl transition-colors flex items-center gap-2"
          >
            Run Demo
            <ArrowRight size={18} />
          </Link>
        </header>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="flex gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-white/40" size={20} />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search context items by content, tags, or type..."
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
            value={space}
            onChange={(e) => setSpace(e.target.value)}
            className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500/50"
          >
            <option value="">All Spaces</option>
            {Array.from(new Set(packs.map(p => p.space))).map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        {/* Search Results or Context Packs Grid */}
        {loading ? (
          <div className="text-center py-20 text-white/40">Loading context packs...</div>
        ) : (searchResults.length > 0 || (searchQuery.trim() && !isSearching)) ? (
          // Show search results if we have results OR if there's a search query (and not currently searching)
          <div className="space-y-4">
            <div className="flex items-center justify-between mb-4">
              <div className="text-sm text-white/60">
                {searchResults.length > 0 
                  ? `Found ${searchResults.length} context items matching "${searchQuery}"`
                  : isSearching
                  ? `Searching for "${searchQuery}"...`
                  : `No context items found matching "${searchQuery}"`
                }
              </div>
              {searchResults.length > 0 && (
                <div className="flex items-center gap-2">
                  <div className={`text-xs px-3 py-1 rounded-full ${
                    searchResults[0]?.score === 0.5 
                      ? 'bg-yellow-500/20 text-yellow-400' 
                      : 'bg-green-500/20 text-green-400'
                  }`}>
                    {searchResults[0]?.score === 0.5 ? 'Text Search (Fallback)' : 'Vector Search'}
                  </div>
                </div>
              )}
            </div>
            {isSearching ? (
              <div className="text-center py-20 text-white/40">Searching...</div>
            ) : searchResults.length === 0 ? (
              <div className="text-center py-20 text-white/40">
                No context items found matching your search.
                <br />
                <button
                  onClick={() => {
                    setSearchQuery('');
                    setSearchResults([]);
                    setIsSearching(false);
                  }}
                  className="mt-4 px-4 py-2 bg-blue-500/20 text-blue-400 rounded-lg hover:bg-blue-500/30 transition-colors"
                >
                  Clear Search
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {searchResults.map((item) => (
                  <div
                    key={item._id}
                    className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:border-white/20 transition-all"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="text-xs text-white/40 uppercase tracking-wider">{item.type}</div>
                      {item.pack_id && (
                        <div className="text-xs text-white/30">{item.pack_id.split('_').pop()}</div>
                      )}
                    </div>
                    {item.title && (
                      <h4 className="text-sm font-semibold text-white mb-2">{item.title}</h4>
                    )}
                    <p className="text-sm text-white/80 line-clamp-4 mb-3">{item.content_text}</p>
                    <div className="flex items-center justify-between mt-4 pt-4 border-t border-white/5">
                      {item.score !== undefined && (
                        <div className="text-xs text-white/40">
                          Similarity: {(item.score * 100).toFixed(1)}%
                        </div>
                      )}
                      {item.priority !== undefined && (
                        <div className="text-xs text-white/30">
                          Priority: {item.priority}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : packs.length === 0 ? (
          <div className="text-center py-20 text-white/40">
            No context packs available.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {packs.map((pack) => (
              <ContextPackCard
                key={pack._id}
                pack={pack}
              />
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
