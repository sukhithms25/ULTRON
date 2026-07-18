import React, { useState } from 'react';

interface Agent {
  id: string;
  name: string;
  type: string;
  status: 'Idle' | 'Thinking' | 'Running' | 'Error';
  lastActive: string;
}

export default function App() {
  const [agents] = useState<Agent[]>([
    { id: 'agt-101', name: 'Specter Analyst', type: 'NLP / Research', status: 'Thinking', lastActive: 'Just Now' },
    { id: 'agt-102', name: 'Docker Orchestrator', type: 'DevOps / CLI', status: 'Idle', lastActive: '2m ago' },
    { id: 'agt-103', name: 'Scylla Scanner', type: 'Security Scan', status: 'Running', lastActive: '10s ago' },
  ]);

  const [cmdInput, setCmdInput] = useState('');
  const [terminalLogs, setTerminalLogs] = useState<string[]>([
    'Specter CLI Console [v1.0.0]',
    'Connecting to kernel on ws://localhost:4000...',
    'Kernel connection established. Active Agents: 3',
    'Ready. Type "help" to see available commands.'
  ]);

  const handleCommandSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!cmdInput.trim()) return;

    const cmd = cmdInput.trim().toLowerCase();
    const newLogs = [...terminalLogs, `$ ${cmdInput}`];

    if (cmd === 'help') {
      newLogs.push('Available commands:', '  status   - Get active kernel status', '  agents   - List running agent details', '  clear    - Clear terminal logs');
    } else if (cmd === 'status') {
      newLogs.push('[Kernel Status]: Online', '[Uptime]: 1h 24m', '[WebSocket Ports]: 4000 (core)');
    } else if (cmd === 'agents') {
      agents.forEach(a => {
        newLogs.push(` - [${a.id}] ${a.name} (${a.type}) - ${a.status}`);
      });
    } else if (cmd === 'clear') {
      setTerminalLogs([]);
      setCmdInput('');
      return;
    } else {
      newLogs.push(`specter: command not found: ${cmdInput}. Type "help" for a list of commands.`);
    }

    setTerminalLogs(newLogs);
    setCmdInput('');
  };

  return (
    <div className="dashboard-container">
      {/* Sidebar navigation */}
      <aside className="sidebar">
        <div>
          <div className="logo-container">
            <div className="logo-icon">S</div>
            <div className="logo-text">SPECTER.AI</div>
          </div>
          <ul className="nav-links">
            <li className="nav-item active">Dashboard</li>
            <li className="nav-item">Agent Kernel</li>
            <li className="nav-item">Model Registry</li>
            <li className="nav-item">Developer Docs</li>
            <li className="nav-item">Config Settings</li>
          </ul>
        </div>
        <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
          Sprint 0 Foundation v1.0
        </div>
      </aside>

      {/* Main Workspace */}
      <main className="main-content">
        <header className="header-row">
          <div className="header-title">
            <h1>Workspace Dashboard</h1>
            <p>Monitor your autonomous agents and model servers</p>
          </div>
          <div className="status-badge">
            <div className="status-dot"></div>
            <span>Kernel Connected</span>
          </div>
        </header>

        {/* Telemetry widgets */}
        <section className="grid-container">
          <div className="card">
            <h3 style={{ marginBottom: '0.5rem', fontWeight: 600 }}>Memory Usage</h3>
            <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--accent-cyan)' }}>1.24 GB</div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Allocated across 3 runtimes</p>
          </div>
          <div className="card">
            <h3 style={{ marginBottom: '0.5rem', fontWeight: 600 }}>Inference Load</h3>
            <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--accent-purple)' }}>42.1 ms</div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Average token generation latency</p>
          </div>
          <div className="card">
            <h3 style={{ marginBottom: '0.5rem', fontWeight: 600 }}>Ollama Models</h3>
            <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--accent-blue)' }}>3 Available</div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Ready for execution</p>
          </div>
        </section>

        {/* Agent Cards */}
        <section>
          <h2 style={{ marginBottom: '1rem', fontSize: '1.4rem', fontWeight: 700 }}>Active Agents</h2>
          <div className="grid-container">
            {agents.map((agent) => (
              <div className="card" key={agent.id}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{agent.id}</span>
                  <span style={{
                    fontSize: '0.75rem', 
                    padding: '0.2rem 0.6rem', 
                    borderRadius: '4px',
                    fontWeight: 600,
                    backgroundColor: agent.status === 'Running' ? 'rgba(39, 201, 63, 0.1)' : 'rgba(255, 255, 255, 0.05)',
                    color: agent.status === 'Running' ? 'var(--accent-green)' : 'var(--text-secondary)'
                  }}>{agent.status}</span>
                </div>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '0.25rem' }}>{agent.name}</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '1rem' }}>{agent.type}</p>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Active: {agent.lastActive}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* CLI Terminal */}
        <section>
          <h2 style={{ marginBottom: '1rem', fontSize: '1.4rem', fontWeight: 700 }}>Interactive Shell</h2>
          <div className="terminal-card">
            <div className="terminal-header">
              <div className="terminal-buttons">
                <span className="terminal-dot dot-red"></span>
                <span className="terminal-dot dot-yellow"></span>
                <span className="terminal-dot dot-green"></span>
              </div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>specter@ultron:~</span>
            </div>
            <div className="terminal-body">
              {terminalLogs.map((log, index) => (
                <div key={index}>{log}</div>
              ))}
              <form onSubmit={handleCommandSubmit} className="terminal-input-row">
                <span className="terminal-prompt">specter$</span>
                <input
                  type="text"
                  className="terminal-input"
                  value={cmdInput}
                  onChange={(e) => setCmdInput(e.target.value)}
                  autoFocus
                />
              </form>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
