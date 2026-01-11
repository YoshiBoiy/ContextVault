/** API client utilities for ContextVault x402 MVP */

// Use protected routes (via x402 middleware) - disabled by default for easier development
// Set NEXT_PUBLIC_USE_X402_PROTECTED=true to enable x402 payment middleware
const USE_PROTECTED_ROUTES = process.env.NEXT_PUBLIC_USE_X402_PROTECTED === 'true';

// API Base URL - use environment variable, no hardcoded fallback
// Must be set in .env.local or .env for direct backend access
const API_BASE_URL = USE_PROTECTED_ROUTES 
  ? '/api/protected' // Protected via x402 middleware - handles all payments
  : (process.env.NEXT_PUBLIC_API_URL || '/api'); // Default to relative path for same-origin (fallback)

// Warn if using default fallback (for development)
if (!USE_PROTECTED_ROUTES && !process.env.NEXT_PUBLIC_API_URL) {
  if (typeof window !== 'undefined') {
    console.warn('NEXT_PUBLIC_API_URL is not set. Using relative path /api. Please configure it in .env.local for production.');
  }
}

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

export interface ContextItem {
  _id: string;
  pack_id: string;
  space: string;
  type: string;
  content_text: string;
  priority: number;
  score?: number;
  created_at?: string;
  updated_at?: string;
}

export interface ContextSearchResult {
  results: ContextItem[];
  query: string;
  limit: number;
  count: number;
  fallback?: boolean;
}

// Add fallback flag to context items for display
export interface ContextItemWithFallback extends ContextItem {
  fallback?: boolean;
}

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      // Handle 402 Payment Required specially
      if (response.status === 402) {
        const paymentRequiredHeader = response.headers.get('payment-required');
        const errorBody = await response.json().catch(() => ({}));
        
        // Create a special error that includes payment details
        const paymentError: any = new Error(
          'Payment required. Please complete payment to access this resource.'
        );
        paymentError.status = 402;
        paymentError.paymentRequired = true;
        paymentError.paymentHeader = paymentRequiredHeader;
        paymentError.details = errorBody;
        throw paymentError;
      }
      
      // Handle other errors
      const error = await response.json().catch(() => ({ message: response.statusText }));
      const apiError: any = new Error(error.message || error.detail || 'API request failed');
      apiError.status = response.status;
      throw apiError;
    }
    
    return response.json();
  } catch (error: any) {
    // Handle network errors (CORS, connection refused, etc.)
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      const networkError: any = new Error(
        `Failed to connect to API at ${url}. Please ensure the backend is running and NEXT_PUBLIC_API_URL is configured correctly.`
      );
      networkError.status = 0;
      networkError.isNetworkError = true;
      throw networkError;
    }
    // Re-throw other errors
    throw error;
  }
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

  // Context Packs
  listContextPacks: async (space?: string, limit = 100) => {
    const params = new URLSearchParams({ limit: limit.toString() });
    if (space) params.append('space', space);
    return fetchAPI<{ packs: ContextPack[]; count: number }>(`/context-packs?${params.toString()}`);
  },

  getContextPack: async (packId: string) => {
    return fetchAPI<ContextPack>(`/context-packs/${packId}`);
  },

  // Context Items
  listContextItems: async (packId?: string, space?: string, limit = 20) => {
    const params = new URLSearchParams({ limit: limit.toString() });
    if (packId) params.append('pack_id', packId);
    if (space) params.append('space', space);
    return fetchAPI<{ items: ContextItem[]; count: number }>(`/context-items?${params.toString()}`);
  },

  searchContextItems: async (query: string, limit = 10, packId?: string, space?: string, type?: string) => {
    return fetchAPI<ContextSearchResult>('/context-items/search', {
      method: 'POST',
      body: JSON.stringify({ query, limit, pack_id: packId, space, type }),
    });
  },
};

