'use client';

import { useEffect, useState } from 'react';
import { Clock, CheckCircle, XCircle } from 'lucide-react';

interface TTLCountdownProps {
  expiresAt: string;
  onExpired?: () => void;
}

export default function TTLCountdown({ expiresAt, onExpired }: TTLCountdownProps) {
  const [timeRemaining, setTimeRemaining] = useState<number | null>(null);
  const [status, setStatus] = useState<'active' | 'expired'>('active');

  useEffect(() => {
    const updateCountdown = () => {
      const now = new Date().getTime();
      const expiry = new Date(expiresAt).getTime();
      const remaining = Math.max(0, Math.floor((expiry - now) / 1000));

      setTimeRemaining(remaining);

      if (remaining <= 0) {
        setStatus('expired');
        if (onExpired) {
          onExpired();
        }
      } else {
        setStatus('active');
      }
    };

    updateCountdown();
    const interval = setInterval(updateCountdown, 1000);

    return () => clearInterval(interval);
  }, [expiresAt, onExpired]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  if (status === 'expired') {
    return (
      <div className="flex items-center gap-2 px-4 py-2 bg-red-500/20 border border-red-500/30 rounded-lg">
        <XCircle size={16} className="text-red-500" />
        <span className="text-sm font-semibold text-red-400">Grant Expired</span>
      </div>
    );
  }

  if (timeRemaining === null) {
    return null;
  }

  const isWarning = timeRemaining < 30;

  return (
    <div
      className={`flex items-center gap-2 px-4 py-2 rounded-lg border ${
        isWarning
          ? 'bg-yellow-500/20 border-yellow-500/30'
          : 'bg-green-500/20 border-green-500/30'
      }`}
    >
      <Clock size={16} className={isWarning ? 'text-yellow-500' : 'text-green-500'} />
      <span
        className={`text-sm font-mono font-semibold ${
          isWarning ? 'text-yellow-400' : 'text-green-400'
        }`}
      >
        {formatTime(timeRemaining)}
      </span>
      <span className="text-xs text-white/40">remaining</span>
    </div>
  );
}

