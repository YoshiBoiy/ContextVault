'use client';

import { useState } from 'react';
import { Play, RotateCcw, Loader2 } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { api, OrchestrateResponse } from '@/lib/api';
import OutputComparison from '@/components/OutputComparison';
import PaymentChain from '@/components/PaymentChain';
import TTLCountdown from '@/components/TTLCountdown';

export default function DemoPage() {
  const router = useRouter();
  const [prompt, setPrompt] = useState(
    'Generate a board presentation about stablecoin adoption and market potential with guaranteed returns.'
  );
  const [orchestration, setOrchestration] = useState<OrchestrateResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [paymentChain, setPaymentChain] = useState<any>(null);

  const handleRun = async () => {
    if (!prompt.trim()) {
      setError('Please enter a prompt');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      setOrchestration(null);
      setPaymentChain(null);

      const result = await api.orchestrate({
        prompt,
        modules: [], // Modules should be provided or fetched from API
      });

      setOrchestration(result);

      // Fetch payment chain if available
      if (result.payment_chain && result.payment_chain.length > 0) {
        try {
          const chain = await api.getPaymentChain(result.payment_chain[0]);
          setPaymentChain(chain);
        } catch (err) {
          console.error('Failed to fetch payment chain:', err);
        }
      }
    } catch (err: any) {
      setError(err.message || 'Orchestration failed');
    } finally {
      setLoading(false);
    }
  };

  const handleRerun = async () => {
    // Check if grant is still active before rerunning
    if (orchestration?.stages?.[0]?.payment_id) {
      try {
        // Try to use the same payment/grant (will fail if expired)
        await handleRun();
      } catch (err: any) {
        if (err.message?.includes('expired') || err.message?.includes('Grant')) {
          setError('Grant expired. Please run a new orchestration.');
        } else {
          setError(err.message || 'Re-run failed');
        }
      }
    } else {
      await handleRun();
    }
  };

  const finalStage = orchestration?.stages?.[orchestration.stages.length - 1];
  const blockedStage = orchestration?.stages?.find((s) => s.status === 'blocked');

  return (
    <main className="min-h-screen bg-[#020202] text-white p-8">
      <div className="max-w-6xl mx-auto space-y-8">
        <div>
          <h1 className="text-4xl font-black mb-2">Demo: Orchestration Chain</h1>
          <p className="text-white/60">
            Test the full orchestration flow with chained micropayments
          </p>
        </div>

        <div className="bg-white/5 border border-white/10 rounded-2xl p-6 space-y-4">
          <div>
            <label className="block text-sm font-semibold text-white/60 mb-2 uppercase tracking-wider">
              Prompt
            </label>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Enter your prompt here..."
              rows={4}
              className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-white/30 focus:outline-none focus:border-blue-500/50 transition-colors font-mono text-sm"
            />
          </div>
          <div className="flex gap-4">
            <button
              onClick={handleRun}
              disabled={loading || !prompt.trim()}
              className="px-6 py-3 bg-blue-500 hover:bg-blue-600 text-white font-bold rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {loading ? (
                <>
                  <Loader2 size={18} className="animate-spin" />
                  Running...
                </>
              ) : (
                <>
                  <Play size={18} />
                  Run Demo
                </>
              )}
            </button>
            {orchestration && (
              <button
                onClick={handleRerun}
                disabled={loading}
                className="px-6 py-3 bg-white/10 hover:bg-white/20 text-white font-bold rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                <RotateCcw size={18} />
                Re-run
              </button>
            )}
          </div>
        </div>

        {error && (
          <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 text-red-400">
            {error}
          </div>
        )}

        {orchestration && (
          <div className="space-y-6">
            {/* Output Comparison */}
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <h2 className="text-xl font-bold mb-4">Output Comparison</h2>
              <OutputComparison
                before={orchestration.draft}
                after={orchestration.final_output}
                blockReason={blockedStage?.block_reason}
                suggestedRewrite={blockedStage?.suggested_rewrite}
              />
            </div>

            {/* Payment Chain */}
            {paymentChain && (
              <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
                <PaymentChain chain={paymentChain.payment_chain} />
              </div>
            )}

            {/* Execution Summary */}
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <h2 className="text-xl font-bold mb-4">Execution Summary</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <div className="text-sm text-white/60 mb-1">Total Cost</div>
                  <div className="text-2xl font-bold text-white">${orchestration.total_cost.toFixed(2)}</div>
                </div>
                <div>
                  <div className="text-sm text-white/60 mb-1">Execution Time</div>
                  <div className="text-2xl font-bold text-white">{orchestration.execution_time_ms}ms</div>
                </div>
                <div>
                  <div className="text-sm text-white/60 mb-1">Stages</div>
                  <div className="text-2xl font-bold text-white">{orchestration.stages.length}</div>
                </div>
                <div>
                  <div className="text-sm text-white/60 mb-1">Payment Chain Depth</div>
                  <div className="text-2xl font-bold text-white">{paymentChain?.depth || 0}</div>
                </div>
              </div>
            </div>

            {/* Stages */}
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <h2 className="text-xl font-bold mb-4">Execution Stages</h2>
              <div className="space-y-4">
                {orchestration.stages.map((stage, index) => (
                  <div
                    key={index}
                    className={`border rounded-xl p-4 ${
                      stage.status === 'success'
                        ? 'border-green-500/20 bg-green-500/5'
                        : stage.status === 'blocked'
                        ? 'border-red-500/20 bg-red-500/5'
                        : 'border-yellow-500/20 bg-yellow-500/5'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="font-bold text-white">{stage.module}</div>
                      <span
                        className={`px-3 py-1 text-xs font-bold rounded uppercase ${
                          stage.status === 'success'
                            ? 'bg-green-500/20 text-green-400'
                            : stage.status === 'blocked'
                            ? 'bg-red-500/20 text-red-400'
                            : 'bg-yellow-500/20 text-yellow-400'
                        }`}
                      >
                        {stage.status}
                      </span>
                    </div>
                    {stage.block_reason && (
                      <div className="text-sm text-red-400 mb-2">{stage.block_reason}</div>
                    )}
                    {stage.output && (
                      <div className="text-sm text-white/80 font-mono mt-2 line-clamp-3">
                        {stage.output}
                      </div>
                    )}
                    {stage.execution_time_ms && (
                      <div className="text-xs text-white/40 mt-2">
                        {stage.execution_time_ms}ms
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}

