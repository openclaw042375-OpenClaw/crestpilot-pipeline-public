import { useAppState } from '../context/AppStateContext';

export function useSessions() {
  const { state } = useAppState();
  return state.sessions || [];
}
