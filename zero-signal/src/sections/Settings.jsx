import { useState } from 'react';
import { useGateway } from '../context/GatewayContext';
import ModelDropdown from '../components/shared/ModelDropdown';
import { useModels } from '../hooks/useModels';
import { REFRESH_INTERVALS } from '../config/constants';

export default function Settings() {
  const { demoMode, setDemoMode } = useGateway();
  const models = useModels();
  const [gatewayUrl, setGatewayUrl] = useState(import.meta.env.VITE_GATEWAY_URL || '');
  const [gatewayToken, setGatewayToken] = useState('****');
  const [refreshInterval, setRefreshInterval] = useState(15000);

  const toggleMode = () => setDemoMode(!demoMode);

  const updateEnv = () => {
    // In prod, write to .env and reload
    console.log('Update .env:', { VITE_GATEWAY_URL: gatewayUrl, VITE_GATEWAY_TOKEN: gatewayToken });
  };

  return (
    <div className="font-mono space-y-6 p-8 max-w-2xl">
      <h1 className="font-heading text-3xl text-zs-cyan">Settings</h1>

      <div className="bg-zs-card border border-zs-border rounded-lg p-6 space-y-4">
        <h2 className="font-heading text-zs-cyan flex items-center gap-2">Mode</h2>
        <label className="flex items-center gap-3">
          <input type="checkbox" checked={demoMode} onChange={toggleMode} className="w-5 h-5 text-zs-cyan" />
          <span className="text-zs-text">Demo Mode (toggle for Live Gateway)</span>
        </label>
        {!demoMode && <p className="text-zs-amber text-sm">Gateway disconnected — fallback to demo</p>}
      </div>

      <div className="bg-zs-card border border-zs-border rounded-lg p-6 space-y-4">
        <h2 className="font-heading text-zs-cyan flex items-center gap-2">Gateway Config</h2>
        <div>
          <label>URL</label>
          <input value={gatewayUrl} onChange={e => setGatewayUrl(e.target.value)} className="w-full p-3 bg-zs-sidebar border border-zs-border rounded mt-1" />
        </div>
        <div>
          <label>Token</label>
          <input type="password" value={gatewayToken} onChange={e => setGatewayToken(e.target.value)} className="w-full p-3 bg-zs-sidebar border border-zs-border rounded mt-1" />
        </div>
        <button onClick={updateEnv} className="bg-zs-cyan text-black px-6 py-2 rounded font-medium">Update & Reload</button>
      </div>

      <div className="bg-zs-card border border-zs-border rounded-lg p-6 space-y-4">
        <h2 className="font-heading text-zs-cyan flex items-center gap-2">Default Spawn Model</h2>
        <ModelDropdown className="w-full" />
      </div>

      <div className="bg-zs-card border border-zs-border rounded-lg p-6 space-y-4">
        <h2 className="font-heading text-zs-cyan flex items-center gap-2">Refresh Rate</h2>
        <select value={refreshInterval} onChange={e => setRefreshInterval(Number(e.target.value))} className="w-full p-3 bg-zs-sidebar border border-zs-border rounded">
          {REFRESH_INTERVALS.map(i => (
            <option key={i} value={i}>{i === 'manual' ? 'Manual' : `${i/1000}s`}</option>
          ))}
        </select>
      </div>
    </div>
  );
}
