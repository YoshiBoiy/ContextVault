'use client';

import { PaymentChainItem } from '@/lib/api';
import { ArrowRight, DollarSign, ExternalLink } from 'lucide-react';

interface PaymentChainProps {
  chain: PaymentChainItem[];
}

export default function PaymentChain({ chain }: PaymentChainProps) {
  if (!chain || chain.length === 0) {
    return (
      <div className="p-8 text-center text-white/40">
        No payment chain available
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-bold text-white mb-4">Payment Chain</h3>
      <div className="space-y-3">
        {chain.map((payment, index) => (
          <div key={payment.payment_id}>
            <div className="bg-white/5 border border-white/10 rounded-xl p-4 hover:border-white/20 transition-all">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-full bg-blue-500/20 flex items-center justify-center text-blue-400 font-bold text-sm">
                    {index + 1}
                  </div>
                  <div>
                    <div className="text-sm font-semibold text-white">
                      {payment.payer.replace('x402:', '').replace('module:', '')}
                    </div>
                    <div className="text-xs text-white/40">
                      {payment.payer.startsWith('module:') ? 'Module' : 'User'}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <div className="text-right">
                    <div className="flex items-center gap-1 text-sm font-bold text-white">
                      <DollarSign size={14} />
                      {payment.amount.toFixed(2)}
                    </div>
                    <div className="text-xs text-white/40">USD</div>
                  </div>
                </div>
              </div>
              {index < chain.length - 1 && (
                <div className="flex justify-center my-2">
                  <ArrowRight size={16} className="text-white/20" />
                </div>
              )}
              <div className="mt-3 pt-3 border-t border-white/5 flex items-center justify-between">
                <div className="text-xs text-white/40 font-mono truncate flex-1 mr-2">
                  {payment.payment_id}
                </div>
                {payment.receipt?.mock && (
                  <span className="px-2 py-0.5 text-[10px] font-bold bg-yellow-500/20 text-yellow-400 rounded uppercase">
                    MOCK
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
      <div className="mt-4 p-3 bg-blue-500/10 border border-blue-500/20 rounded-lg">
        <div className="flex items-center justify-between text-sm">
          <span className="text-white/60">Total Cost:</span>
          <span className="font-bold text-white">
            ${chain.reduce((sum, p) => sum + p.amount, 0).toFixed(2)}
          </span>
        </div>
        <div className="flex items-center justify-between text-sm mt-1">
          <span className="text-white/60">Chain Depth:</span>
          <span className="font-bold text-white">{chain.length}</span>
        </div>
      </div>
    </div>
  );
}

