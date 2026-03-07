import React, { createContext, useContext, useEffect, useState } from 'react';
import Gateway from '../services/gateway';

const GatewayContext = createContext();

export function GatewayProvider({ children }) {
  const [gateway, setGateway] = useState(null);
  const [connected, setConnected] = useState(false);
  const [demoMode, setDemoMode] = useState(true);

  useEffect(() => {
    const init = async () => {
      const url = import.meta.env.VITE_GATEWAY_URL;
      const token = import.meta.env.VITE_GATEWAY_TOKEN;
      if (!url || !token || demoMode) return;
      try {
        await Gateway.connect(url, token);
        setGateway(Gateway);
        setConnected(true);
      } catch (e) {
        console.error('Gateway connect failed', e);
      }
    };
    init();
  }, [demoMode]);

  return (
    <GatewayContext.Provider value={{ gateway, connected, demoMode, setDemoMode }}>
      {children}
    </GatewayContext.Provider>
  );
}

export const useGateway = () => useContext(GatewayContext);
