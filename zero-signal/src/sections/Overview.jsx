import { useState, useEffect } from 'react';
import { MOCK_SESSIONS, STATUS_CLASSES } from '../config/constants';
import { Activity, Zap, Clock, AlertTriangle } from 'lucide-react';

export default function Overview() {
  const [sessions, setSessions] = useState(MOCK_SESSIONS);
  const [processes, setProcesses] = useState([
    { id: 'p1', session: 'main', task: 'Orchestrating Phase 1', elapsed: '1m 23s', status: 'running', progress: 65 },
    { id: 'p2', session: 'sub1', task: 'npm install', elapsed: '18s', status: 'complete', progress: 100 },
  ]);
  const [tasks, setTasks] = useState([
    { name: 'Review Phase 1 code', session: 'review', priority: 'high', eta: '5min' },
    { name: 'Start Phase 2 gateway', session: 'main', priority: 'med', eta: '15min' },
  ]);
  const [errors, setErrors] = useState([
    { time: '18:52', session: 'npm', type: 'warn', msg: 'Funding notice', severity: 'low' },
    { time: '18:51', session: 'vite', type: 'info', msg: 'Server started', severity: 'info' },
  ]);

  useEffect(() => {
    const sInterval = setInterval(() => setSessions(prev => prev.map(s => ({ ...s, tokens: s.tokens + Math.floor(Math.random() * 100) }))), 2000);
    const pInterval = setInterval(() => {
      setProcesses(prev => prev.map(p => p.status === 'running' ? { ...p, progress: Math.min(100, p.progress + 1), elapsed: `${Math.floor(Math.random()*60)}s` } : p));
    }, 1000);
    const eInterval = setInterval(() => {
      if (Math.random() > 0.8) {
        setErrors(prev => [ { time: new Date().toLocaleTimeString(), session: 'demo', type: 'error', msg: 'Mock error', severity: 'med' }, ...prev.slice(0, 499) ]);
      }
    }, Math.random() * 20000 + 10000); // 10-30s
    return () => { clearInterval(sInterval); clearInterval(pInterval); clearInterval(eInterval); };
  }, []);

  return (
    <div className="font-mono space-y-6">
      <div className="font-heading text-4xl text-zs-cyan mb-2">Mission Control</div>
      <p className="text-zs-textMuted max-w-2xl">Real-time operational dashboard for OpenClaw agents, sessions, and pipelines. Demo Mode active.</p>

      {/* Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-6">

        {/* Sessions */}
        <div className="bg-zs-card border border-zs-border rounded-lg p-6 col-span-1 lg:col-span-1 xl:col-span-1">
          <h3 className="font-heading text-zs-cyan flex items-center gap-2 mb-4">Active Sessions</h3>
          <div className="space-y-3">
            {sessions.slice(0, 6).map(session => (
              <div key={session.id} className="flex items-center justify-between p-3 bg-zs-sidebar/50 rounded border border-zs-border/50">
                <div>
                  <div className="font-medium text-zs-text">{session.label}</div>
                  <div className="text-xs text-zs-textMuted">{session.model.split('/').pop()}</div>
                </div>
                <div className={`px-2 py-1 rounded-full text-xs font-medium ${STATUS_CLASSES[session.status] || 'bg-gray-500'}`}>
                  {session.status.toUpperCase()}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Processes */}
        <div className="bg-zs-card border border-zs-border rounded-lg p-6 col-span-1 lg:col-span-1 xl:col-span-1">
          <h3 className="font-heading text-zs-cyan flex items-center gap-2 mb-4"><Zap className="w-5 h-5" />Processes</h3>
          <div className="space-y-2">
            {processes.map(proc => (
              <div key={proc.id} className="text-xs">
                <div className="flex justify-between mb-1">
                  <span>{proc.task}</span>
                  <span className="text-zs-textMuted">{proc.elapsed}</span>
                </div>
                <div className="w-full bg-zs-border h-1.5 rounded-full overflow-hidden">
                  <div className="h-full bg-gradient-to-r from-zs-cyan to-zs-green transition-all duration-500" style={{width: `${proc.progress}%`}} />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Tasks */}
        <div className="bg-zs-card border border-zs-border rounded-lg p-6 col-span-1 lg:col-span-1 xl:col-span-1">
          <h3 className="font-heading text-zs-cyan flex items-center gap-2 mb-4"><Clock className="w-5 h-5" />Task Queue</h3>
          <div className="space-y-2">
            {tasks.map((task, i) => (
              <div key={i} className="flex items-center justify-between text-xs p-2 bg-zs-sidebar/50 rounded">
                <span>{task.name}</span>
                <span className={`px-2 py-px rounded-full text-xs ${task.priority === 'high' ? 'bg-zs-amber text-black' : 'bg-zs-gray text-zs-text'}`}>
                  {task.priority}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Errors */}
        <div className="bg-zs-card border border-zs-red/30 rounded-lg p-6 col-span-1 lg:col-span-2 xl:col-span-1">
          <h3 className="font-heading text-zs-amber flex items-center gap-2 mb-4"><AlertTriangle className="w-5 h-5" />Recent Errors</h3>
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {errors.slice(0, 8).map((error, i) => (
              <div key={i} className="flex items-start gap-2 text-xs p-2 bg-zs-red/10 rounded border border-zs-red/20">
                <div className="w-1.5 h-1.5 bg-zs-amber rounded-full mt-1.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-zs-text">{error.session}</div>
                  <div className="text-zs-textMuted">{error.msg}</div>
                  <div className="text-xs text-zs-gray">{error.time}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

      </div>
    </div>
  );
}