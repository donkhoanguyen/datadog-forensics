import React, { useState } from 'react';
import { replayDecision } from '../api';
import './DecisionDetail.css';

function DecisionDetail({ decision, onBack, onReplay }) {
  const [replayVersion, setReplayVersion] = useState('v3.1');
  const [replaying, setReplaying] = useState(false);

  const handleReplay = async () => {
    setReplaying(true);
    try {
      const replayData = await replayDecision(decision.decision_id, replayVersion);
      onReplay(replayData);
    } catch (error) {
      console.error('Error replaying decision:', error);
      alert('Failed to replay decision. Make sure the prompt version exists.');
    } finally {
      setReplaying(false);
    }
  };

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2>Decision Details</h2>
        <button className="button button-secondary" onClick={onBack}>
          Back to List
        </button>
      </div>

      <div className="decision-info">
        <div className="info-row">
          <strong>Decision ID:</strong>
          <span>{decision.decision_id}</span>
        </div>
        <div className="info-row">
          <strong>Outcome:</strong>
          <span className={`badge badge-${decision.outcome.toLowerCase()}`}>
            {decision.outcome}
          </span>
        </div>
        <div className="info-row">
          <strong>Policy Version:</strong>
          <span>{decision.policy_version}</span>
        </div>
        <div className="info-row">
          <strong>Prompt Version:</strong>
          <span>{decision.prompt_version}</span>
        </div>
        <div className="info-row">
          <strong>Model:</strong>
          <span>{decision.model}</span>
        </div>
        <div className="info-row">
          <strong>Confidence:</strong>
          <span>{(decision.confidence * 100).toFixed(1)}%</span>
        </div>
        <div className="info-row">
          <strong>Timestamp:</strong>
          <span>{new Date(decision.timestamp).toLocaleString()}</span>
        </div>
      </div>

      <div style={{ marginTop: '2rem' }}>
        <h3>Decisive Factors</h3>
        <div className="factor-list">
          {Object.entries(decision.decisive_factors || {}).map(([key, value]) => (
            <div key={key} className="factor-item">
              <span><strong>{key.replace('_', ' ').toUpperCase()}:</strong></span>
              <span>{typeof value === 'number' ? value.toFixed(2) : value}</span>
            </div>
          ))}
        </div>
      </div>

      {decision.non_decisive_factors && decision.non_decisive_factors.length > 0 && (
        <div style={{ marginTop: '1.5rem' }}>
          <h3>Non-Decisive Factors</h3>
          <ul>
            {decision.non_decisive_factors.map((factor, idx) => (
              <li key={idx}>{factor}</li>
            ))}
          </ul>
        </div>
      )}

      <div style={{ marginTop: '2rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '4px' }}>
        <h3>Replay Decision</h3>
        <p style={{ marginBottom: '1rem', color: '#666' }}>
          Re-run this decision with a different prompt version to see if the outcome changes.
        </p>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <input
            type="text"
            placeholder="Prompt version (e.g., v3.1)"
            value={replayVersion}
            onChange={(e) => setReplayVersion(e.target.value)}
            style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px', flex: 1 }}
          />
          <button
            className="button"
            onClick={handleReplay}
            disabled={replaying || !replayVersion}
          >
            {replaying ? 'Replaying...' : 'Replay'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default DecisionDetail;

