'use client';

import { useState, useEffect } from 'react';
import { FileText, DollarSign, Clock, CheckCircle, XCircle, ExternalLink, Filter } from 'lucide-react';
import { api } from '@/lib/api';
import Link from 'next/link';

interface Payment {
  _id: string;
  payment_id: string;
  payer: string;
  payee: string;
  amount: number;
  currency: string;
  status: string;
  receipt: {
    x402_tx_hash: string;
    timestamp: string;
    payer_address: string;
    payee_address: string;
    amount: string;
    currency: string;
    network: string;
    mock?: boolean;
  };
  created_at: string;
  grants?: Array<{
    grant_id: string;
    module_id: string;
    granted_to: string;
    expires_at: string;
    status: string;
  }>;
}

export default function LogsPage() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filterPayer, setFilterPayer] = useState<string>('');

  useEffect(() => {
    loadPayments();
    // Refresh every 10 seconds
    const interval = setInterval(loadPayments, 10000);
    return () => clearInterval(interval);
  }, [filterPayer]);

  const loadPayments = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await api.listPayments(100, filterPayer || undefined);
      setPayments(response.payments || []);
    } catch (err: any) {
      setError(err.message || 'Failed to load payment logs');
      console.error('Failed to load payments:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleString();
    } catch {
      return dateString;
    }
  };

  const extractModuleId = (payee: string) => {
    if (payee.startsWith('module:')) {
      return payee.replace('module:', '');
    }
    return payee;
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
            <div className="flex items-center gap-4">
              <Link href="/" className="text-white/60 hover:text-white transition-colors">
                ← Back to Modules
              </Link>
            </div>
            <h1 className="text-6xl lg:text-8xl font-black italic tracking-tighter leading-none">
              PURCHASE<span className="text-white/40">LOGS</span>
            </h1>
            <p className="max-w-md text-sm text-white/40 font-medium leading-relaxed uppercase tracking-[0.1em]">
              Transaction history and payment receipts
            </p>
          </div>
          <button
            onClick={loadPayments}
            className="px-6 py-3 bg-blue-500 hover:bg-blue-600 text-white font-bold rounded-xl transition-colors flex items-center gap-2"
          >
            Refresh
          </button>
        </header>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <Filter size={16} className="text-white/40" />
            <span className="text-sm text-white/60">Filter by Payer:</span>
          </div>
          <input
            type="text"
            value={filterPayer}
            onChange={(e) => setFilterPayer(e.target.value)}
            placeholder="Enter payer ID (e.g., demo_agent_001)"
            className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-white/30 focus:outline-none focus:border-blue-500/50"
          />
          {filterPayer && (
            <button
              onClick={() => setFilterPayer('')}
              className="px-4 py-2 text-sm text-white/60 hover:text-white transition-colors"
            >
              Clear
            </button>
          )}
        </div>

        {/* Stats */}
        {!loading && payments.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white/5 border border-white/10 rounded-xl p-4">
              <div className="text-sm text-white/60 mb-1">Total Transactions</div>
              <div className="text-3xl font-bold">{payments.length}</div>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-xl p-4">
              <div className="text-sm text-white/60 mb-1">Total Value</div>
              <div className="text-3xl font-bold">
                ${payments.reduce((sum, p) => sum + p.amount, 0).toFixed(2)}
              </div>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-xl p-4">
              <div className="text-sm text-white/60 mb-1">Active Grants</div>
              <div className="text-3xl font-bold">
                {payments.reduce((sum, p) => sum + (p.grants?.length || 0), 0)}
              </div>
            </div>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 text-red-400">
            {error}
          </div>
        )}

        {/* Loading State */}
        {loading && payments.length === 0 && (
          <div className="text-center py-20 text-white/40">Loading payment logs...</div>
        )}

        {/* Empty State */}
        {!loading && payments.length === 0 && !error && (
          <div className="text-center py-20 space-y-4">
            <FileText size={64} className="mx-auto text-white/20" />
            <div className="text-white/60">No payments found</div>
            <div className="text-sm text-white/40">
              {filterPayer ? 'Try removing the filter or run the demo agent to create transactions.' : 'Run the demo agent to create transactions.'}
            </div>
          </div>
        )}

        {/* Payment List */}
        {!loading && payments.length > 0 && (
          <div className="space-y-4">
            {payments.map((payment) => (
              <div
                key={payment._id}
                className="bg-white/5 border border-white/10 rounded-xl p-6 hover:border-white/20 transition-colors"
              >
                <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-4">
                  <div className="flex-1 space-y-4">
                    {/* Payment Header */}
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center gap-3 mb-2">
                          <h3 className="text-xl font-bold">Payment #{payment.payment_id.slice(-8)}</h3>
                          {payment.receipt.mock && (
                            <span className="px-2 py-1 text-xs font-bold bg-yellow-500/20 text-yellow-400 rounded uppercase">
                              Demo
                            </span>
                          )}
                          {payment.status === 'completed' ? (
                            <CheckCircle size={20} className="text-green-400" />
                          ) : (
                            <XCircle size={20} className="text-red-400" />
                          )}
                        </div>
                        <div className="text-sm text-white/60 font-mono">{payment.payment_id}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-2xl font-bold">${payment.amount.toFixed(2)}</div>
                        <div className="text-sm text-white/60">{payment.currency}</div>
                      </div>
                    </div>

                    {/* Payment Details */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div>
                        <div className="text-white/60 mb-1">Payer</div>
                        <div className="font-mono">{payment.payer}</div>
                      </div>
                      <div>
                        <div className="text-white/60 mb-1">Payee</div>
                        <div className="font-mono">{extractModuleId(payment.payee)}</div>
                      </div>
                      <div>
                        <div className="text-white/60 mb-1">Transaction Hash</div>
                        <div className="font-mono text-xs break-all">{payment.receipt.x402_tx_hash}</div>
                      </div>
                      <div>
                        <div className="text-white/60 mb-1">Date</div>
                        <div className="flex items-center gap-2">
                          <Clock size={14} className="text-white/40" />
                          {formatDate(payment.created_at)}
                        </div>
                      </div>
                    </div>

                    {/* Grants */}
                    {payment.grants && payment.grants.length > 0 && (
                      <div className="pt-4 border-t border-white/10">
                        <div className="text-sm text-white/60 mb-2">Access Grants:</div>
                        <div className="space-y-2">
                          {payment.grants.map((grant) => (
                            <div
                              key={grant.grant_id}
                              className="bg-white/5 rounded-lg p-3 flex items-center justify-between"
                            >
                              <div>
                                <div className="font-mono text-xs">{grant.grant_id.slice(-12)}</div>
                                <div className="text-xs text-white/60 mt-1">
                                  Module: <Link href={`/modules/${grant.module_id}`} className="text-blue-400 hover:underline">{grant.module_id}</Link>
                                </div>
                              </div>
                              <div className="text-right text-xs">
                                <div className={`px-2 py-1 rounded ${grant.status === 'active' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                                  {grant.status}
                                </div>
                                <div className="text-white/60 mt-1">
                                  Expires: {formatDate(grant.expires_at)}
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
