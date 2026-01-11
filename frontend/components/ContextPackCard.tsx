'use client';

import { Package, Tag, Users } from 'lucide-react';
import Link from 'next/link';

export interface ContextPack {
  _id: string;
  space: string;
  title: string;
  description: string;
  tags: string[];
  owners: Array<{ type: string; id: string }> | string[];
  visibility: string;
  version: string | number;
  created_at?: string;
  updated_at?: string;
}

interface ContextPackCardProps {
  pack: ContextPack;
}

export default function ContextPackCard({ pack }: ContextPackCardProps) {
  const owners = Array.isArray(pack.owners) 
    ? pack.owners.map(o => typeof o === 'string' ? o : o.id).join(', ')
    : 'Unknown';

  return (
    <Link href={`/packs/${pack._id}`}>
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:border-white/20 hover:bg-white/10 transition-all cursor-pointer group">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <Package size={18} className="text-blue-400" />
              <h3 className="text-xl font-bold text-white group-hover:text-blue-400 transition-colors">
                {pack.title}
              </h3>
            </div>
            <p className="text-sm text-white/60 line-clamp-3 mb-4">
              {pack.description}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4 text-sm text-white/40 mb-4">
          <div className="flex items-center gap-1">
            <Tag size={14} className="text-purple-400" />
            <span className="font-semibold text-white/80">{pack.space}</span>
          </div>
          <div className="flex items-center gap-1">
            <Users size={14} className="text-green-400" />
            <span className="text-xs">{pack.visibility}</span>
          </div>
          {pack.version && (
            <div className="text-xs text-white/30">
              v{pack.version}
            </div>
          )}
        </div>

        <div className="flex flex-wrap gap-2">
          {pack.tags?.slice(0, 4).map((tag, i) => (
            <span
              key={i}
              className="px-2 py-1 text-[10px] font-semibold bg-blue-500/20 text-blue-400 rounded uppercase tracking-wider"
            >
              {tag}
            </span>
          ))}
          {pack.tags && pack.tags.length > 4 && (
            <span className="px-2 py-1 text-[10px] font-semibold text-white/30 rounded">
              +{pack.tags.length - 4}
            </span>
          )}
        </div>

        {owners && (
          <div className="mt-4 pt-4 border-t border-white/5 text-xs text-white/30">
            <span>Owned by: {owners}</span>
          </div>
        )}
      </div>
    </Link>
  );
}

