import React from 'react';
import './ReplayComparison.css';

function ReplayComparison({ replayData, onBack }) {
  const { original, replayed, comparison } = replayData;

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2>Replay Comparison</h2>
        <button className="button button-secondary" onClick={onBack}>
          Back to Detail
        </button>
      </div>

      {comparison.outcome_changed && (
        <div style={{
          padding: '1rem',
          backgroundColor: '#fff3cd',
          border: '2px solid #ffc107',
          borderRadius: '4px',
          marginBottom: '1.5rem'
        }}>
          <strong>⚠️ Outcome Changed!</strong> The decision outcome changed from {original.outcome} to {replayed.outcome}.
        </div>
      )}

      <div className="comparison-container">
        <div className={`comparison-box ${comparison.outcome_changed ? 'comparison-changed' : ''}`}>
          <h3>Original Decision</h3>
          <div className="comparison-details">
            <div><strong>Outcome:</strong> <span className={`badge badge-${original.outcome.toLowerCase()}`}>{original.outcome}</span></div>
            <div><strong>Policy:</strong> {original.policy_version}</div>
            <div><strong>Prompt:</strong> {original.prompt_version}</div>
            <div><strong>Confidence:</strong> {(original.confidence * 100).toFixed(1)}%</div>
            <div style={{ marginTop: '1rem' }}>
              <strong>Decisive Factors:</strong>
              <ul style={{ marginTop: '0.5rem' }}>
                {Object.entries(original.decisive_factors).map(([key, value]) => (
                  <li key={key}>{key}: {typeof value === 'number' ? value.toFixed(2) : value}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        <div className={`comparison-box ${comparison.outcome_changed ? 'comparison-changed' : ''}`}>
          <h3>Replayed Decision</h3>
          <div className="comparison-details">
            <div><strong>Outcome:</strong> <span className={`badge badge-${replayed.outcome.toLowerCase()}`}>{replayed.outcome}</span></div>
            <div><strong>Policy:</strong> {replayed.policy_version}</div>
            <div><strong>Prompt:</strong> {replayed.prompt_version}</div>
            <div><strong>Confidence:</strong> {(replayed.confidence * 100).toFixed(1)}%</div>
            <div style={{ marginTop: '1rem' }}>
              <strong>Decisive Factors:</strong>
              <ul style={{ marginTop: '0.5rem' }}>
                {Object.entries(replayed.decisive_factors).map(([key, value]) => (
                  <li key={key}>{key}: {typeof value === 'number' ? value.toFixed(2) : value}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>

      <div style={{ marginTop: '1.5rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '4px' }}>
        <h3>Comparison Summary</h3>
        <ul>
          <li><strong>Outcome Changed:</strong> {comparison.outcome_changed ? 'Yes' : 'No'}</li>
          <li><strong>Factors Changed:</strong> {comparison.factors_changed ? 'Yes' : 'No'}</li>
          <li><strong>Confidence Delta:</strong> {comparison.confidence_delta > 0 ? '+' : ''}{comparison.confidence_delta.toFixed(3)}</li>
        </ul>
      </div>
    </div>
  );
}

export default ReplayComparison;

