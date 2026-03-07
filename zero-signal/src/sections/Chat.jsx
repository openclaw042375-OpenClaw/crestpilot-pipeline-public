import { useState, useEffect, useRef } from 'react';
import { useSessions } from '../hooks/useSessions';
import { useGateway } from '../context/GatewayContext';
import { Send, Users } from 'lucide-react';

export default function Chat() {
  const sessions = useSessions();
  const [selectedSession, setSelectedSession] = useState('');
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const { gateway } = useGateway();
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (!selectedSession || !gateway) return;
    // Fetch history
    gateway.call('sessions.history', { sessionKey: selectedSession, limit: 50 }).then(res => {
      setMessages(res.result || []);
    });
  }, [selectedSession, gateway]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages]);

  const sendMessage = () => {
    if (!input || !selectedSession || !gateway) return;
    gateway.call('sessions.send', { sessionKey: selectedSession, message: input });
    setInput('');
  };

  return (
    <div className="flex h-[calc(100vh-16rem)] bg-zs-card border border-zs-border rounded-lg overflow-hidden">
      <div className="w-64 border-r border-zs-border p-4 flex flex-col">
        <h2 className="font-heading text-zs-cyan mb-4 flex items-center gap-2">Sessions</h2>
        <select value={selectedSession} onChange={e => setSelectedSession(e.target.value)} className="flex-1 p-2 bg-zs-sidebar border border-zs-border rounded">
          <option>Select Session</option>
          {sessions.map(s => (
            <option key={s.key} value={s.key}>{s.label}</option>
          ))}
        </select>
      </div>
      <div className="flex-1 flex flex-col">
        <div className="flex-1 p-4 overflow-y-auto space-y-4">
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-xs p-3 rounded-lg ${msg.role === 'user' ? 'bg-zs-cyan text-black' : 'bg-zs-sidebar text-zs-text'}`}>
                <p>{msg.content}</p>
              </div>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>
        <div className="p-4 border-t border-zs-border flex gap-2">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyPress={e => e.key === 'Enter' && sendMessage()}
            className="flex-1 p-3 bg-zs-sidebar border border-zs-border rounded-lg"
            placeholder="Type message..."
          />
          <button onClick={sendMessage} disabled={!input} className="p-3 bg-zs-cyan text-black rounded-lg disabled:opacity-50">
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
}
