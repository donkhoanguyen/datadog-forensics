import React, { useState, useEffect } from 'react';
import { getDecisions } from '../api';
import './DecisionList.css';

function DecisionList({ onSelectDecision }) {
  const [decisions, setDecisions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    outcome: '',
    policy_version: '',
  });

  useEffect(() => {
    loadDecisions();
  }, [filters]);

  const loadDecisions = async () => {
    setLoading(true);
    try {
      const data = await getDecisions(filters);
      setDecisions(data);
    } catch (error) {
      console.error('Error loading decisions:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>Decision Explorer</h2>
      
      <div className="filters">
        <select
          value={filters.outcome}
          onChange={(e) => setFilters({ ...filters, outcome: e.target.value })}
        >
          <option value="">All Outcomes</option>
          <option value="APPROVE">APPROVE</option>
          <option value="DENY">DENY</option>
        </select>
        
        <input
          type="text"
          placeholder="Policy Version"
          value={filters.policy_version}
          onChange={(e) => setFilters({ ...filters, policy_version: e.target.value })}
        />
      </div>

      {loading ? (
        <p>Loading decisions...</p>
      ) : decisions.length === 0 ? (
        <p>No decisions found.</p>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Decision ID</th>
              <th>Outcome</th>
              <th>Policy Version</th>
              <th>Confidence</th>
              <th>Timestamp</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {decisions.map((decision) => (
              <tr key={decision.decision_id}>
                <td>{decision.decision_id.substring(0, 8)}...</td>
                <td>
                  <span className={`badge badge-${decision.outcome.toLowerCase()}`}>
                    {decision.outcome}
                  </span>
                </td>
                <td>{decision.policy_version}</td>
                <td>{(decision.confidence * 100).toFixed(1)}%</td>
                <td>{new Date(decision.timestamp).toLocaleString()}</td>
                <td>
                  <button
                    className="button"
                    onClick={() => onSelectDecision(decision)}
                  >
                    View Details
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default DecisionList;

