import { Loader2 } from 'lucide-react';

export function LoadingFallback() {
  return (
    <div className="h-full w-full flex items-center justify-center bg-slate-900">
      <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
    </div>
  );
}
