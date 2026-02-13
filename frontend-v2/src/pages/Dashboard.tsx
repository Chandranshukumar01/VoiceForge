import React from 'react';
import GlassCard from '../components/GlassCard';
import { Activity, Mic, Users, Clock, Zap } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { name: 'Mon', usage: 4000 },
  { name: 'Tue', usage: 3000 },
  { name: 'Wed', usage: 2000 },
  { name: 'Thu', usage: 2780 },
  { name: 'Fri', usage: 1890 },
  { name: 'Sat', usage: 2390 },
  { name: 'Sun', usage: 3490 },
];

const Dashboard: React.FC = () => {
  const stats = [
    { name: 'Total Transcripts', value: '1,284', icon: Mic, color: 'text-blue-400' },
    { name: 'Average Accuracy', value: '98.2%', icon: Zap, color: 'text-yellow-400' },
    { name: 'Speakers Detected', value: '42', icon: Users, color: 'text-green-400' },
    { name: 'Processing Time', value: '0.4s', icon: Clock, color: 'text-purple-400' },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <header>
        <h1 className="text-3xl font-bold">Universal Hub</h1>
        <p className="text-slate-400">Welcome back! Your systems are operating at peak efficiency.</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, i) => (
          <GlassCard key={i} className="flex items-center space-x-4">
            <div className={`p-3 rounded-xl bg-slate-800/50 ${stat.color}`}>
              <stat.icon className="w-6 h-6" />
            </div>
            <div>
              <p className="text-sm text-slate-400">{stat.name}</p>
              <p className="text-2xl font-bold">{stat.value}</p>
            </div>
          </GlassCard>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <GlassCard className="lg:col-span-2 space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold flex items-center gap-2">
              <Activity className="text-lumina-accent" /> Usage Analytics
            </h2>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data}>
                <defs>
                  <linearGradient id="colorUsage" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#38bdf8" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#38bdf8" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis dataKey="name" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                  itemStyle={{ color: '#38bdf8' }}
                />
                <Area type="monotone" dataKey="usage" stroke="#38bdf8" fillOpacity={1} fill="url(#colorUsage)" strokeWidth={3} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard className="space-y-6">
          <h2 className="text-xl font-semibold">Recent Activity</h2>
          <div className="space-y-4">
            {[1, 2, 3, 4].map((item) => (
              <div key={item} className="flex items-center space-x-3 p-3 rounded-lg bg-slate-800/30 border border-lumina-border/50">
                <div className="w-2 h-2 rounded-full bg-lumina-accent"></div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">Meeting_Notes_0{item}.wav</p>
                  <p className="text-xs text-slate-500">Transcribed 2h ago</p>
                </div>
              </div>
            ))}
          </div>
          <button className="w-full py-2 text-sm text-lumina-accent hover:text-white transition-colors">
            View All History
          </button>
        </GlassCard>
      </div>
    </div>
  );
};

export default Dashboard;
