import { useState } from 'react';

const DOCS_CONTENT: Record<string, { title: string; subtitle: string; content: string }> = {
  architecture: {
    title: 'Architecture.md',
    subtitle: 'System layout & data flow models',
    content: `
### System Modules
- **specter-core**: Event-driven Node.js backend executing the orchestrator kernel.
- **specter-dashboard**: Web GUI built with React + Vite to monitor telemetry.
- **specter-desktop**: Electron wrapper compiling a desktop container for local use.
- **specter-mobile**: React Native (Expo) companion for status alerts.
- **specter-docs**: Static-site documentation and CLI playgrounds.
- **specter-models**: Python machine learning workspace for LLM inference.
- **specter-tools**: Command-line developer SDK and configuration manager.

### Technical Stack
- Node.js & Express & WebSockets for Real-time telemetry gateway.
- Python 3.12, FastAPI, Ollama for local LLM inference engines.
- React + Vanilla CSS with glassmorphic accents for frontends.
`
  },
  roadmap: {
    title: 'Roadmap.md',
    subtitle: 'Upcoming phase timelines and goals',
    content: `
### Phase 0: Foundation (Current)
- [x] Establish Monorepo directory structure.
- [x] Validate host system dependencies.
- [x] Deploy project skeletons and foundational documentation.

### Phase 1: Core Kernel (Sprint 1)
- [ ] Implement the core agent engine inside \`specter-core\`.
- [ ] Establish WebSocket event broker.
- [ ] Write CLI bindings in \`specter-tools\`.

### Phase 2: User Interfaces (Sprint 2)
- [ ] Implement live graphs in \`specter-dashboard\`.
- [ ] Package Electron build for \`specter-desktop\`.
`
  },
  api: {
    title: 'API.md',
    subtitle: 'REST & WebSocket interfaces',
    content: `
### REST endpoints
- **GET /health** - Check server health state
- **GET /api/agents** - Fetch active agent telemetry list
- **POST /api/agents/spawn** - Spawn a new agent worker thread

### WebSockets
- **Address**: \`ws://localhost:4000\`
- **Event**: \`EXECUTE_COMMAND\` - Dispatch command from UI to kernel
- **Event**: \`TELEMETRY\` - Stream CPU and Memory logs from kernel to dashboard
`
  },
  standards: {
    title: 'CodingStandards.md',
    subtitle: 'Code quality and review practices',
    content: `
### Quality Bar
1. **Type Safety**: TypeScript must be configured in \`strict\` mode. Avoid the use of \`any\` types.
2. **Early Returns**: Keep code flat. Avoid deep nested conditionals.
3. **No Swallowed Errors**: Catch blocks must either log the complete trace or propagate it up.
4. **No Placeholders**: Stubs with \`// TODO: Implement later\` are forbidden.
`
  },
  decisions: {
    title: 'Decisions.md',
    subtitle: 'Architectural Decision Records (ADR)',
    content: `
### ADR 001: Monorepo Architecture
- **Status**: Approved
- **Context**: The project combines backend, frontend, desktop, mobile, CLI tools, and Python ML pipelines.
- **Decision**: Consolidate into a single monorepo using npm Workspaces.

### ADR 002: Local LLM Execution using Ollama
- **Status**: Approved
- **Decision**: Leverage Ollama running locally as the primary model host.
`
  },
  notes: {
    title: 'MeetingNotes.md',
    subtitle: 'Log of engineering syncs and stakeholder decisions',
    content: `
### 2026-07-18: Sprint 0 Kickoff Sync
- **Attendees**: USER (CEO & Architect), Antigravity (AI Tech Lead)
- **Decisions**: Folder structures established directly under the root \`ULTRON\` repository workspace.
- **Actions**: Skeleton setup and prerequisite checking completed.
`
  }
};

export default function App() {
  const [activeTab, setActiveTab] = useState<string>('architecture');
  const doc = DOCS_CONTENT[activeTab];

  return (
    <div className="docs-container">
      <aside className="sidebar">
        <div>
          <div className="logo-container" style={{ marginBottom: '2.5rem' }}>
            <div className="logo-icon">D</div>
            <div className="logo-text">SPECTER_DOCS</div>
          </div>
          
          <div className="nav-section-title">Sprint 0 Deliverables</div>
          <ul className="nav-links">
            <li className={`nav-item ${activeTab === 'architecture' ? 'active' : ''}`} onClick={() => setActiveTab('architecture')}>Architecture.md</li>
            <li className={`nav-item ${activeTab === 'roadmap' ? 'active' : ''}`} onClick={() => setActiveTab('roadmap')}>Roadmap.md</li>
            <li className={`nav-item ${activeTab === 'api' ? 'active' : ''}`} onClick={() => setActiveTab('api')}>API.md</li>
            <li className={`nav-item ${activeTab === 'standards' ? 'active' : ''}`} onClick={() => setActiveTab('standards')}>CodingStandards.md</li>
            <li className={`nav-item ${activeTab === 'decisions' ? 'active' : ''}`} onClick={() => setActiveTab('decisions')}>Decisions.md</li>
            <li className={`nav-item ${activeTab === 'notes' ? 'active' : ''}`} onClick={() => setActiveTab('notes')}>MeetingNotes.md</li>
          </ul>
        </div>
        <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
          Documentation Engine v1.0
        </div>
      </aside>

      <main className="main-content">
        <div className="markdown-body">
          <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '1.5rem', marginBottom: '2rem' }}>
            <span style={{ fontSize: '0.85rem', color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)', fontWeight: 600 }}>DOCS / FOUNDATION</span>
            <h1 style={{ marginTop: '0.5rem', marginBottom: '0.25rem' }}>{doc.title}</h1>
            <p style={{ color: 'var(--text-muted)', fontSize: '1rem', margin: 0 }}>{doc.subtitle}</p>
          </div>
          
          <div className="alert">
            <div className="alert-title">S0 Foundation Notice</div>
            <p>This document is verified and checked into the Specter AI codebase as part of Sprint 0.</p>
          </div>

          {/* Simple Markdown Parser/Formatter */}
          {doc.content.split('\n\n').map((block, idx) => {
            const trimmed = block.trim();
            if (!trimmed) return null;
            
            if (trimmed.startsWith('### ')) {
              return <h2 key={idx}>{trimmed.replace('### ', '')}</h2>;
            }
            if (trimmed.startsWith('- ')) {
              return (
                <ul key={idx}>
                  {trimmed.split('\n').map((li, i) => (
                    <li key={i}>{li.replace('- ', '').replace('[x]', '✅').replace('[ ]', '⬜')}</li>
                  ))}
                </ul>
              );
            }
            if (trimmed.startsWith('1. ') || trimmed.startsWith('2. ')) {
              return (
                <ol key={idx}>
                  {trimmed.split('\n').map((li, i) => (
                    <li key={i}>{li.substring(3)}</li>
                  ))}
                </ol>
              );
            }
            return <p key={idx}>{trimmed}</p>;
          })}
        </div>
      </main>
    </div>
  );
}
