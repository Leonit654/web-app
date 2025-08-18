import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { characterApi } from '../services/api';
import '../styles/CharacterDetailPage.css';

const CharacterDetailPage = () => {
  const { id } = useParams();
  
  const [character, setCharacter] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [editData, setEditData] = useState({});

  useEffect(() => {
    const fetchCharacter = async () => {
      if (!id) return;
      
      try {
        setLoading(true);
        setError(null);
        const data = await characterApi.getCharacter(parseInt(id));
        setCharacter(data);
        setEditData({
          name: data.name,
          actor: data.actor || '',
          description: data.description || '',
          photo_url: data.photo_url || ''
        });
      } catch (err) {
        setError('Failed to fetch character details');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchCharacter();
  }, [id]);

  const handleEdit = () => {
    setEditing(true);
  };

  const handleCancel = () => {
    setEditing(false);
    if (character) {
      setEditData({
        name: character.name,
        actor: character.actor || '',
        description: character.description || '',
        photo_url: character.photo_url || ''
      });
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!character || !id) return;

    try {
      setSaving(true);
      const updatedCharacter = await characterApi.updateCharacter(parseInt(id), editData);
      setCharacter(updatedCharacter);
      setEditing(false);
    } catch (err) {
      console.error('Failed to update character:', err);
      alert('Failed to update character. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="detail-container">
        <div className="container">
          <div className="loading-text">Loading character details...</div>
        </div>
      </div>
    );
  }

  if (error || !character) {
    return (
      <div className="detail-container">
        <div className="container">
          <Link to="/characters" className="back-link">
            ← Back to Characters
          </Link>
          <div className="error-text">
            <h3>Character Not Found</h3>
            <p>{error || 'The requested character could not be found.'}</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="detail-container">
      <div className="container">
        <Link to="/characters" className="back-link">
          ← Back to Characters
        </Link>
        
        <div className="character-card">
          <div className="character-header">
            {character.photo_url ? (
              <img 
                src={character.photo_url} 
                alt={character.name}
                className="character-image"
              />
            ) : (
              <div className="character-image-placeholder">
                ⚔️
              </div>
            )}
            
            <div className="character-info">
              <h1 className="character-name">{character.name}</h1>
              
              <div className="character-meta">
                <div className="meta-item">
                  <span className="label">Source:</span>
                  {character.source}
                </div>
                <div className="meta-item">
                  <span className="label">Added:</span>
                  {new Date(character.created_at).toLocaleDateString()}
                </div>
              </div>

              {character.actor && (
                <div className="actor-info">
                  <div className="actor-label">Portrayed by:</div>
                  <div className="actor-name">{character.actor}</div>
                </div>
              )}
            </div>
          </div>

          <div className="character-body">
            {character.description && (
              <div className="description">
                <h3>Description</h3>
                <p>{character.description}</p>
              </div>
            )}

            <div className="edit-section">
              {!editing ? (
                <button className="edit-button" onClick={handleEdit}>
                  Edit Character
                </button>
              ) : (
                <form className="edit-form" onSubmit={handleSave}>
                  <div className="edit-form-group">
                    <label htmlFor="name" className="edit-form-label">Name</label>
                    <input
                      id="name"
                      type="text"
                      className="edit-form-input"
                      value={editData.name || ''}
                      onChange={(e) => setEditData({ ...editData, name: e.target.value })}
                      required
                    />
                  </div>

                  <div className="edit-form-group">
                    <label htmlFor="actor" className="edit-form-label">Actor</label>
                    <input
                      id="actor"
                      type="text"
                      className="edit-form-input"
                      value={editData.actor || ''}
                      onChange={(e) => setEditData({ ...editData, actor: e.target.value })}
                      placeholder="Actor name"
                    />
                  </div>

                  <div className="edit-form-group">
                    <label htmlFor="description" className="edit-form-label">Description</label>
                    <textarea
                      id="description"
                      className="edit-form-textarea"
                      value={editData.description || ''}
                      onChange={(e) => setEditData({ ...editData, description: e.target.value })}
                      placeholder="Character description"
                    />
                  </div>

                  <div className="edit-form-group">
                    <label htmlFor="photo_url" className="edit-form-label">Photo URL</label>
                    <input
                      id="photo_url"
                      type="url"
                      className="edit-form-input"
                      value={editData.photo_url || ''}
                      onChange={(e) => setEditData({ ...editData, photo_url: e.target.value })}
                      placeholder="https://example.com/image.jpg"
                    />
                  </div>

                  <div>
                    <button type="submit" className="save-button" disabled={saving}>
                      {saving ? 'Saving...' : 'Save Changes'}
                    </button>
                    <button type="button" className="cancel-button" onClick={handleCancel}>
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

export default CharacterDetailPage;