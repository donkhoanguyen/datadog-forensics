import React, { useState } from 'react';
import DecisionList from './components/DecisionList';
import DecisionDetail from './components/DecisionDetail';
import ReplayComparison from './components/ReplayComparison';
import DriftChart from './components/DriftChart';
import './App.css';

function App() {
  const [selectedDecision, setSelectedDecision] = useState(null);
  const [replayData, setReplayData] = useState(null);
  const [view, setView] = useState('list'); // 'list', 'detail', 'replay', 'drift'

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Decision Forensics</h1>
        <nav>
          <button onClick={() => setView('list')} className={view === 'list' ? 'active' : ''}>
            Decisions
          </button>
          <button onClick={() => setView('drift')} className={view === 'drift' ? 'active' : ''}>
            Drift Analysis
          </button>
        </nav>
      </header>

      <main className="app-main">
        {view === 'list' && (
          <DecisionList
            onSelectDecision={(decision) => {
              setSelectedDecision(decision);
              setView('detail');
            }}
          />
        )}

        {view === 'detail' && selectedDecision && (
          <DecisionDetail
            decision={selectedDecision}
            onBack={() => {
              setSelectedDecision(null);
              setView('list');
            }}
            onReplay={(replay) => {
              setReplayData(replay);
              setView('replay');
            }}
          />
        )}

        {view === 'replay' && replayData && (
          <ReplayComparison
            replayData={replayData}
            onBack={() => {
              setReplayData(null);
              setView('detail');
            }}
          />
        )}

        {view === 'drift' && <DriftChart />}
      </main>
    </div>
  );
}

export default App;

