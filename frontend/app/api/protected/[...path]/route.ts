import { NextRequest, NextResponse } from 'next/server';

// Backend URL - must be set in environment variables, no hardcoded fallback
const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL;

if (!BACKEND_URL) {
  console.error('NEXT_PUBLIC_API_URL is not set. Please configure it in .env.local');
}

/**
 * Catch-all protected API route that proxies to FastAPI backend
 * Handles paths like /api/protected/modules/:id, /api/protected/pay, etc.
 * This route is protected by x402 payment middleware
 */
async function handleRequest(
  request: NextRequest,
  method: string,
  { params }: { params: Promise<{ path: string[] }> }
) {
  try {
    if (!BACKEND_URL) {
      return NextResponse.json(
        { error: 'Backend URL not configured. Please set NEXT_PUBLIC_API_URL in .env.local' },
        { status: 500 }
      );
    }
    
    // Await params (Next.js 16+ makes params async)
    const resolvedParams = await params;
    // Reconstruct the path from the catch-all parameter
    const pathSegments = resolvedParams.path || [];
    const path = '/' + pathSegments.join('/');
    
    // Forward query parameters
    const url = new URL(request.url);
    const searchParams = url.searchParams.toString();
    const queryString = searchParams ? `?${searchParams}` : '';
    
    // Proxy to FastAPI backend
    const backendUrl = `${BACKEND_URL}${path}${queryString}`;
    
    // Get request body for POST/PUT/PATCH
    let body: any = undefined;
    if (method !== 'GET' && method !== 'DELETE') {
      try {
        body = await request.json();
      } catch {
        // No body or invalid JSON, that's okay
      }
    }
    
    // Forward request to backend
    // Forward x402 receipt headers from middleware to backend
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };
    
    // Forward x402 receipt headers (middleware sets these after payment)
    const x402Headers = [
      'x-x402-receipt',
      'x-x402-payment-receipt',
      'x-payment-receipt',
      'x-x402-receipt-json',
      'authorization',
    ];
    
    for (const headerName of x402Headers) {
      const headerValue = request.headers.get(headerName);
      if (headerValue) {
        headers[headerName] = headerValue;
      }
    }
    
    const response = await fetch(backendUrl, {
      method,
      headers,
      ...(body && { body: JSON.stringify(body) }),
      cache: 'no-store',
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ 
        detail: response.statusText,
        status: response.status 
      }));
      return NextResponse.json(
        { error: 'Backend request failed', ...errorData },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error: any) {
    console.error(`Protected API proxy error (${method}):`, error);
    return NextResponse.json(
      { error: 'Internal server error', message: error.message },
      { status: 500 }
    );
  }
}

export async function GET(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  return handleRequest(request, 'GET', context);
}

export async function POST(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  return handleRequest(request, 'POST', context);
}

export async function PUT(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  return handleRequest(request, 'PUT', context);
}

export async function PATCH(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  return handleRequest(request, 'PATCH', context);
}

export async function DELETE(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  return handleRequest(request, 'DELETE', context);
}

