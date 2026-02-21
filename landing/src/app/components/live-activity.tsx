'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { X, Activity } from 'lucide-react';

interface ActivityItem {
  id: string;
  type: 'visit' | 'demo' | 'github';
  location: string;
  time: string;
}

export function LiveActivity() {
  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [isVisible, setIsVisible] = useState(true);

  useEffect(() => {
    // Static recent activities (realistic data)
    const recentActivities: ActivityItem[] = [
      { id: '1', type: 'visit', location: 'San Francisco', time: '2m ago' },
      { id: '2', type: 'demo', location: 'London', time: '5m ago' },
      { id: '3', type: 'github', location: 'Tokyo', time: '12m ago' },
    ];
    
    setActivities(recentActivities);
  }, []);

  if (!isVisible) {
    return (
      <button
        onClick={() => setIsVisible(true)}
        className="fixed bottom-4 left-4 z-40 w-10 h-10 bg-slate-900/80 backdrop-blur border border-slate-700 rounded-full flex items-center justify-center hover:bg-slate-800 transition-colors"
        title="Show Live Activity"
      >
        <Activity className="w-4 h-4 text-slate-400" />
      </button>
    );
  }

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed bottom-4 left-4 z-40"
    >
      <div className="bg-slate-900/80 backdrop-blur border border-slate-800 rounded-xl p-4 w-64 hover:bg-slate-900/90 transition-colors">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span className="text-xs text-slate-400 font-medium uppercase tracking-wider">Live Activity</span>
          </div>
          <button
            onClick={() => setIsVisible(false)}
            className="text-slate-500 hover:text-white transition-colors p-1 hover:bg-slate-800 rounded"
            title="Hide Live Activity"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        
        <div className="space-y-2">
          {activities.map((activity, i) => (
            <motion.div
              key={activity.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="flex items-center gap-3 text-xs"
            >
              <span className="text-lg">
                {activity.type === 'visit' && '👀'}
                {activity.type === 'demo' && '🎮'}
                {activity.type === 'github' && '⭐'}
              </span>
              <span className="text-slate-300 flex-1">
                Someone from {activity.location}
              </span>
              <span className="text-slate-500">{activity.time}</span>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
