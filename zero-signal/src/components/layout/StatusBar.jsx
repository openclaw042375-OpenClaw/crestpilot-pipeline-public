import { Wifi, Activity, Clock, AlertTriangle, Zap } from 'lucide-react';
import { useState, useEffect } from 'react';
import { COLORS, STATUS_CLASSES } from '../../config/constants';

export default function StatusBar() {
  const [stats, setStats] = useState({
    gateway: 'CONNECTED',
    sessions: 4,
    processes: 2,
    tasks: 3,
    errors: 1,
    uptime: '2d 4h 12m',
  });

  useEffect(() =&gt; {
    const interval = setInterval(() =&gt; {
      setStats(prev =&gt; ({
        ...prev,
        sessions: Math.floor(Math.random() * 8) + 2,
        processes: Math.floor(Math.random() * 5) + 1,
        tasks: Math.floor(Math.random() * 10) + 1,
        errors: Math.floor(Math.random() * 3),
      }));
    }, 3000);
    return () =&gt; clearInterval(interval);
  }, []);

  const errorClass = stats.errors > 5 ? 'text-zs-red pulse-active' : stats.errors > 0 ? 'text-zs-amber' : 'text-zs-green';

  return (
    &lt;div className="h-16 bg-zs-sidebar/80 backdrop-blur-md border-b border-zs-border flex items-center px-6 gap-8 text-sm font-mono"&gt;
      &lt;div className="flex items-center space-x-2 text-zs-green pulse-live"&gt;
        &lt;Wifi className="w-4 h-4" /&gt;
        &lt;span&gt;{stats.gateway}&lt;/span&gt;
      &lt;/div&gt;
      &lt;div className="flex items-center space-x-6"&gt;
        &lt;div className="flex items-center gap-1"&gt;
          &lt;Activity className="w-4 h-4 text-zs-cyan" /&gt;
          &lt;span&gt;{stats.sessions} Sessions&lt;/span&gt;
        &lt;/div&gt;
        &lt;div className="flex items-center gap-1"&gt;
          &lt;Zap className="w-4 h-4 text-zs-cyan" /&gt;
          &lt;span&gt;{stats.processes} Processes&lt;/span&gt;
        &lt;/div&gt;
        &lt;div className="flex items-center gap-1"&gt;
          &lt;Clock className="w-4 h-4 text-zs-gray" /&gt;
          &lt;span&gt;{stats.tasks} Tasks&lt;/span&gt;
        &lt;/div&gt;
        &lt;div className={`flex items-center gap-1 ${errorClass}`}&gt;
          &lt;AlertTriangle className="w-4 h-4" /&gt;
          &lt;span&gt;{stats.errors} Errors&lt;/span&gt;
        &lt;/div&gt;
        &lt;div className="ml-auto text-zs-textMuted"&gt;
          Uptime: {stats.uptime}
        &lt;/div&gt;
      &lt;/div&gt;
    &lt;/div&gt;
  );
}