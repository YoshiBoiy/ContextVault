'use client';

import { useState, useEffect } from 'react';
import { ShoppingCart, Star, Download, ShieldCheck, Cpu, Globe, FlaskConical, Search, Bot, ArrowRight, Wallet, CheckCircle2, X } from 'lucide-react';
import { api, Module } from '@/lib/api';

// Reconciling legacy SynapsePack with new Module interface for UI compatibility
interface SynapsePack extends Partial<Module> {
    id: string;
    synapse_id?: string;
    price?: string;
    author?: string;
    rating?: number;
    installs?: string;
}

interface AgentProposal {
    status?: string;
    message?: string;
    recommendation: string;
    reasoning: string;
    x402_payload: {
        recipient_wallet: string;
        amount: string;
        currency: string;
        protocol: string;
        memo: string;
    };
    synapse_data: SynapsePack;
}

export default function Marketplace() {
    const [packs, setPacks] = useState<SynapsePack[]>([]);
    const [loading, setLoading] = useState(true);
    const [searchQuery, setSearchQuery] = useState('');
    const [isSearching, setIsSearching] = useState(false);
    const [proposal, setProposal] = useState<AgentProposal | null>(null);
    const [showPaymentModal, setShowPaymentModal] = useState(false);
    const [isPaying, setIsPaying] = useState(false);
    const [paymentComplete, setPaymentComplete] = useState(false);

    useEffect(() => {
        const loadInitialData = async () => {
            try {
                // Load only from the modules API (not legacy marketplace)
                const moduleData = await api.listModules();
                if (moduleData.modules && moduleData.modules.length > 0) {
                    setPacks(moduleData.modules as unknown as SynapsePack[]);
                } else {
                    console.warn("No modules found in database");
                    setPacks([]);
                }
            } catch (err) {
                console.error("Failed to load modules:", err);
                setPacks([]);
            } finally {
                setLoading(false);
            }
        };
        loadInitialData();
    }, []);

    const handleSearch = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!searchQuery.trim()) return;

        setIsSearching(true);
        setProposal(null);

        try {
            const res = await fetch(`http://localhost:8000/api/marketplace/search?query=${encodeURIComponent(searchQuery)}`, {
                method: 'POST'
            });
            const data = await res.json();

            if (data.status === 'error') {
                console.error("Agent Search Error:", data.message);
                // Handle error state in UI if needed
            } else {
                setProposal(data);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setIsSearching(false);
        }
    };

    const handlePay = async () => {
        setIsPaying(true);
        setTimeout(async () => {
            try {
                const txHash = "0x" + Math.random().toString(16).slice(2, 66);
                const synapseId = proposal?.synapse_data?.module_id || proposal?.synapse_data?.synapse_id;

                await fetch(`http://localhost:8000/api/marketplace/pay?tx_hash=${txHash}&synapse_id=${synapseId}`, {
                    method: 'POST'
                });
                setPaymentComplete(true);
                setIsPaying(false);
            } catch (err) {
                console.error(err);
                setIsPaying(false);
            }
        }, 2000);
    };

    const getCategoryIcon = (category: string = '') => {
        if (category.includes('Legal')) return <ShieldCheck className="text-blue-400" size={18} />;
        if (category.includes('Development')) return <Cpu className="text-purple-400" size={18} />;
        if (category.includes('Marketing')) return <Globe className="text-green-400" size={18} />;
        if (category.includes('Research')) return <FlaskConical className="text-yellow-400" size={18} />;
        return <Download className="text-white/40" size={18} />;
    };

    if (loading) {
        return (
            <div className="h-[600px] flex items-center justify-center">
                <div className="w-12 h-12 border-4 border-blue-500/20 border-t-blue-500 rounded-full animate-spin"></div>
            </div>
        );
    }

    return (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
            <div className="flex justify-between items-center">
                <div className="space-y-1">
                    <h2 className="text-3xl font-black text-white/90 tracking-tighter">NEURAL_MARKET_01</h2>
                    <p className="text-[10px] font-mono text-white/30 uppercase tracking-[0.2em]">Curated high-fidelity memory modules for your swarm.</p>
                </div>
                <div className="px-4 py-2 bg-blue-500/10 border border-blue-500/20 rounded-xl flex items-center gap-3">
                    <div className="text-right">
                        <p className="text-[8px] font-bold text-blue-500/50 uppercase tracking-widest">Balance</p>
                        <p className="text-sm font-black text-blue-400">12.50 NEURO</p>
                    </div>
                </div>
            </div>

            {/* Marketplace Agent Search */}
            <div className="relative group">
                <form onSubmit={handleSearch} className="relative z-10 flex items-center bg-[#080808] border border-white/5 rounded-2xl p-2 pl-6 focus-within:border-blue-500/40 transition-all shadow-2xl">
                    <Search className="text-white/20 mr-4" size={20} />
                    <input
                        type="text"
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        placeholder="Ask the Marketplace Agent: 'I need compliance rules for medical swarms'..."
                        className="flex-1 bg-transparent border-none text-sm font-medium text-white/90 outline-none focus:ring-0 py-3"
                    />
                    <button
                        disabled={isSearching}
                        className="px-6 py-3 bg-blue-600/10 hover:bg-blue-600 border border-blue-600/20 text-blue-400 hover:text-white rounded-xl text-[10px] font-black uppercase tracking-widest transition-all active:scale-95 disabled:opacity-50"
                    >
                        {isSearching ? 'Analyzing...' : 'Request Context'}
                    </button>
                </form>
                <div className="absolute inset-0 bg-blue-500/5 blur-3xl -z-10 opacity-0 group-focus-within:opacity-100 transition-opacity"></div>
            </div>

            {/* Agent Proposal Section */}
            {proposal && proposal.synapse_data && (
                <div className="animate-in fade-in slide-in-from-top-4 duration-500">
                    <div className="bg-gradient-to-r from-blue-500/10 to-purple-500/10 border border-white/10 rounded-3xl p-8 space-y-6 relative overflow-hidden">
                        <div className="absolute top-0 right-0 p-6 opacity-5">
                            <Bot size={120} />
                        </div>

                        <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-xl bg-blue-500 flex items-center justify-center text-white shadow-lg shadow-blue-500/20">
                                <Bot size={20} />
                            </div>
                            <div className="space-y-0.5">
                                <p className="text-[10px] font-black text-blue-400 uppercase tracking-widest leading-none">Marketplace Agent</p>
                                <p className="text-lg font-black text-white/90 tracking-tight">Synapse Proposal Generated</p>
                            </div>
                        </div>

                        <div className="space-y-4 max-w-2xl">
                            <div className="p-4 bg-black/40 backdrop-blur-sm border border-white/5 rounded-2xl">
                                <p className="text-sm text-white/70 italic leading-relaxed">
                                    {proposal.reasoning}
                                </p>
                            </div>

                            <div className="flex items-center gap-4">
                                <div className="flex-1 p-4 bg-white/5 border border-white/5 rounded-2xl flex items-center justify-between">
                                    <div className="flex items-center gap-4">
                                        <div className="w-12 h-12 rounded-xl bg-white/5 flex items-center justify-center text-blue-400 border border-white/10">
                                            {getCategoryIcon(proposal.synapse_data?.category || '')}
                                        </div>
                                        <div>
                                            <p className="text-[10px] font-bold text-white/30 uppercase tracking-widest">Recommended Pack</p>
                                            <p className="text-sm font-bold text-white/90">{proposal.synapse_data?.name || 'Unknown'}</p>
                                        </div>
                                    </div>
                                    <div className="text-right">
                                        <p className="text-[10px] font-bold text-white/30 uppercase tracking-widest">Price</p>
                                        <p className="text-sm font-black text-blue-400">{proposal.synapse_data?.price || (proposal.synapse_data?.price_per_call ? `${proposal.synapse_data.price_per_call} NEURO` : 'N/A')}</p>
                                    </div>
                                </div>

                                <button
                                    onClick={() => setShowPaymentModal(true)}
                                    className="h-full px-8 bg-white text-black font-black text-[10px] uppercase tracking-widest rounded-2xl hover:bg-blue-400 hover:text-white transition-all shadow-xl active:scale-95 flex items-center gap-3 group"
                                >
                                    Proceed to X402 Payment
                                    <ArrowRight size={14} className="group-hover:translate-x-1 transition-transform" />
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {packs.map((pack) => (
                    <div key={pack.module_id || pack.synapse_id || pack.id} className="group relative bg-[#050505] border border-white/5 rounded-3xl p-8 hover:border-white/20 transition-all hover:-translate-y-1">
                        <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity rounded-3xl pointer-events-none"></div>

                        <div className="relative z-10 space-y-6">
                            <div className="flex justify-between items-start">
                                <div className="space-y-2">
                                    <div className="flex items-center gap-2 text-[10px] font-bold text-white/40 uppercase tracking-widest leading-none">
                                        {getCategoryIcon(pack.category)} {pack.category}
                                    </div>
                                    <h3 className="text-xl font-black text-white group-hover:text-blue-400 transition-colors">{pack.name}</h3>
                                </div>
                                <div className="flex items-center gap-1 bg-white/5 px-2 py-1 rounded-lg border border-white/5">
                                    <Star size={12} className="text-yellow-500 fill-yellow-500" />
                                    <span className="text-[10px] font-bold text-white/70">{pack.rating || pack.quality_signals?.avg_rating || '5.0'}</span>
                                </div>
                            </div>

                            <p className="text-xs text-white/40 leading-relaxed min-h-[40px] italic">"{pack.description}"</p>

                            <div className="flex items-center justify-between pt-4 border-t border-white/5">
                                <div className="flex flex-col">
                                    <span className="text-[8px] font-bold text-white/20 uppercase tracking-[0.2em]">Author</span>
                                    <span className="text-xs font-bold text-white/60">{pack.author || pack.provider || 'NeuroBot'}</span>
                                </div>
                                <div className="flex items-center gap-6">
                                    <div className="flex flex-col text-right">
                                        <span className="text-[8px] font-bold text-white/20 uppercase tracking-[0.2em]">Usage</span>
                                        <span className="text-xs font-mono font-bold text-white/60">{pack.installs || pack.quality_signals?.total_uses || '0'}</span>
                                    </div>
                                    <button className="px-5 py-2.5 bg-white text-black font-black text-[10px] uppercase tracking-widest rounded-xl hover:bg-blue-400 hover:text-white transition-all shadow-lg active:scale-95">
                                        Buy {pack.price || (pack.price_per_call ? `${pack.price_per_call} NEURO` : 'Free')}
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            <div className="py-12 border-t border-white/5 flex flex-col items-center gap-4 text-center">
                <div className="w-12 h-12 rounded-full bg-white/5 flex items-center justify-center text-white/20">
                    <FlaskConical size={24} />
                </div>
                <div className="space-y-1">
                    <p className="text-xs font-bold text-white/40 uppercase tracking-[0.3em]">Become an Author</p>
                    <p className="max-w-xs text-[10px] text-white/20 font-mono">Monetize your curated datasets. NeuroVault authors earn royalties on every impulse broadcast.</p>
                </div>
            </div>

            {/* X402 Payment Modal */}
            {showPaymentModal && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-6 bg-black/80 backdrop-blur-md animate-in fade-in duration-300">
                    <div className="relative w-full max-w-md bg-[#080808] border border-white/10 rounded-[2.5rem] p-10 space-y-8 shadow-2xl">
                        <button
                            onClick={() => { setShowPaymentModal(false); setPaymentComplete(false); }}
                            className="absolute top-8 right-8 text-white/20 hover:text-white transition-colors"
                        >
                            <X size={20} />
                        </button>

                        <div className="flex flex-col items-center text-center space-y-4">
                            <div className={`w-20 h-20 rounded-3xl flex items-center justify-center shadow-2xl transition-all duration-700 ${paymentComplete ? 'bg-green-500 scale-110' : 'bg-blue-500/10'}`}>
                                {paymentComplete ? <CheckCircle2 size={40} className="text-white" /> : <Wallet size={40} className="text-blue-400" />}
                            </div>
                            <div className="space-y-1">
                                <h3 className="text-2xl font-black text-white tracking-tight">
                                    {paymentComplete ? 'Transaction Confirmed' : 'X402 Agent Payment'}
                                </h3>
                                <p className="text-[10px] font-bold text-white/20 uppercase tracking-[0.3em]">Coinbase Agentic Protocol</p>
                            </div>
                        </div>

                        {!paymentComplete ? (
                            <>
                                <div className="space-y-4">
                                    <div className="p-6 bg-white/5 border border-white/5 rounded-3xl space-y-4">
                                        <div className="flex justify-between items-center">
                                            <span className="text-[10px] font-bold text-white/30 uppercase tracking-widest">Amount</span>
                                            <span className="text-lg font-black text-white">{proposal?.x402_payload?.amount} {proposal?.x402_payload?.currency}</span>
                                        </div>
                                        <div className="flex justify-between items-center">
                                            <span className="text-[10px] font-bold text-white/30 uppercase tracking-widest">Recipient Agent</span>
                                            <span className="text-[10px] font-mono font-bold text-blue-400 truncate max-w-[150px]">{proposal?.x402_payload?.recipient_wallet}</span>
                                        </div>
                                        <div className="flex justify-between items-center">
                                            <span className="text-[10px] font-bold text-white/30 uppercase tracking-widest">Protocol</span>
                                            <span className="text-[10px] font-black text-purple-400 uppercase tracking-widest">X402 (Coinbase)</span>
                                        </div>
                                    </div>
                                    <div className="p-4 bg-blue-500/5 rounded-2xl italic text-[10px] text-blue-400/60 text-center">
                                        "Memory payload will be broadcast to swarm upon verification."
                                    </div>
                                </div>

                                <button
                                    onClick={handlePay}
                                    disabled={isPaying}
                                    className="w-full py-5 bg-white text-black font-black text-[12px] uppercase tracking-[0.2em] rounded-3xl hover:bg-blue-400 hover:text-white transition-all shadow-xl active:scale-95 disabled:opacity-50"
                                >
                                    {isPaying ? 'Processing Protocol...' : 'Confirm X402 Authorization'}
                                </button>
                            </>
                        ) : (
                            <div className="space-y-6 text-center">
                                <div className="p-6 bg-green-500/10 border border-green-500/20 rounded-3xl text-sm text-green-400 font-medium">
                                    Synapse "{proposal?.synapse_data?.name}" successfully injected into the collective swarm memory!
                                </div>
                                <button
                                    onClick={() => { setShowPaymentModal(false); setPaymentComplete(false); setProposal(null); }}
                                    className="w-full py-4 border border-white/10 text-white/40 font-black text-[10px] uppercase tracking-widest rounded-2xl hover:bg-white/5 hover:text-white transition-all"
                                >
                                    Return to Market
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
