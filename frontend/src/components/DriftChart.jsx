import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { getDrift } from '../api';
import './DriftChart.css';

function DriftChart() {
  const [driftData, setDriftData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [days, setDays] = useState(30);

  useEffect(() => {
    loadDriftData();
  }, [days]);

  const loadDriftData = async () => {
    setLoading(true);
    try {
      const data = await getDrift(days);
      setDriftData(data);
    } catch (error) {
      console.error('Error loading drift data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="card"><p>Loading drift analysis...</p></div>;
  }

  if (!driftData || driftData.total_decisions === 0) {
    return (
      <div className="card">
        <h2>Decision Reason Drift</h2>
        <p>No decision data available for the selected period.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2>Decision Reason Drift</h2>
        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
        >
          <option value={7}>Last 7 days</option>
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
        </select>
      </div>

      <div style={{ marginBottom: '2rem' }}>
        <h3>Summary</h3>
        <div style={{ display: 'flex', gap: '2rem', marginTop: '1rem' }}>
          <div>
            <strong>Total Decisions:</strong> {driftData.total_decisions}
          </div>
          <div>
            <strong>Approved:</strong> {driftData.by_outcome.APPROVE || 0}
          </div>
          <div>
            <strong>Denied:</strong> {driftData.by_outcome.DENY || 0}
          </div>
        </div>
      </div>

      <div style={{ marginBottom: '2rem' }}>
        <h3>Outcome Distribution Over Time</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={driftData.time_series}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="approve" stroke="#2ecc71" name="Approved" />
            <Line type="monotone" dataKey="deny" stroke="#e74c3c" name="Denied" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div style={{ marginBottom: '2rem' }}>
        <h3>Average Confidence Over Time</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={driftData.time_series}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis domain={[0, 1]} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="avg_confidence" stroke="#3498db" name="Avg Confidence" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {Object.keys(driftData.by_decisive_factor).length > 0 && (
        <div>
          <h3>Decisive Factor Statistics</h3>
          <div style={{ marginTop: '1rem' }}>
            {Object.entries(driftData.by_decisive_factor).map(([factor, stats]) => (
              <div key={factor} style={{ marginBottom: '1rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '4px' }}>
                <h4>{factor.replace('_', ' ').toUpperCase()}</h4>
                <div style={{ display: 'flex', gap: '2rem', marginTop: '0.5rem' }}>
                  <div><strong>Count:</strong> {stats.count}</div>
                  <div><strong>Average:</strong> {stats.avg.toFixed(2)}</div>
                  <div><strong>Min:</strong> {stats.min.toFixed(2)}</div>
                  <div><strong>Max:</strong> {stats.max.toFixed(2)}</div>
                </div>
                <div style={{ marginTop: '0.5rem' }}>
                  <strong>By Outcome:</strong> APPROVE: {stats.by_outcome.APPROVE}, DENY: {stats.by_outcome.DENY}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default DriftChart;

