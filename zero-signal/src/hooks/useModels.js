import { useState, useEffect } from 'react';
import { useAppState } from '../context/AppStateContext';
import { DEMO_MODELS } from '../config/constants';

export function useModels() {
  const { state } = useAppState();
  const { demoMode } = useGateway();
  const [models, setModels] = useState([]);

  useEffect(() => {
    setModels(demoMode ? DEMO_MODELS : state.models || []);
  }, [demoMode, state.models]);

  return models;
}
