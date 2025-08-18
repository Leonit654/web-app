import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { statsApi } from '../services/api';
import '../styles/HomePage.css';



const HomePage = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await statsApi.getSummary();
        setStats(response);
      } catch (err) {
        console.error('Error fetching stats:', err);
        setError('Failed to load statistics');
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  return (
    <div className="home-container">
      <div className="container">
        <section className="hero-section">
          <h1 className="hero-title">⚔️ VALHALLA ⚔️</h1>
          <p className="hero-subtitle">
            Explore the epic worlds of Vikings and Norsemen! Discover legendary characters 
            from your favorite TV shows and follow the Minnesota Vikings NFL team.
          </p>
        </section>

        <section className="cta-section">
          <Link to="/characters" className="cta-card">
            <span className="cta-icon">🏺</span>
            <h2>TV Characters</h2>
            <p>
              Dive into the rich mythology of Vikings and Norsemen TV series. 
              Explore detailed profiles of your favorite legendary characters.
            </p>
          </Link>

          <Link to="/players" className="cta-card">
            <span className="cta-icon">🏈</span>
            <h2>NFL Players</h2>
            <p>
              Follow the Minnesota Vikings NFL team. Check out player stats, 
              roster information, and team performance data.
            </p>
          </Link>
        </section>

        <section className="stats-section">
          <h2>Platform Statistics</h2>
          {loading ? (
            <div className="loading-spinner" />
          ) : error ? (
            <p style={{ color: '#e74c3c' }}>{error}</p>
          ) : stats ? (
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-number">{stats.characters?.total || 0}</div>
                <div className="stat-label">Total Characters</div>
              </div>
              <div className="stat-card">
                <div className="stat-number">{stats.characters?.vikings || 0}</div>
                <div className="stat-label">Vikings Characters</div>
              </div>
              <div className="stat-card">
                <div className="stat-number">{stats.characters?.norsemen || 0}</div>
                <div className="stat-label">Norsemen Characters</div>
              </div>
              <div className="stat-card">
                <div className="stat-number">{stats.players?.total || 0}</div>
                <div className="stat-label">NFL Players</div>
              </div>
            </div>
          ) : null}
        </section>
      </div>
    </div>
  );
};

export default HomePage;
