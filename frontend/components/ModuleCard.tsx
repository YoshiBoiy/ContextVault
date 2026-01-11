'use client';

import { Module } from '@/lib/api';
import { Star, DollarSign, Zap } from 'lucide-react';
import Link from 'next/link';

interface ModuleCardProps {
  module: Module;
}

export default function ModuleCard({ module }: ModuleCardProps) {
  const rating = module.quality_signals?.avg_rating || 0;
  const uses = module.quality_signals?.total_uses || 0;
  const successRate = ((module.quality_signals?.success_rate || 0) * 100).toFixed(0);

  return (
    <Link href={`/modules/${module.module_id}`}>
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:border-white/20 hover:bg-white/10 transition-all cursor-pointer group">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <h3 className="text-xl font-bold text-white mb-2 group-hover:text-blue-400 transition-colors">
              {module.name}
            </h3>
            <p className="text-sm text-white/60 line-clamp-2 mb-4">
              {module.description}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4 text-sm text-white/40 mb-4">
          <div className="flex items-center gap-1">
            <DollarSign size={14} />
            <span className="font-semibold text-white/80">${module.price_per_call.toFixed(2)}</span>
            <span className="text-xs">/call</span>
          </div>
          <div className="flex items-center gap-1">
            <Star size={14} className="text-yellow-500 fill-yellow-500" />
            <span>{rating.toFixed(1)}</span>
          </div>
          <div className="flex items-center gap-1">
            <Zap size={14} className="text-green-500" />
            <span>{successRate}%</span>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {module.tags?.slice(0, 3).map((tag, i) => (
            <span
              key={i}
              className="px-2 py-1 text-[10px] font-semibold bg-blue-500/20 text-blue-400 rounded uppercase tracking-wider"
            >
              {tag}
            </span>
          ))}
          {module.tags && module.tags.length > 3 && (
            <span className="px-2 py-1 text-[10px] font-semibold text-white/30 rounded">
              +{module.tags.length - 3}
            </span>
          )}
        </div>

        <div className="mt-4 pt-4 border-t border-white/5 text-xs text-white/30">
          <span>{uses.toLocaleString()} uses</span>
        </div>
      </div>
    </Link>
  );
}

