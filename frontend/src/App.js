import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import HomePage from './pages/HomePage';
import ResultsPage from './pages/ResultsPage';
import DashboardPage from './pages/DashboardPage';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        
        <nav className="navbar">
          <Link to="/" className="logo">
            🎯 Job Readiness Copilot
          </Link>
          <div className="nav-links">
            <Link to="/">Home</Link>
            <a 
              href="https://github.com/yourusername/job-readiness-copilot" 
              target="_blank" 
              rel="noopener noreferrer"
            >
              GitHub
            </a>
          </div>
        </nav>

        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
        </Routes>

        <footer className="footer">
          <p>
            Built with FastAPI + React | 
            <a href="https://github.com/yourusername" target="_blank" rel="noopener noreferrer">
              View on GitHub
            </a>
          </p>
        </footer>
      </div>
    </Router>
  );
}

export default App;
