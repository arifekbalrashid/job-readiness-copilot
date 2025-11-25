import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { uploadResume, uploadJobDescription, analyzeMatch } from '../services/api';
import './HomePage.css';

function HomePage() {
  const [resumeFile, setResumeFile] = useState(null);
  const [jobTitle, setJobTitle] = useState('');
  const [company, setCompany] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [progress, setProgress] = useState('');
  
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setProgress('');

    try {
      // Step 1: Upload resume
      setProgress('📄 Uploading resume...');
      console.log('Starting resume upload...');
      const resumeResponse = await uploadResume(resumeFile);
      console.log('Resume uploaded:', resumeResponse);
      
      // Step 2: Upload JD
      setProgress('💼 Processing job description...');
      console.log('Starting JD upload...');
      const jdResponse = await uploadJobDescription(jobTitle, company, jobDescription);
      console.log('JD uploaded:', jdResponse);
      
      // Step 3: Analyze match
      setProgress('🔍 Analyzing your match...');
      console.log('Starting analysis...');
      const analysisResponse = await analyzeMatch(
        resumeResponse.resume_id,
        jdResponse.jd_id
      );
      console.log('Analysis complete:', analysisResponse);

      setProgress('✅ Complete! Redirecting...');
      
      // Navigate to results
      setTimeout(() => {
        navigate('/results', { 
          state: { 
            analysis: analysisResponse,
            resumeId: resumeResponse.resume_id,
            jdId: jdResponse.jd_id
          } 
        });
      }, 500);

    } catch (err) {
      console.error('Full error object:', err);
      console.error('Error response:', err.response);
      
      let errorMessage = 'An error occurred. ';
      
      if (err.response) {
        // Server responded with error
        errorMessage += `Server error: ${err.response.data?.detail || err.response.statusText}`;
        console.error('Server error data:', err.response.data);
      } else if (err.request) {
        // Request made but no response
        errorMessage += 'Cannot connect to backend. Make sure it is running on http://localhost:8000';
        console.error('No response received:', err.request);
      } else {
        // Something else
        errorMessage += err.message;
      }
      
      setError(errorMessage);
      setProgress('');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="home-page">
      <div className="container">
        <header className="header">
          <h1>🎯 Job Readiness Copilot</h1>
          <p>Upload your resume and target job description to get your readiness score and personalized learning plan.</p>
        </header>

        <form onSubmit={handleSubmit} className="upload-form">
          <div className="form-section">
            <h2>📄 Your Resume</h2>
            <div className="file-upload">
              <input
                type="file"
                accept=".pdf,.docx"
                onChange={(e) => setResumeFile(e.target.files[0])}
                required
              />
              {resumeFile && <span className="file-name">✓ {resumeFile.name}</span>}
            </div>
          </div>

          <div className="form-section">
            <h2>💼 Target Job</h2>
            <input
              type="text"
              placeholder="Job Title (e.g., Senior Backend Engineer)"
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
              required
              className="input-field"
            />
            <input
              type="text"
              placeholder="Company (optional)"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              className="input-field"
            />
            <textarea
              placeholder="Paste the job description here..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              required
              rows="10"
              className="textarea-field"
            />
          </div>

          {progress && (
            <div className="progress-message">
              {progress}
            </div>
          )}

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
              <br />
              <small>Check browser console (F12) for more details.</small>
            </div>
          )}

          <button type="submit" disabled={loading} className="submit-button">
            {loading ? progress || 'Analyzing...' : 'Analyze My Readiness →'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default HomePage;
