import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { generatePlan } from '../services/api';
import './ResultsPage.css';

function ResultsPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const { analysis } = location.state || {};
  
  const [loading, setLoading] = useState(false);
  const [hoursPerWeek, setHoursPerWeek] = useState(15);

  if (!analysis) {
    return (
      <div className="results-page">
        <div className="container">
          <p>No analysis data available. Please start from the home page.</p>
          <button onClick={() => navigate('/')} className="btn-primary">
            Go to Home
          </button>
        </div>
      </div>
    );
  }

  const handleGeneratePlan = async () => {
    setLoading(true);
    try {
      const planResponse = await generatePlan(analysis.match_id, hoursPerWeek);
      navigate('/dashboard', { 
        state: { 
          analysis,
          plan: planResponse
        } 
      });
    } catch (err) {
      console.error('Error generating plan:', err);
      alert('Failed to generate plan. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return '#10b981';
    if (score >= 60) return '#f59e0b';
    return '#ef4444';
  };

  const getScoreLabel = (score) => {
    if (score >= 80) return 'Excellent Match!';
    if (score >= 60) return 'Good Foundation';
    return 'Needs Improvement';
  };

  return (
    <div className="results-page">
      <div className="container">
        <h1>📊 Your Readiness Analysis</h1>

        <div className="score-card" style={{ borderColor: getScoreColor(analysis.readiness_score) }}>
          <div className="score-circle" style={{ borderColor: getScoreColor(analysis.readiness_score) }}>
            <span className="score-number">{analysis.readiness_score}</span>
            <span className="score-label">/ 100</span>
          </div>
          <h2>{getScoreLabel(analysis.readiness_score)}</h2>
          <p className="score-description">
            {analysis.readiness_score >= 80 && "You're well-prepared for this role! Focus on interview preparation."}
            {analysis.readiness_score >= 60 && analysis.readiness_score < 80 && "Good foundation. Some skills need development."}
            {analysis.readiness_score < 60 && "Significant gaps exist. A focused learning plan will help."}
          </p>
        </div>

        <div className="skills-grid">
          <div className="skills-section matched">
            <h3>✅ Matched Skills ({analysis.matched_skills?.length || 0})</h3>
            <div className="skills-list">
              {analysis.matched_skills?.length > 0 ? (
                analysis.matched_skills.map((skill, idx) => (
                  <span key={idx} className="skill-tag green">
                    {skill.name}
                  </span>
                ))
              ) : (
                <p className="empty-state">No matched skills found</p>
              )}
            </div>
          </div>

          <div className="skills-section missing">
            <h3>❌ Missing Skills ({analysis.missing_skills?.length || 0})</h3>
            <div className="skills-list">
              {analysis.missing_skills?.length > 0 ? (
                analysis.missing_skills.map((skill, idx) => (
                  <div key={idx} className="missing-skill">
                    <div className="skill-header">
                      <span className="skill-tag red">{skill.name}</span>
                      <span className={`priority-badge ${skill.priority}`}>
                        {skill.priority}
                      </span>
                    </div>
                    <p className="skill-reason">{skill.reason}</p>
                  </div>
                ))
              ) : (
                <p className="empty-state">No skill gaps identified!</p>
              )}
            </div>
          </div>
        </div>

        <div className="insights">
          <div className="insight-box">
            <h3>💪 Your Strengths</h3>
            <ul>
              {analysis.strengths?.map((strength, idx) => (
                <li key={idx}>{strength}</li>
              ))}
            </ul>
          </div>

          <div className="insight-box">
            <h3>🎯 Areas to Improve</h3>
            <ul>
              {analysis.weaknesses?.map((weakness, idx) => (
                <li key={idx}>{weakness}</li>
              ))}
            </ul>
          </div>

          <div className="insight-box">
            <h3>💡 Recommendations</h3>
            <ul>
              {analysis.recommendations?.map((rec, idx) => (
                <li key={idx}>{rec}</li>
              ))}
            </ul>
          </div>
        </div>

        <div className="plan-generator">
          <h3>Ready to close the gaps?</h3>
          <p>Generate a personalized learning plan tailored to your schedule.</p>
          
          <div className="hours-selector">
            <label>Hours available per week:</label>
            <input
              type="number"
              value={hoursPerWeek}
              onChange={(e) => setHoursPerWeek(Number(e.target.value))}
              min="5"
              max="40"
              className="hours-input"
            />
          </div>

          <button onClick={handleGeneratePlan} disabled={loading} className="generate-button">
            {loading ? '⏳ Generating Plan...' : '🚀 Generate Learning Plan →'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ResultsPage;