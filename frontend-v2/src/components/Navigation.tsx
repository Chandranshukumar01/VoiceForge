import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { LayoutDashboard, Mic, ShieldAlert, Bot, History, Settings } from 'lucide-react';

const Navigation: React.FC = () => {
  const location = useLocation();

  const navItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
    { name: 'Transcribe', path: '/transcribe', icon: Mic },
    { name: 'Legal Mode', path: '/legal', icon: ShieldAlert },
    { name: 'Jarvis Agent', path: '/agent', icon: Bot },
    { name: 'History', path: '/history', icon: History },
  ];

  return (
    <nav className="fixed left-0 top-0 h-screen w-64 bg-lumina-base border-r border-lumina-border p-6 space-y-8 hidden md:block">
      <div className="flex items-center space-x-3 mb-10">
        <div className="w-10 h-10 bg-lumina-accent rounded-xl flex items-center justify-center">
          <Mic className="text-slate-900 w-6 h-6" />
        </div>
        <span className="text-2xl font-bold tracking-tight">VoiceForge</span>
      </div>

      <div className="space-y-2">
        {navItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={`
              flex items-center space-x-3 p-3 rounded-xl transition-all
              ${location.pathname === item.path
                ? 'bg-lumina-accent text-slate-900 font-bold shadow-lg shadow-lumina-accent/20'
                : 'text-slate-400 hover:bg-slate-800 hover:text-white'}
            `}
          >
            <item.icon className="w-5 h-5" />
            <span>{item.name}</span>
          </Link>
        ))}
      </div>

      <div className="absolute bottom-10 left-6 right-6">
        <Link to="/settings" className="flex items-center space-x-3 text-slate-400 hover:text-white transition-colors">
          <Settings className="w-5 h-5" />
          <span>Settings</span>
        </Link>
      </div>
    </nav>
  );
};

export default Navigation;
