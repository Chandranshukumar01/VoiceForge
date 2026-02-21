'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

interface Activity {
  id: string;
  type: 'visit' | 'demo' | 'github';
  location: string;
  time: string;
}

export function LiveActivity() {
  const [activities, setActivities] = useState<Activity[]>([]);

  useEffect(() => {
    const locations = ['San Francisco', 'London', 'Tokyo', 'Berlin', 'Singapore', 'New York', 'Paris', 'Sydney'];
    const types: Activity['type'][] = ['visit', 'demo', 'github'];
    
    const generateActivity = () => {
      const newActivity: Activity = {
        id: Math.random().toString(36).substr(2, 9),
        type: types[Math.floor(Math.random() * types.length)],
        location: locations[Math.floor(Math.random() * locations.length)],
        time: 'Just now',
      };
      
      setActivities(prev => [newActivity, ...prev].slice(0, 5));
    };

    generateActivity();
    generateActivity();
    generateActivity();

    const interval = setInterval(generateActivity, 8000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="fixed bottom-4 left-4 z-40">
      <div className="bg-slate-900/90 backdrop-blur border border-slate-800 rounded-xl p-4 w-64">
        <div className="flex items-center gap-2 mb-3">
          <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
          <span className="text-xs text-slate-400 font-medium uppercase tracking-wider">Live Activity</span>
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
    </div>
  );
}
