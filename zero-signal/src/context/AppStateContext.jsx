import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { useGateway } from './GatewayContext';

const AppStateContext = createContext();

const initialState = {
  models: [],
  sessions: [],
};

function reducer(state, action) {
  switch (action.type) {
    case 'SET_MODELS':
      return { ...state, models: action.payload };
    case 'SET_SESSIONS':
      return { ...state, sessions: action.payload };
    default:
      return state;
  }
}

export function AppStateProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  const { gateway, connected } = useGateway();

  useEffect(() => {
    if (!connected) return;
    // Poll models
    const modelsStream = gateway.watch('models.list');
    (async () => {
      for await (const data of modelsStream) {
        dispatch({ type: 'SET_MODELS', payload: data });
      }
    })();

    const sessionsStream = gateway.watch('sessions.list');
    (async () => {
      for await (const data of sessionsStream) {
        dispatch({ type: 'SET_SESSIONS', payload: data });
      }
    })();
  }, [gateway, connected]);

  return (
    <AppStateContext.Provider value={{ state, dispatch }}>
      {children}
    </AppStateContext.Provider>
  );
}

export const useAppState = () => useContext(AppStateContext);
