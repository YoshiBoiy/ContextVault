'use client';

import { useState, useEffect } from 'react';
import { Package, DollarSign, Tag, Database, Activity, CheckCircle2, XCircle } from 'lucide-react';

interface ContextPack {
  _id: string;
  name?: string;
  title?: string;
  packId?: string;
  type?: string;
  packType?: string;
  description?: string;
  content?: string;
  price?: number;
  status?: string;
  version?: number;
  source?: string;
  tags?: string[];
  [key: string]: any;
}

export default function ContextPacksList() {
  const [packs, setPacks] = useState<ContextPack[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPacks = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/packs');
      const data = await response.json();
      if (data.packs) {
        setPacks(data.packs);
      }
      setError(null);
    } catch (err) {
      setError('Failed to fetch packs');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPacks();
    
    // Refresh every 5 seconds to get new packs
    const interval = setInterval(fetchPacks, 5000);
    
    // Also listen to WebSocket for real-time updates
    let ws: WebSocket | null = null;
    const connectWebSocket = () => {
      try {
        ws = new WebSocket('ws://localhost:8000/ws/swarm');
        
        ws.onopen = () => {
          console.log('ContextPacksList: WebSocket connected');
        };
        
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.type === 'SYNAPSE_UPDATE') {
              // Refresh packs list when we get a WebSocket update
              console.log('ContextPacksList: Received update, refreshing packs...');
              setTimeout(fetchPacks, 500);
            }
          } catch (err) {
            console.error('Error parsing WebSocket message in ContextPacksList:', err);
          }
        };
        
        ws.onerror = (error) => {
          console.error('ContextPacksList: WebSocket error', error);
        };
        
        ws.onclose = (event) => {
          console.log('ContextPacksList: WebSocket closed, reconnecting...', event.code);
          setTimeout(connectWebSocket, 2000);
        };
      } catch (e) {
        console.error('ContextPacksList: Error creating WebSocket:', e);
        setTimeout(connectWebSocket, 2000);
      }
    };
    
    connectWebSocket();

    return () => {
      clearInterval(interval);
      if (ws) {
        ws.close();
      }
    };
  }, []);

  const getPackName = (pack: ContextPack) => {
    return pack.name || pack.title || pack.packId || 'Unnamed Pack';
  };

  const getPackType = (pack: ContextPack) => {
    return pack.type || pack.packType || 'rag';
  };

  const getTypeColor = (type: string) => {
    const t = type.toLowerCase();
    if (t === 'service' || t === 'guardrail') return 'text-cyan-400 bg-cyan-400/10 border-cyan-400/20';
    if (t === 'rag' || t === 'constraint') return 'text-blue-400 bg-blue-400/10 border-blue-400/20';
    if (t === 'guardrail') return 'text-purple-400 bg-purple-400/10 border-purple-400/20';
    return 'text-gray-400 bg-gray-400/10 border-gray-400/20';
  };

  if (loading) {
    return (
      <div className="bg-[#050505] border border-white/5 rounded-2xl p-8">
        <div className="flex items-center justify-center py-12">
          <div className="flex items-center gap-3 text-white/40">
            <Activity className="animate-spin" size={20} />
            <span className="text-sm font-mono uppercase tracking-widest">Loading Context Packs...</span>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-[#050505] border border-red-500/20 rounded-2xl p-8">
        <div className="flex items-center justify-center py-12">
          <div className="flex items-center gap-3 text-red-400">
            <XCircle size={20} />
            <span className="text-sm font-mono uppercase tracking-widest">{error}</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-[#050505] border border-white/5 rounded-2xl overflow-hidden">
      <div className="px-6 py-5 border-b border-white/5 bg-white/5 flex justify-between items-center">
        <div className="flex items-center gap-3">
          <Package size={18} className="text-blue-500" />
          <h2 className="text-lg font-black text-white/90 tracking-tight uppercase">Context Packs Marketplace</h2>
          <span className="px-2 py-0.5 text-[10px] font-bold tracking-[0.2em] bg-blue-500/20 text-blue-400 rounded uppercase">
            {packs.length} {packs.length === 1 ? 'Pack' : 'Packs'}
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs text-white/30 font-mono">
          <Activity size={12} className="animate-pulse text-green-400" />
          <span>LIVE</span>
        </div>
      </div>

      <div className="p-6">
        {packs.length === 0 ? (
          <div className="text-center py-12">
            <Package size={48} className="mx-auto mb-4 text-white/20" />
            <p className="text-sm text-white/40 font-mono uppercase tracking-widest mb-2">No Context Packs Found</p>
            <p className="text-xs text-white/20">Upload packs to MongoDB Atlas to see them here</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {packs.map((pack) => {
              const packName = getPackName(pack);
              const packType = getPackType(pack);
              const typeColor = getTypeColor(packType);
              const description = pack.description || pack.content || 'No description available';
              const status = pack.status || 'active';
              const isActive = status.toLowerCase() === 'active';

              return (
                <div
                  key={pack._id}
                  className="group bg-white/5 border border-white/5 rounded-xl p-5 hover:border-white/20 hover:bg-white/10 transition-all"
                >
                  {/* Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1 min-w-0">
                      <h3 className="text-base font-black text-white/90 truncate mb-1 group-hover:text-blue-400 transition-colors">
                        {packName}
                      </h3>
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className={`px-2 py-0.5 text-[9px] font-bold tracking-[0.15em] rounded uppercase border ${typeColor}`}>
                          {packType}
                        </span>
                        {pack.source && (
                          <span className="px-2 py-0.5 text-[9px] font-mono text-white/30 bg-white/5 rounded">
                            {pack.source}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className={`ml-2 flex-shrink-0 ${isActive ? 'text-green-400' : 'text-red-400'}`}>
                      {isActive ? <CheckCircle2 size={18} /> : <XCircle size={18} />}
                    </div>
                  </div>

                  {/* Description */}
                  <p className="text-xs text-white/60 line-clamp-2 mb-4 leading-relaxed">
                    {description.length > 100 ? `${description.substring(0, 100)}...` : description}
                  </p>

                  {/* Metadata */}
                  <div className="flex items-center justify-between text-xs text-white/40 pt-4 border-t border-white/5">
                    <div className="flex items-center gap-4">
                      {pack.price !== undefined && (
                        <div className="flex items-center gap-1">
                          <DollarSign size={12} className="text-green-400" />
                          <span className="font-mono text-green-400 font-semibold">${pack.price.toFixed(3)}</span>
                        </div>
                      )}
                      {pack.version && (
                        <div className="flex items-center gap-1">
                          <Tag size={12} />
                          <span className="font-mono">v{pack.version}</span>
                        </div>
                      )}
                    </div>
                    <div className="flex items-center gap-1 text-[10px] font-mono text-white/30">
                      <Database size={10} />
                      <span className="uppercase">{pack._id.slice(-6)}</span>
                    </div>
                  </div>

                  {/* Tags */}
                  {pack.tags && pack.tags.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-3 pt-3 border-t border-white/5">
                      {pack.tags.slice(0, 3).map((tag: string, i: number) => (
                        <span
                          key={i}
                          className="px-2 py-0.5 text-[9px] font-mono text-white/50 bg-white/5 rounded"
                        >
                          #{tag}
                        </span>
                      ))}
                      {pack.tags.length > 3 && (
                        <span className="px-2 py-0.5 text-[9px] font-mono text-white/30">
                          +{pack.tags.length - 3}
                        </span>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
