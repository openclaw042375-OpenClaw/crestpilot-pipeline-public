import { Routes, Route, Navigate } from 'react-router-dom';
import { GatewayProvider, useGateway } from './context/GatewayContext';
import { AppStateProvider, useAppState } from './context/AppStateContext';
import Sidebar from './components/layout/Sidebar';
import StatusBar from './components/layout/StatusBar';
import ActivityFeed from './components/layout/ActivityFeed';
import Overview from './sections/Overview';
import Agents from './sections/Agents';
import Chat from './sections/Chat';
import Settings from './sections/Settings';
// ... other placeholders

function AppContent() {
  const { demoMode } = useGateway();
  const { state } = useAppState();

  return (
    <div className="h-screen flex flex-col bg-zs-bg overflow-hidden">
      <StatusBar />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <main className="flex-1 p-6 overflow-auto">
          <Routes>
            <Route index element={<Overview />} />
            <Route path="/agents" element={<Agents />} />
            <Route path="/chat" element={<Chat />} />
            <Route path="/settings" element={<Settings />} />
            {/* ... */}
          </Routes>
        </main>
        <ActivityFeed />
      </div>
    </div>
  );
}

function App() {
  return (
    <GatewayProvider>
      <AppStateProvider>
        <AppContent />
      </AppStateProvider>
    </GatewayProvider>
  );
}

export default App;
