import React, { useState } from 'react';
import GlassCard from '../components/GlassCard';
import { ShieldCheck, Scale, AlertTriangle, EyeOff } from 'lucide-react';

const LegalMode: React.FC = () => {
  const [text, setText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [results, setResults] = useState<any>(null);

  const handleProcess = async () => {
    setIsProcessing(true);
    // Simulate API call to /api/v1/legal/process
    setTimeout(() => {
      setResults({
        redacted_text: text.replace(/test@example\.com/g, '[REDACTED] (email)'),
        entities: [
          { type: 'party', text: 'Plaintiff' },
          { type: 'obligation', text: 'shall' }
        ],
        compliance_report: {
          compliant: false,
          risk_score: 0.8,
          issues: [{ category: 'GDPR', risk: 'High', detail: 'PII detected' }]
        }
      });
      setIsProcessing(false);
    }, 1500);
  };

  return (
    <div className="min-h-screen bg-lumina-gradient text-white p-8">
      <div className="max-w-6xl mx-auto space-y-8">
        <header className="flex items-center space-x-4">
          <Scale className="w-10 h-10 text-lumina-accent" />
          <div>
            <h1 className="text-4xl font-bold">Legal & Compliance Mode</h1>
            <p className="text-slate-400">Advanced AI for legal-grade transcript analysis</p>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <GlassCard className="space-y-4">
            <h2 className="text-xl font-semibold flex items-center gap-2">
              <ShieldCheck className="text-lumina-accent" /> Input Transcript
            </h2>
            <textarea
              className="w-full h-64 bg-slate-900/50 border border-lumina-border rounded-xl p-4 focus:outline-none focus:ring-2 focus:ring-lumina-accent"
              placeholder="Paste legal transcript here..."
              value={text}
              onChange={(e) => setText(e.target.value)}
            />
            <button
              onClick={handleProcess}
              disabled={isProcessing || !text}
              className="w-full py-3 bg-lumina-accent hover:bg-lumina-accent/80 disabled:opacity-50 text-slate-900 font-bold rounded-xl transition-all"
            >
              {isProcessing ? 'Processing with SOTA AI...' : 'Process Document'}
            </button>
          </GlassCard>

          {results && (
            <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-500">
              <GlassCard className="border-red-500/30">
                <h2 className="text-xl font-semibold flex items-center gap-2">
                  <AlertTriangle className="text-red-400" /> Compliance Risk
                </h2>
                <div className="mt-4 flex items-center justify-between">
                  <div className="text-3xl font-bold text-red-400">
                    {Math.round(results.compliance_report.risk_score * 100)}% Risk
                  </div>
                  <div className="px-3 py-1 bg-red-500/20 text-red-400 rounded-full text-sm border border-red-500/30 font-semibold">
                    HIGH RISK
                  </div>
                </div>
                <ul className="mt-4 space-y-2">
                  {results.compliance_report.issues.map((issue: any, i: number) => (
                    <li key={i} className="text-slate-300 text-sm">• {issue.detail}</li>
                  ))}
                </ul>
              </GlassCard>

              <GlassCard>
                <h2 className="text-xl font-semibold flex items-center gap-2">
                  <EyeOff className="text-lumina-accent" /> Redacted Output
                </h2>
                <div className="mt-4 p-4 bg-slate-900/50 rounded-lg text-slate-300 text-sm font-mono whitespace-pre-wrap">
                  {results.redacted_text}
                </div>
              </GlassCard>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default LegalMode;
