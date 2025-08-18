import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { playerApi } from '../services/api';
import '../styles/PlayerDetailPage.css';

const PlayerDetailPage = () => {
  const { id } = useParams();
  
  const [player, setPlayer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [editData, setEditData] = useState({});

  useEffect(() => {
    const fetchPlayer = async () => {
      if (!id) return;
      
      try {
        setLoading(true);
        setError(null);
        const data = await playerApi.getPlayer(parseInt(id));
        setPlayer(data);
        setEditData({ ...data });
      } catch (err) {
        setError('Failed to fetch player details');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchPlayer();
  }, [id]);

  const handleEdit = () => {
    setEditing(true);
  };

  const handleCancel = () => {
    setEditing(false);
    if (player) {
      setEditData({ ...player });
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!player || !id) return;

    try {
      setSaving(true);
      const updatedPlayer = await playerApi.updatePlayer(parseInt(id), editData);
      setPlayer(updatedPlayer);
      setEditing(false);
    } catch (err) {
      console.error('Failed to update player:', err);
      alert('Failed to update player. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  const getPlayerStats = (player) => [
    { label: 'Games Played', value: player.games_played },
    { label: 'Games Started', value: player.games_started },
    { label: 'Rushing Yards', value: player.rushing_yards },
    { label: 'Rush Attempts', value: player.rushing_attempts },
    { label: 'Rushing TDs', value: player.rushing_touchdowns },
    { label: 'Receiving Yards', value: player.receiving_yards },
    { label: 'Receptions', value: player.receptions },
    { label: 'Receiving TDs', value: player.receiving_touchdowns },
    { label: 'Passing Yards', value: player.passing_yards },
    { label: 'Pass Attempts', value: player.pass_attempts },
    { label: 'Completions', value: player.pass_completions },
    { label: 'Passing TDs', value: player.passing_touchdowns },
    { label: 'Interceptions', value: player.interceptions },
    { label: 'Tackles', value: player.tackles },
    { label: 'Sacks', value: player.sacks },
    { label: 'Def Interceptions', value: player.interceptions_defense },
    { label: 'Forced Fumbles', value: player.forced_fumbles },
  ].filter(stat => stat.value != null && stat.value > 0);

  if (loading) {
    return (
      <div className="player-detail-container">
        <div className="container">
          <div className="player-loading-text">Loading player details...</div>
        </div>
      </div>
    );
  }

  if (error || !player) {
    return (
      <div className="player-detail-container">
        <div className="container">
          <Link to="/players" className="player-back-link">
            ← Back to Players
          </Link>
          <div className="player-error-text">
            <h3>Player Not Found</h3>
            <p>{error || 'The requested player could not be found.'}</p>
          </div>
        </div>
      </div>
    );
  }

  const stats = getPlayerStats(player);

  return (
    <div className="player-detail-container">
      <div className="container">
        <Link to="/players" className="player-back-link">
          ← Back to Players
        </Link>
        
        <div className="player-card">
          <div className="player-header">
            {player.photo_url ? (
              <img 
                src={player.photo_url} 
                alt={player.name}
                className="player-image"
              />
            ) : (
              <div className="player-image-placeholder">
                🏈
              </div>
            )}
            
            <div className="player-info">
              <h1 className="player-name">{player.name}</h1>
              
              <div className="player-meta">
                {player.jersey_number && (
                  <div className="jersey-number">#{player.jersey_number}</div>
                )}
                {player.position && (
                  <div className="player-meta-item">
                    <span className="label">Position:</span>
                    {player.position}
                  </div>
                )}
                <div className="player-meta-item">
                  <span className="label">Added:</span>
                  {new Date(player.created_at).toLocaleDateString()}
                </div>
              </div>
            </div>
          </div>

          <div className="player-body">
            {/* Biography Section */}
            <div className="biography-section">
              <h3>Player Information</h3>
              <div className="bio-grid">
                {player.height && (
                  <div className="bio-item">
                    <div className="bio-label">Height</div>
                    <div className="bio-value">{player.height}</div>
                  </div>
                )}
                {player.weight && (
                  <div className="bio-item">
                    <div className="bio-label">Weight</div>
                    <div className="bio-value">{player.weight}</div>
                  </div>
                )}
                {player.age && (
                  <div className="bio-item">
                    <div className="bio-label">Age</div>
                    <div className="bio-value">{player.age}</div>
                  </div>
                )}
                {player.college && (
                  <div className="bio-item">
                    <div className="bio-label">College</div>
                    <div className="bio-value">{player.college}</div>
                  </div>
                )}
                {player.experience && (
                  <div className="bio-item">
                    <div className="bio-label">Experience</div>
                    <div className="bio-value">{player.experience}</div>
                  </div>
                )}
              </div>
            </div>

            {/* Statistics Section */}
            {stats.length > 0 && (
              <div className="player-stats-section">
                <h3>2021 Season Statistics</h3>
                <div className="player-stats-grid">
                  {stats.map((stat, index) => (
                    <div key={index} className="player-stat-card">
                      <div className="value">{stat.value}</div>
                      <div className="label">{stat.label}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="player-edit-section">
              {!editing ? (
                <button className="player-edit-button" onClick={handleEdit}>
                  Edit Player
                </button>
              ) : (
                <form className="player-edit-form" onSubmit={handleSave}>
                  <div className="player-edit-form-group">
                    <label htmlFor="name" className="player-edit-form-label">Name</label>
                    <input
                      id="name"
                      type="text"
                      className="player-edit-form-input"
                      value={editData.name || ''}
                      onChange={(e) => setEditData({ ...editData, name: e.target.value })}
                      required
                    />
                  </div>

                  <div className="player-edit-form-group">
                    <label htmlFor="position" className="player-edit-form-label">Position</label>
                    <input
                      id="position"
                      type="text"
                      className="player-edit-form-input"
                      value={editData.position || ''}
                      onChange={(e) => setEditData({ ...editData, position: e.target.value })}
                      placeholder="e.g., QB, RB, WR"
                    />
                  </div>

                  <div className="player-edit-form-group">
                    <label htmlFor="jersey_number" className="player-edit-form-label">Jersey Number</label>
                    <input
                      id="jersey_number"
                      type="number"
                      className="player-edit-form-input"
                      value={editData.jersey_number || ''}
                      onChange={(e) => setEditData({ ...editData, jersey_number: parseInt(e.target.value) || null })}
                      min="1"
                      max="99"
                    />
                  </div>

                  <div className="player-edit-form-group">
                    <label htmlFor="height" className="player-edit-form-label">Height</label>
                    <input
                      id="height"
                      type="text"
                      className="player-edit-form-input"
                      value={editData.height || ''}
                      onChange={(e) => setEditData({ ...editData, height: e.target.value })}
                      placeholder="e.g., 6'2&quot;"
                    />
                  </div>

                  <div className="player-edit-form-group">
                    <label htmlFor="weight" className="player-edit-form-label">Weight</label>
                    <input
                      id="weight"
                      type="text"
                      className="player-edit-form-input"
                      value={editData.weight || ''}
                      onChange={(e) => setEditData({ ...editData, weight: e.target.value })}
                      placeholder="e.g., 225 lbs"
                    />
                  </div>

                  <div className="player-edit-form-group">
                    <label htmlFor="college" className="player-edit-form-label">College</label>
                    <input
                      id="college"
                      type="text"
                      className="player-edit-form-input"
                      value={editData.college || ''}
                      onChange={(e) => setEditData({ ...editData, college: e.target.value })}
                      placeholder="e.g., University of Minnesota"
                    />
                  </div>

                  <div className="player-edit-form-group">
                    <label htmlFor="photo_url" className="player-edit-form-label">Photo URL</label>
                    <input
                      id="photo_url"
                      type="url"
                      className="player-edit-form-input"
                      value={editData.photo_url || ''}
                      onChange={(e) => setEditData({ ...editData, photo_url: e.target.value })}
                      placeholder="https://example.com/image.jpg"
                    />
                  </div>

                  <div>
                    <button type="submit" className="player-save-button" disabled={saving}>
                      {saving ? 'Saving...' : 'Save Changes'}
                    </button>
                    <button type="button" className="player-cancel-button" onClick={handleCancel}>
                      Cancel
                    </button>
                  </div>
                </form>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PlayerDetailPage;