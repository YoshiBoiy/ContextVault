'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Star, DollarSign, Zap, Shield, ArrowLeft, Unlock } from 'lucide-react';
import { api, Module, PaymentResponse, GrantStatus } from '@/lib/api';
import TTLCountdown from '@/components/TTLCountdown';

export default function ModuleDetailPage() {
  const params = useParams();
  const router = useRouter();
  const moduleId = params.module_id as string;

  const [module, setModule] = useState<Module | null>(null);
  const [loading, setLoading] = useState(true);
  const [grant, setGrant] = useState<PaymentResponse | null>(null);
  const [grantStatus, setGrantStatus] = useState<GrantStatus | null>(null);
  const [isPaying, setIsPaying] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (moduleId) {
      loadModule();
    }
  }, [moduleId]);

  useEffect(() => {
    if (grant?.grant_id) {
      checkGrantStatus();
      const interval = setInterval(checkGrantStatus, 5000); // Check every 5 seconds
      return () => clearInterval(interval);
    }
  }, [grant?.grant_id]);

  const loadModule = async () => {
    try {
      setLoading(true);
      const data = await api.getModule(moduleId);
      setModule(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load module');
    } finally {
      setLoading(false);
    }
  };

  const handlePay = async () => {
    if (!module) return;

    try {
      setIsPaying(true);
      setError(null);
      const paymentResponse = await api.createPayment(module.module_id, 'user_123');
      setGrant(paymentResponse);
    } catch (err: any) {
      setError(err.message || 'Payment failed');
    } finally {
      setIsPaying(false);
    }
  };

  const checkGrantStatus = async () => {
    if (!grant?.grant_id) return;

    try {
      const status = await api.getGrantStatus(grant.grant_id);
      setGrantStatus(status);
    } catch (err) {
      console.error('Failed to check grant status:', err);
    }
  };

  if (loading) {
    return (
      <main className="min-h-screen bg-[#020202] text-white p-8">
        <div className="max-w-4xl mx-auto">Loading...</div>
      </main>
    );
  }

  if (!module || error) {
    return (
      <main className="min-h-screen bg-[#020202] text-white p-8">
        <div className="max-w-4xl mx-auto">
          <div className="text-red-400">{error || 'Module not found'}</div>
          <button
            onClick={() => router.push('/')}
            className="mt-4 px-4 py-2 bg-blue-500 hover:bg-blue-600 rounded-lg"
          >
            Back to Modules
          </button>
        </div>
      </main>
    );
  }

  const rating = module.quality_signals?.avg_rating || 0;
  const uses = module.quality_signals?.total_uses || 0;
  const successRate = ((module.quality_signals?.success_rate || 0) * 100).toFixed(0);

  return (
    <main className="min-h-screen bg-[#020202] text-white p-8">
      <div className="max-w-4xl mx-auto space-y-8">
        <button
          onClick={() => router.push('/')}
          className="flex items-center gap-2 text-white/60 hover:text-white transition-colors"
        >
          <ArrowLeft size={18} />
          Back to Modules
        </button>

        <div className="bg-white/5 border border-white/10 rounded-2xl p-8 space-y-6">
          <div>
            <h1 className="text-4xl font-black mb-4">{module.name}</h1>
            <p className="text-white/80 leading-relaxed">{module.description}</p>
          </div>

          <div className="flex flex-wrap gap-4">
            {module.tags?.map((tag, i) => (
              <span
                key={i}
                className="px-3 py-1 text-xs font-semibold bg-blue-500/20 text-blue-400 rounded-full uppercase tracking-wider"
              >
                {tag}
              </span>
            ))}
          </div>

          <div className="grid grid-cols-3 gap-4 pt-6 border-t border-white/10">
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-2">
                <DollarSign size={20} className="text-blue-400" />
              </div>
              <div className="text-2xl font-bold text-white">${module.price_per_call.toFixed(2)}</div>
              <div className="text-xs text-white/40 mt-1">per call</div>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-2">
                <Star size={20} className="text-yellow-500 fill-yellow-500" />
              </div>
              <div className="text-2xl font-bold text-white">{rating.toFixed(1)}</div>
              <div className="text-xs text-white/40 mt-1">rating</div>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-2">
                <Zap size={20} className="text-green-500" />
              </div>
              <div className="text-2xl font-bold text-white">{successRate}%</div>
              <div className="text-xs text-white/40 mt-1">success rate</div>
            </div>
          </div>

          <div className="pt-6 border-t border-white/10">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold">Access Grant</h2>
              {grant?.receipt?.mock && (
                <span className="px-3 py-1 text-xs font-bold bg-yellow-500/20 text-yellow-400 rounded uppercase">
                  Mock Receipt
                </span>
              )}
            </div>

            {!grant ? (
              <button
                onClick={handlePay}
                disabled={isPaying}
                className="w-full px-6 py-4 bg-blue-500 hover:bg-blue-600 text-white font-bold rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                <Unlock size={20} />
                {isPaying ? 'Processing Payment...' : `Unlock Access ($${module.price_per_call.toFixed(2)})`}
              </button>
            ) : (
              <div className="space-y-4">
                {grantStatus && <TTLCountdown expiresAt={grantStatus.expires_at} />}
                <div className="bg-green-500/10 border border-green-500/20 rounded-xl p-4">
                  <div className="text-sm font-semibold text-green-400 mb-2">Grant Active</div>
                  <div className="text-xs text-white/60 font-mono break-all">{grant.grant_id}</div>
                </div>
              </div>
            )}

            {error && (
              <div className="mt-4 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm">
                {error}
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}

