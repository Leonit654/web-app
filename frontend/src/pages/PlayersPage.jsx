import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { playerApi } from '../services/api';
import '../styles/PlayersPage.css';

const PlayersPage = () => {
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({});
  const [positions, setPositions] = useState([]);
  const [pagination, setPagination] = useState({
    page: 1,
    size: 12,
    total: 0,
    pages: 0
  });

  const fetchPlayers = useCallback(async (page = 1) => {
    try {
      setLoading(true);
      setError(null);
      const response = await playerApi.getPlayers(filters, page, pagination.size);
      setPlayers(response.items);
      setPagination({
        page: response.page,
        size: response.size,
        total: response.total,
        pages: response.pages
      });
    } catch (err) {
      setError('Failed to fetch players');
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [filters, pagination.size]);

  const fetchPositions = useCallback(async () => {
    try {
      const response = await playerApi.getPositions();
      setPositions(response.positions);
    } catch (err) {
      console.error('Failed to fetch positions:', err);
    }
  }, []);

  useEffect(() => {
    fetchPositions();
  }, [fetchPositions]);

  useEffect(() => {
    fetchPlayers(1);
  }, [filters, fetchPlayers]);

  const handleSearch = () => {
    fetchPlayers(1);
  };

  const handlePageChange = (newPage) => {
    fetchPlayers(newPage);
  };

  const getRelevantStats = (player) => {
    const stats = [];
    
    if (player.games_played) stats.push({ label: 'Games', value: player.games_played });
    if (player.rushing_yards) stats.push({ label: 'Rush Yds', value: player.rushing_yards });
    if (player.receiving_yards) stats.push({ label: 'Rec Yds', value: player.receiving_yards });
    if (player.passing_yards) stats.push({ label: 'Pass Yds', value: player.passing_yards });
    if (player.tackles) stats.push({ label: 'Tackles', value: player.tackles });
    if (player.sacks) stats.push({ label: 'Sacks', value: player.sacks });
    
    return stats.slice(0, 3); // Show top 3 relevant stats
  };

  return (
    <div className="players-container">
      <div className="container">
        <div className="players-header">
          <h1>Minnesota Vikings Players</h1>
          <p>Browse the roster with 2021 season statistics and player information</p>
        </div>

        <section className="players-search-section">
          <div className="players-search-grid">
            <div className="form-group">
              <label htmlFor="search" className="form-label">Search Players</label>
              <input
                id="search"
                type="text"
                className="form-input"
                placeholder="Search by name, position, or college..."
                value={filters.search || ''}
                onChange={(e) => setFilters({ ...filters, search: e.target.value })}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
            </div>

            <div className="form-group">
              <label htmlFor="position" className="form-label">Position</label>
              <select
                id="position"
                className="form-select"
                value={filters.position || ''}
                onChange={(e) => setFilters({ ...filters, position: e.target.value })}
              >
                <option value="">All Positions</option>
                {positions.map(position => (
                  <option key={position} value={position}>{position}</option>
                ))}
              </select>
            </div>

            <button className="search-button" onClick={handleSearch}>
              Search
            </button>
          </div>
        </section>

        {loading ? (
          <p className="players-loading-text">Loading players...</p>
        ) : error ? (
          <div className="players-no-results">
            <h3>Error</h3>
            <p>{error}</p>
          </div>
        ) : players.length === 0 ? (
          <div className="players-no-results">
            <h3>No Players Found</h3>
            <p>Try adjusting your search criteria</p>
          </div>
        ) : (
          <>
            <div className="players-grid">
              {players.map(player => (
                <Link key={player.id} to={`/players/${player.id}`} className="player-card">
                  {player.photo_url ? (
                    <img 
                      src={player.photo_url} 
                      alt={player.name}
                      className="player-image"
                      onError={(e) => {
                        e.target.style.display = 'none';
                        e.target.nextSibling.style.display = 'flex';
                      }}
                    />
                  ) : (
                    <div className="player-image-placeholder">
                      🏈
                    </div>
                  )}
                  
                  <div className="player-info">
                    <h3 className="player-name">{player.name}</h3>
                    <div className="player-meta">
                      {player.position && <span>Position: {player.position}</span>}
                      {player.jersey_number && <span>#{player.jersey_number}</span>}
                      {player.college && <span>{player.college}</span>}
                    </div>
                    
                    {getRelevantStats(player).length > 0 && (
                      <div className="player-stats">
                        <div className="player-stats-grid">
                          {getRelevantStats(player).map((stat, index) => (
                            <div key={index} className="player-stat-item">
                              <span className="player-stat-label">{stat.label}</span>
                              <span className="player-stat-value">{stat.value}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </Link>
              ))}
            </div>

            <div className="players-pagination">
              <button
                className="players-page-button"
                onClick={() => handlePageChange(pagination.page - 1)}
                disabled={pagination.page <= 1}
              >
                Previous
              </button>
              
              <span>
                Page {pagination.page} of {pagination.pages} 
                ({pagination.total} total players)
              </span>
              
              <button
                className="players-page-button"
                onClick={() => handlePageChange(pagination.page + 1)}
                disabled={pagination.page >= pagination.pages}
              >
                Next
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default PlayersPage;