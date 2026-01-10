'use client';

interface OutputComparisonProps {
  before: string;
  after: string;
  blockReason?: string;
  suggestedRewrite?: string;
}

export default function OutputComparison({
  before,
  after,
  blockReason,
  suggestedRewrite,
}: OutputComparisonProps) {
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white/5 border border-white/10 rounded-xl p-4">
          <h4 className="text-sm font-bold text-white/60 uppercase tracking-wider mb-3">
            Before (Draft)
          </h4>
          <div className="text-sm text-white/80 whitespace-pre-wrap font-mono leading-relaxed">
            {before}
          </div>
        </div>
        <div className="bg-white/5 border border-white/10 rounded-xl p-4">
          <h4 className="text-sm font-bold text-white/60 uppercase tracking-wider mb-3">
            After (Processed)
          </h4>
          <div className="text-sm text-white/80 whitespace-pre-wrap font-mono leading-relaxed">
            {after}
          </div>
        </div>
      </div>

      {blockReason && (
        <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4">
          <h4 className="text-sm font-bold text-red-400 uppercase tracking-wider mb-2">
            Blocked
          </h4>
          <p className="text-sm text-white/80">{blockReason}</p>
          {suggestedRewrite && (
            <div className="mt-3 pt-3 border-t border-red-500/20">
              <p className="text-xs text-white/60 mb-1">Suggested Rewrite Applied:</p>
              <p className="text-sm text-white/90 font-mono">{suggestedRewrite}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

