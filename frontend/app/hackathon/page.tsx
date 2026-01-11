'use client';

import { useState, useEffect } from 'react';
import { Search, Lock, Unlock, Sparkles, Clock, AlertCircle, CheckCircle, Eye, CreditCard, Key, Zap } from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface MemoryPack {
  memory_id: string;
  title: string;
  tags: string[];
  priceUsd: number;
  confidenceScore: number;
  previewRedacted: string;
  score?: number;
}

interface UnlockResponse {
  grant_id: string;
  memory_id: string;
  expires_at: string;
  payment_id: string;
}

interface Answer {
  question: string;
  answer: string;
  used_memory: boolean;
  memory_title?: string;
  sources?: string[];
}

export default function HackathonDemo() {
  const [question, setQuestion] = useState('How do I screen a new customer for sanctions and verify their identity during account onboarding?');
  const [baselineAnswer, setBaselineAnswer] = useState<Answer | null>(null);
  const [improvedAnswer, setImprovedAnswer] = useState<Answer | null>(null);
  const [memoryPackUsed, setMemoryPackUsed] = useState<MemoryPack | null>(null);
  const [allMatches, setAllMatches] = useState<MemoryPack[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [paymentInfo, setPaymentInfo] = useState<{grant_id: string, payment_id: string} | null>(null);
  const [showX402Flow, setShowX402Flow] = useState(false);
  const [x402Step, setX402Step] = useState(0);

  const autoImprove = async () => {
    setLoading(true);
    setError(null);
    setBaselineAnswer(null);
    setImprovedAnswer(null);
    setMemoryPackUsed(null);
    setShowX402Flow(true);
    setX402Step(0);
    
    try {
      // Step 1: Search
      setX402Step(1);
      await new Promise(resolve => setTimeout(resolve, 800));
      
      // Step 2: X402 Payment
      setX402Step(2);
      await new Promise(resolve => setTimeout(resolve, 800));
      
      // Step 3: Unlock & Generate
      setX402Step(3);
      
      const res = await fetch(`${API_BASE}/api/demo/auto-improve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      });
      
      if (!res.ok) throw new Error('Failed to auto-improve');
      
      const data = await res.json();
      setBaselineAnswer(data.baseline);
      setImprovedAnswer(data.improved);
      setMemoryPackUsed(data.memory_pack_used);
      setAllMatches(data.all_matches || []);
      setPaymentInfo({
        grant_id: data.grant_id,
        payment_id: data.payment_id
      });
      
      setX402Step(4);
      await new Promise(resolve => setTimeout(resolve, 500));
      setShowX402Flow(false);
    } catch (err: any) {
      setError(err.message);
      setShowX402Flow(false);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setBaselineAnswer(null);
    setImprovedAnswer(null);
    setMemoryPackUsed(null);
    setAllMatches([]);
    setPaymentInfo(null);
    setError(null);
    setShowX402Flow(false);
    setX402Step(0);
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-5xl font-black bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            ContextVault AI Demo
          </h1>
          <p className="text-lg text-white/60">
            Powered by <span className="text-blue-400 font-semibold">X402 Payment Protocol</span> • Intelligent Context Access
          </p>
          <div className="flex items-center justify-center gap-6 text-sm text-white/40 mt-3">
            <div className="flex items-center gap-2">
              <Zap size={16} className="text-yellow-400" />
              Voyage AI Search
            </div>
            <div className="flex items-center gap-2">
              <Sparkles size={16} className="text-purple-400" />
              Google Gemini
            </div>
            <div className="flex items-center gap-2">
              <CreditCard size={16} className="text-green-400" />
              X402 Protocol
            </div>
          </div>
        </div>

        {/* X402 Payment Flow Visualization */}
        {showX402Flow && (
          <div className="bg-gradient-to-r from-blue-500/20 to-purple-500/20 backdrop-blur border-2 border-blue-400/50 rounded-2xl p-6 space-y-4">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-full bg-blue-500 flex items-center justify-center">
                <CreditCard className="text-white" size={20} />
              </div>
              <div>
                <h3 className="text-xl font-bold text-blue-200">X402 Payment Protocol Active</h3>
                <p className="text-sm text-blue-300/70">Microtransaction-based context access</p>
              </div>
            </div>
            
            <div className="grid grid-cols-4 gap-3">
              {/* Step 1: Search */}
              <div className={`p-4 rounded-xl border-2 transition-all ${x402Step >= 1 ? 'bg-blue-500/20 border-blue-400' : 'bg-white/5 border-white/10'}`}>
                <div className="flex items-center gap-2 mb-2">
                  <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${x402Step >= 1 ? 'bg-blue-500 text-white' : 'bg-white/10 text-white/40'}`}>1</div>
                  <Search size={16} className={x402Step >= 1 ? 'text-blue-400' : 'text-white/40'} />
                </div>
                <div className={`text-sm font-semibold ${x402Step >= 1 ? 'text-blue-200' : 'text-white/40'}`}>Vector Search</div>
                <div className={`text-xs mt-1 ${x402Step >= 1 ? 'text-blue-300/70' : 'text-white/30'}`}>Voyage AI embeddings</div>
              </div>
              
              {/* Step 2: X402 Payment */}
              <div className={`p-4 rounded-xl border-2 transition-all ${x402Step >= 2 ? 'bg-green-500/20 border-green-400' : 'bg-white/5 border-white/10'}`}>
                <div className="flex items-center gap-2 mb-2">
                  <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${x402Step >= 2 ? 'bg-green-500 text-white' : 'bg-white/10 text-white/40'}`}>2</div>
                  <CreditCard size={16} className={x402Step >= 2 ? 'text-green-400' : 'text-white/40'} />
                </div>
                <div className={`text-sm font-semibold ${x402Step >= 2 ? 'text-green-200' : 'text-white/40'}`}>X402 Payment</div>
                <div className={`text-xs mt-1 ${x402Step >= 2 ? 'text-green-300/70' : 'text-white/30'}`}>Microtransaction</div>
              </div>
              
              {/* Step 3: Grant Access */}
              <div className={`p-4 rounded-xl border-2 transition-all ${x402Step >= 3 ? 'bg-purple-500/20 border-purple-400' : 'bg-white/5 border-white/10'}`}>
                <div className="flex items-center gap-2 mb-2">
                  <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${x402Step >= 3 ? 'bg-purple-500 text-white' : 'bg-white/10 text-white/40'}`}>3</div>
                  <Key size={16} className={x402Step >= 3 ? 'text-purple-400' : 'text-white/40'} />
                </div>
                <div className={`text-sm font-semibold ${x402Step >= 3 ? 'text-purple-200' : 'text-white/40'}`}>Access Grant</div>
                <div className={`text-xs mt-1 ${x402Step >= 3 ? 'text-purple-300/70' : 'text-white/30'}`}>Unlock context pack</div>
              </div>
              
              {/* Step 4: AI Generation */}
              <div className={`p-4 rounded-xl border-2 transition-all ${x402Step >= 4 ? 'bg-yellow-500/20 border-yellow-400' : 'bg-white/5 border-white/10'}`}>
                <div className="flex items-center gap-2 mb-2">
                  <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${x402Step >= 4 ? 'bg-yellow-500 text-white' : 'bg-white/10 text-white/40'}`}>4</div>
                  <Sparkles size={16} className={x402Step >= 4 ? 'text-yellow-400' : 'text-white/40'} />
                </div>
                <div className={`text-sm font-semibold ${x402Step >= 4 ? 'text-yellow-200' : 'text-white/40'}`}>AI Generate</div>
                <div className={`text-xs mt-1 ${x402Step >= 4 ? 'text-yellow-300/70' : 'text-white/30'}`}>Enhanced with context</div>
              </div>
            </div>
          </div>
        )}

        {/* Error Display */}
        {error && (
          <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-4 flex items-start gap-3">
            <AlertCircle className="text-red-400 flex-shrink-0 mt-0.5" size={20} />
            <div className="text-red-200">{error}</div>
          </div>
        )}

        {/* Question Input */}
        <div className="bg-white/5 backdrop-blur border border-white/10 rounded-2xl p-6 space-y-4">
          <div className="flex items-center gap-2">
            <Sparkles className="text-blue-400" size={24} />
            <h2 className="text-2xl font-bold">Ask Your Question</h2>
          </div>
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-blue-500/50 resize-none"
            rows={3}
            placeholder="What would you like to know about fintech operations?"
          />
          <div className="flex gap-3">
            <button
              onClick={autoImprove}
              disabled={loading || !question.trim()}
              className="flex-1 px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 hover:from-blue-600 hover:to-purple-600 disabled:from-gray-500 disabled:to-gray-600 disabled:cursor-not-allowed rounded-xl font-semibold transition-all flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Processing...
                </>
              ) : (
                <>
                  <Sparkles size={20} />
                  Generate Smart Answer
                </>
              )}
            </button>
            {(baselineAnswer || improvedAnswer) && (
              <button
                onClick={reset}
                className="px-6 py-3 bg-white/10 hover:bg-white/20 rounded-xl font-semibold transition-colors"
              >
                Reset
              </button>
            )}
          </div>
        </div>

        {/* Results: Side-by-side comparison */}
        {baselineAnswer && improvedAnswer && (
          <div className="grid md:grid-cols-2 gap-6">
            {/* Baseline Answer */}
            <div className="bg-white/5 backdrop-blur border border-white/10 rounded-2xl p-6 space-y-4">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-gray-500/20 flex items-center justify-center">
                  <span className="text-gray-400 text-sm">❌</span>
                </div>
                <h3 className="text-xl font-bold">Generic Answer</h3>
                <span className="text-xs bg-gray-500/20 text-gray-300 px-2 py-1 rounded-full">No Context</span>
              </div>
              <div className="bg-black/20 rounded-xl p-4 text-white/70 text-sm leading-relaxed max-h-96 overflow-y-auto">
                {baselineAnswer.answer}
              </div>
            </div>

            {/* Improved Answer */}
            <div className="bg-white/5 backdrop-blur border border-green-500/30 rounded-2xl p-6 space-y-4">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-green-500/20 flex items-center justify-center">
                  <CheckCircle className="text-green-400" size={20} />
                </div>
                <h3 className="text-xl font-bold text-green-300">Context-Enhanced Answer</h3>
                <span className="text-xs bg-green-500/20 text-green-300 px-2 py-1 rounded-full">via X402</span>
              </div>
              
              {/* X402 Payment Details */}
              {paymentInfo && memoryPackUsed && (
                <div className="bg-gradient-to-r from-green-500/20 to-blue-500/20 border border-green-400/30 rounded-xl p-4 space-y-3">
                  <div className="flex items-center gap-2 text-green-300 font-semibold">
                    <CreditCard size={16} />
                    <span>X402 Payment Confirmed</span>
                  </div>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div className="bg-black/20 rounded-lg p-2">
                      <div className="text-xs text-white/50">Payment ID</div>
                      <div className="font-mono text-xs text-white/90 truncate">{paymentInfo.payment_id}</div>
                    </div>
                    <div className="bg-black/20 rounded-lg p-2">
                      <div className="text-xs text-white/50">Amount</div>
                      <div className="font-bold text-green-400">${memoryPackUsed.priceUsd?.toFixed(4)}</div>
                    </div>
                    <div className="bg-black/20 rounded-lg p-2">
                      <div className="text-xs text-white/50">Grant ID</div>
                      <div className="font-mono text-xs text-white/90 truncate">{paymentInfo.grant_id}</div>
                    </div>
                    <div className="bg-black/20 rounded-lg p-2">
                      <div className="text-xs text-white/50">Protocol</div>
                      <div className="font-bold text-blue-400">X402</div>
                    </div>
                  </div>
                </div>
              )}
              
              {/* Memory Pack Used Badge */}
              {memoryPackUsed && (
                <div className="bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-blue-400/30 rounded-xl p-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="text-xs text-blue-300 mb-1 flex items-center gap-2">
                        <Unlock size={14} />
                        Unlocked Context Pack:
                      </div>
                      <div className="font-semibold text-blue-200">{memoryPackUsed.title}</div>
                      <div className="flex gap-2 mt-2 flex-wrap">
                        {memoryPackUsed.tags?.slice(0, 3).map(tag => (
                          <span key={tag} className="px-2 py-0.5 bg-purple-500/20 text-purple-300 text-xs rounded-full">
                            {tag}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-xs text-white/50">Match Score</div>
                      <div className="text-lg font-bold text-green-400">{((memoryPackUsed.score || 0) * 10).toFixed(0)}%</div>
                    </div>
                  </div>
                </div>
              )}

              <div className="bg-black/20 rounded-xl p-4 text-white/90 text-sm leading-relaxed max-h-96 overflow-y-auto">
                {improvedAnswer.answer}
              </div>
            </div>
          </div>
        )}

        {/* Alternative Matches */}
        {allMatches && allMatches.length > 1 && (
          <div className="bg-white/5 backdrop-blur border border-white/10 rounded-2xl p-6 space-y-4">
            <h3 className="text-lg font-bold flex items-center gap-2">
              <Search size={20} className="text-purple-400" />
              Other Relevant Context Packs
            </h3>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {allMatches.slice(1).map((match) => (
                <div key={match.memory_id} className="bg-white/5 border border-white/10 rounded-lg p-3">
                  <div className="font-semibold text-sm text-white/90">{match.title}</div>
                  <div className="flex gap-1 mt-2 flex-wrap">
                    {match.tags?.slice(0, 2).map(tag => (
                      <span key={tag} className="px-1.5 py-0.5 bg-purple-500/20 text-purple-300 text-xs rounded">
                        {tag}
                      </span>
                    ))}
                  </div>
                  <div className="mt-2 text-xs text-white/50">
                    ${match.priceUsd?.toFixed(3)} • {((match.score || 0) * 10).toFixed(0)}% match
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
