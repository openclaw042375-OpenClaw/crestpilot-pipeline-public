import { useState, useEffect } from 'react';
import { Zap, AlertCircle, CheckCircle, MessageCircle, Clock } from 'lucide-react';

const mockEvents = [
  { type: 'agent', icon: Zap, color: 'text-zs-cyan', text: 'Primary Orchestrator: Phase 1 scaffold complete', time: '2s ago' },
  { type: 'system', icon: Clock, color: 'text-zs-gray', text: 'Process tide-pine completed', time: '18s ago' },
  { type: 'error', icon: AlertCircle, color: 'text-zs-amber', text: 'npm install warning: funding notice', time: '20s ago' },
  { type: 'complete', icon: CheckCircle, color: 'text-zs-green', text: 'Tailwind config applied', time: '25s ago' },
];

export default function ActivityFeed() {
  const [events, setEvents] = useState(mockEvents.slice(0, 5));

  useEffect(() => {
    const interval = setInterval(() => {
      const newEvent = {
        type: ['agent', 'system', 'complete', 'error'][Math.floor(Math.random() * 4)],
        icon: [Zap, Clock, CheckCircle, AlertCircle][Math.floor(Math.random() * 4)],
        color: ['text-zs-cyan', 'text-zs-gray', 'text-zs-green', 'text-zs-amber'][Math.floor(Math.random() * 4)],
        text: `Mock event: ${['Task updated', 'Session spawned', 'Error resolved', 'Feed tick'][Math.floor(Math.random() * 4)]}`,
        time: 'Just now'
      };
      setEvents(prev => [newEvent, ...prev.slice(0, 99)].slice(0, 100)); // Ring buffer
    }, Math.random() * 5000 + 3000); // 3-8s

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="w-80 bg-zs-sidebar/80 backdrop-blur-md border-l border-zs-border hidden xl:block overflow-y-auto">
      <div className="p-6 border-b border-zs-border">
        <h2 className="font-heading text-lg text-zs-text flex items-center gap-2">
          <Zap className="w-5 h-5 text-zs-cyan" />
          Live Activity
        </h2>
      </div>
      <div className="divide-y divide-zs-border divide-opacity-50">
        {events.map((event, i) => (
          <div key={i} className="p-4 hover:bg-zs-card/50 transition-colors">
            <div className="flex items-start gap-3">
              <event.icon className={`w-6 h-6 mt-0.5 flex-shrink-0 ${event.color}`} />
              <div className="flex-1 min-w-0">
                <p className="text-zs-text text-sm truncate">{event.text}</p>
                <p className="text-zs-textMuted text-xs mt-1">{event.time}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}