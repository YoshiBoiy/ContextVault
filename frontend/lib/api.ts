/** API client utilities for ContextVault x402 MVP */

// Use protected routes (via x402 middleware) - disabled by default for demo
// Set NEXT_PUBLIC_USE_X402_PROTECTED=true to enable x402 middleware
const USE_PROTECTED_ROUTES = process.env.NEXT_PUBLIC_USE_X402_PROTECTED === 'true';
const API_BASE_URL = USE_PROTECTED_ROUTES 
  ? '/api/protected' // Protected via x402 middleware - handles all payments
  : (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'); // Direct backend (default for demo)

export interface Module {
  _id?: string;
  module_id: string;
  name: string;
  description: string;
  endpoint: string;
  price_per_call: number;
  provider: string;
  category: string;
  tags: string[];
  embedding?: number[];
  quality_signals: {
    avg_rating: number;
    total_uses: number;
    success_rate: number;
    last_updated?: string;
  };
  status: string;
  version: number;
  created_at?: string;
  updated_at?: string;
}

export interface ModuleSearchResult {
  module_id: string;
  name: string;
  description: string;
  score: number;
  price_per_call: number;
  quality_signals: Module['quality_signals'];
  category?: string;
  tags?: string[];
}

export interface PaymentResponse {
  payment_id: string;
  grant_id: string;
  expires_at: string;
  receipt: {
    x402_tx_hash: string;
    timestamp: string;
    payer_address: string;
    payee_address: string;
    amount: string;
    currency: string;
    network: string;
    verification_url?: string;
    signed_receipt?: string;
    mock?: boolean;
  };
}

export interface GrantStatus {
  grant_id: string;
  status: 'active' | 'expired';
  expires_at: string;
  time_remaining_seconds?: number | null;
}

export interface OrchestrateRequest {
  prompt: string;
  modules?: string[];
}

export interface OrchestrationStage {
  module: string;
  output?: string;
  payment_id?: string;
  status: string;
  block_reason?: string;
  suggested_rewrite?: string;
  execution_time_ms?: number;
}

export interface OrchestrateResponse {
  orchestration_id: string;
  draft: string;
  stages: OrchestrationStage[];
  final_output: string;
  payment_chain: string[];
  total_cost: number;
  execution_time_ms: number;
}

export interface PaymentChainItem {
  payment_id: string;
  payer: string;
  payee: string;
  amount: number;
  receipt: PaymentResponse['receipt'];
  created_at: string;
}

export interface PaymentChainResponse {
  payment_chain: PaymentChainItem[];
  depth: number;
}

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ message: response.statusText }));
    throw new Error(error.message || error.detail || 'API request failed');
  }

  return response.json();
}

export const api = {
  // Modules
  listModules: async (page = 1, limit = 20, category?: string, sort = 'rating') => {
    const params = new URLSearchParams({
      page: page.toString(),
      limit: limit.toString(),
      sort,
    });
    if (category) params.append('category', category);
    return fetchAPI<{ modules: Module[]; total: number; page: number; limit: number }>(
      `/modules?${params.toString()}`
    );
  },

  getModule: async (moduleId: string) => {
    return fetchAPI<Module>(`/modules/${moduleId}`);
  },

  searchModules: async (query: string, limit = 10) => {
    return fetchAPI<{ results: ModuleSearchResult[]; query_embedding?: number[] }>('/modules/search', {
      method: 'POST',
      body: JSON.stringify({ query, limit }),
    });
  },

  // Payments
  getQuote: async (moduleId: string, invocations = 1) => {
    return fetchAPI<{ module_id: string; price: number; currency: string; quote_id: string }>('/quote', {
      method: 'POST',
      body: JSON.stringify({ module_id: moduleId, invocations }),
    });
  },

  createPayment: async (moduleId: string, payer = 'user_123', quoteId?: string) => {
    return fetchAPI<PaymentResponse>('/pay', {
      method: 'POST',
      body: JSON.stringify({ module_id: moduleId, payer, quote_id: quoteId }),
    });
  },

  getPaymentChain: async (paymentId: string) => {
    return fetchAPI<PaymentChainResponse>(`/payments/${paymentId}/chain`);
  },

  getGrantStatus: async (grantId: string) => {
    return fetchAPI<GrantStatus>(`/grants/${grantId}/status`);
  },

  // Orchestration
  orchestrate: async (request: OrchestrateRequest) => {
    return fetchAPI<OrchestrateResponse>('/orchestrate', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  // Usage events
  getUsageEvents: async (moduleId?: string, limit = 50) => {
    const params = new URLSearchParams({ limit: limit.toString() });
    if (moduleId) params.append('module_id', moduleId);
    return fetchAPI<{ events: any[]; total: number }>(`/usage_events?${params.toString()}`);
  },

  // Payments/Logs
  listPayments: async (limit = 50, payer?: string, moduleId?: string) => {
    const params = new URLSearchParams({ limit: limit.toString() });
    if (payer) params.append('payer', payer);
    if (moduleId) params.append('module_id', moduleId);
    return fetchAPI<{ payments: any[]; total: number }>(`/payments?${params.toString()}`);
  },
};

