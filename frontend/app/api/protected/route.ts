import { NextRequest, NextResponse } from 'next/server';

const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

/**
 * Protected API route that proxies to FastAPI backend
 * This route is protected by x402 payment middleware
 * Users must make a payment before accessing backend APIs
 */
export async function GET(
  request: NextRequest,
  { params }: { params: { slug?: string[] } }
) {
  try {
    // Get the path after /api/protected
    const url = new URL(request.url);
    const path = url.pathname.replace('/api/protected', '') || '/';
    
    // Forward query parameters
    const searchParams = url.searchParams.toString();
    const queryString = searchParams ? `?${searchParams}` : '';
    
    // Proxy to FastAPI backend
    const backendUrl = `${BACKEND_URL}${path}${queryString}`;
    
    const response = await fetch(backendUrl, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        // Forward any authorization headers from the request
        ...(request.headers.get('authorization') && {
          authorization: request.headers.get('authorization')!,
        }),
      },
      cache: 'no-store',
    });

    if (!response.ok) {
      return NextResponse.json(
        { error: 'Backend request failed', status: response.status },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error: any) {
    console.error('Protected API proxy error:', error);
    return NextResponse.json(
      { error: 'Internal server error', message: error.message },
      { status: 500 }
    );
  }
}

export async function POST(
  request: NextRequest,
  { params }: { params: { slug?: string[] } }
) {
  try {
    // Get the path after /api/protected
    const url = new URL(request.url);
    const path = url.pathname.replace('/api/protected', '') || '/';
    
    // Get request body
    const body = await request.json().catch(() => ({}));
    
    // Forward query parameters
    const searchParams = url.searchParams.toString();
    const queryString = searchParams ? `?${searchParams}` : '';
    
    // Proxy to FastAPI backend
    const backendUrl = `${BACKEND_URL}${path}${queryString}`;
    
    const response = await fetch(backendUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        // Forward any authorization headers from the request
        ...(request.headers.get('authorization') && {
          authorization: request.headers.get('authorization')!,
        }),
      },
      body: JSON.stringify(body),
      cache: 'no-store',
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: response.statusText }));
      return NextResponse.json(
        { error: 'Backend request failed', ...errorData, status: response.status },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error: any) {
    console.error('Protected API proxy error:', error);
    return NextResponse.json(
      { error: 'Internal server error', message: error.message },
      { status: 500 }
    );
  }
}

// Support other HTTP methods
export async function PUT(request: NextRequest) {
  return handleMethod(request, 'PUT');
}

export async function PATCH(request: NextRequest) {
  return handleMethod(request, 'PATCH');
}

export async function DELETE(request: NextRequest) {
  return handleMethod(request, 'DELETE');
}

async function handleMethod(request: NextRequest, method: string) {
  try {
    const url = new URL(request.url);
    const path = url.pathname.replace('/api/protected', '') || '/';
    const searchParams = url.searchParams.toString();
    const queryString = searchParams ? `?${searchParams}` : '';
    const backendUrl = `${BACKEND_URL}${path}${queryString}`;
    
    const body = method !== 'GET' && method !== 'DELETE'
      ? await request.json().catch(() => ({}))
      : undefined;
    
    const response = await fetch(backendUrl, {
      method,
      headers: {
        'Content-Type': 'application/json',
        ...(request.headers.get('authorization') && {
          authorization: request.headers.get('authorization')!,
        }),
      },
      ...(body && { body: JSON.stringify(body) }),
      cache: 'no-store',
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: response.statusText }));
      return NextResponse.json(
        { error: 'Backend request failed', ...errorData, status: response.status },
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

