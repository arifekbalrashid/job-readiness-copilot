import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { getTasks, updateTask } from '../services/api';
import './DashboardPage.css';

function DashboardPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const { analysis, plan } = location.state || {};
  
  const [tasks, setTasks] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (plan?.plan_id) {
      loadTasks();
    } else {
      setLoading(false);
    }
  }, [plan]);

  const loadTasks = async () => {
    try {
      const tasksData = await getTasks(plan.plan_id);
      setTasks(tasksData);
    } catch (err) {
      console.error('Error loading tasks:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleTaskToggle = async (taskId, currentStatus) => {
    const newStatus = currentStatus === 'done' ? 'todo' : 'done';
    try {
      await updateTask(taskId, newStatus);
      loadTasks();
    } catch (err) {
      console.error('Error updating task:', err);
    }
  };

  if (!plan) {
    return (
      <div className="dashboard-page">
        <div className="container">
          <p>No plan data available.</p>
          <button onClick={() => navigate('/')} className="btn-primary">
            Go to Home
          </button>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="dashboard-page">
        <div className="container">
          <div className="loading">⏳ Loading your dashboard...</div>
        </div>
      </div>
    );
  }

  const completionRate = tasks ? 
    ((tasks.tasks_by_status?.done?.length || 0) / (tasks.total_tasks || 1) * 100).toFixed(0) : 0;

  return (
    <div className="dashboard-page">
      <div className="container">
        <header className="dashboard-header">
          <h1>🚀 Your Learning Dashboard</h1>
          <div className="score-badge">
            Readiness: <strong>{analysis?.readiness_score}%</strong>
          </div>
        </header>

        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon">📅</div>
            <div className="stat-content">
              <div className="stat-label">Timeline</div>
              <div className="stat-value">{plan.timeline?.total_weeks} weeks</div>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">⏱</div>
            <div className="stat-content">
              <div className="stat-label">Hours/Week</div>
              <div className="stat-value">{plan.timeline?.hours_per_week}h</div>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">✅</div>
            <div className="stat-content">
              <div className="stat-label">Completion</div>
              <div className="stat-value">{completionRate}%</div>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">📚</div>
            <div className="stat-content">
              <div className="stat-label">Tasks</div>
              <div className="stat-value">
                {tasks?.tasks_by_status?.done?.length || 0} / {tasks?.total_tasks || 0}
              </div>
            </div>
          </div>
        </div>

        <div className="modules-section">
          <h2>📚 Learning Modules</h2>
          <div className="modules-grid">
            {plan.learning_modules?.map((module, idx) => (
              <div key={idx} className="module-card">
                <div className="module-header">
                  <h3>{module.title}</h3>
                  <span className={`priority-badge ${module.priority}`}>
                    {module.priority}
                  </span>
                </div>
                <p className="module-hours">⏱ Estimated: {module.estimated_hours} hours</p>
                
                {module.topics?.map((topic, tidx) => (
                  <div key={tidx} className="topic">
                    <h4>{topic.name}</h4>
                    <p className="topic-hours">{topic.hours} hours</p>
                    
                    {topic.resources?.length > 0 && (
                      <div className="resources">
                        {topic.resources.map((resource, ridx) => (
                          <a 
                            key={ridx} 
                            href={resource.url} 
                            target="_blank" 
                            rel="noopener noreferrer" 
                            className="resource-link"
                          >
                            📎 {resource.title}
                          </a>
                        ))}
                      </div>
                    )}
                    
                    {topic.practice && (
                      <p className="practice">💻 Practice: {topic.practice}</p>
                    )}
                  </div>
                ))}
              </div>
            ))}
          </div>
        </div>

        <div className="tasks-section">
          <h2>✅ Your Tasks</h2>
          <div className="tasks-grid">
            {['todo', 'in_progress', 'done'].map(status => (
              <div key={status} className="task-column">
                <h3 className={`status-header status-${status}`}>
                  {status === 'todo' && '📋 To Do'}
                  {status === 'in_progress' && '⏳ In Progress'}
                  {status === 'done' && '✅ Done'}
                  <span className="task-count">
                    ({tasks?.tasks_by_status?.[status]?.length || 0})
                  </span>
                </h3>
                
                <div className="task-list">
                  {tasks?.tasks_by_status?.[status]?.map(task => (
                    <div key={task.task_id} className="task-card">
                      <div className="task-checkbox">
                        <input
                          type="checkbox"
                          checked={task.status === 'done'}
                          onChange={() => handleTaskToggle(task.task_id, task.status)}
                        />
                      </div>
                      <div className="task-content">
                        <h4>{task.title}</h4>
                        <div className="task-meta">
                          <span className="task-category">{task.category}</span>
                          {task.skill_tag && <span className="task-skill">{task.skill_tag}</span>}
                          <span className="task-hours">⏱ {task.estimated_hours}h</span>
                        </div>
                        {task.description && (
                          <p className="task-description">{task.description}</p>
                        )}
                      </div>
                    </div>
                  ))}
                  
                  {(!tasks?.tasks_by_status?.[status] || tasks.tasks_by_status[status].length === 0) && (
                    <p className="empty-tasks">No tasks here</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        {plan.projects && plan.projects.length > 0 && (
          <div className="projects-section">
            <h2>🛠 Recommended Projects</h2>
            <div className="projects-grid">
              {plan.projects.map((project, idx) => (
                <div key={idx} className="project-card">
                  <h3>{project.title}</h3>
                  <p className="project-description">{project.description}</p>
                  
                  <div className="project-skills">
                    <strong>Skills:</strong>
                    <div className="skills-tags">
                      {project.skills_covered?.map((skill, sidx) => (
                        <span key={sidx} className="skill-tag">{skill}</span>
                      ))}
                    </div>
                  </div>
                  
                  <div className="project-time">
                    ⏱ Estimated: {project.estimated_hours} hours
                  </div>
                  
                  {project.milestones && project.milestones.length > 0 && (
                    <div className="project-milestones">
                      <strong>Milestones:</strong>
                      <ul>
                        {project.milestones.map((milestone, midx) => (
                          <li key={midx}>{milestone}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="action-footer">
          <button onClick={() => navigate('/')} className="btn-secondary">
            ← Start New Analysis
          </button>
        </div>
      </div>
    </div>
  );
}

export default DashboardPage;