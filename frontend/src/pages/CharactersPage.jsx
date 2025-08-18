import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { characterApi } from '../services/api';
import '../styles/CharactersPage.css';











const CharactersPage = () => {
  const [characters, setCharacters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({});
  const [sources, setSources] = useState([]);
  const [pagination, setPagination] = useState({
    page: 1,
    size: 20,
    total: 0,
    pages: 0
  });

  const fetchCharacters = useCallback(async (page = 1) => {
    try {
      setLoading(true);
      setError(null);
      const response = await characterApi.getCharacters(filters, page, pagination.size);
      setCharacters(response.items);
      setPagination({
        page: response.page,
        size: response.size,
        total: response.total,
        pages: response.pages
      });
    } catch (err) {
      setError('Failed to fetch characters');
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [filters, pagination.size]);

  const fetchSources = useCallback(async () => {
    try {
      const response = await characterApi.getSources();
      setSources(response.sources);
    } catch (err) {
      console.error('Failed to fetch sources:', err);
    }
  }, []);

  useEffect(() => {
    fetchSources();
  }, [fetchSources]);

  useEffect(() => {
    fetchCharacters(1);
  }, [filters, fetchCharacters]);

  const handleSearch = () => {
    fetchCharacters(1);
  };

  const handlePageChange = (newPage) => {
    fetchCharacters(newPage);
  };

  return (
    <div className="characters-container">
      <div className="container">
        <div className="characters-header">
          <h1>TV Characters</h1>
          <p>Explore legendary characters from Vikings and Norsemen TV series</p>
        </div>

        <section className="search-section">
          <div className="search-grid">
            <div className="form-group">
              <label htmlFor="search" className="form-label">Search Characters</label>
              <input
                id="search"
                type="text"
                className="form-input"
                placeholder="Search by name, actor, or description..."
                value={filters.search || ''}
                onChange={(e) => setFilters({ ...filters, search: e.target.value })}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
            </div>

            <div className="form-group">
              <label htmlFor="source" className="form-label">Source</label>
              <select
                id="source"
                className="form-select"
                value={filters.source || ''}
                onChange={(e) => setFilters({ ...filters, source: e.target.value })}
              >
                <option value="">All Sources</option>
                {sources.map(source => (
                  <option key={source} value={source}>{source}</option>
                ))}
              </select>
            </div>

            <button className="search-button" onClick={handleSearch}>
              Search
            </button>
          </div>
        </section>

        {loading ? (
          <p className="loading-text">Loading characters...</p>
        ) : error ? (
          <div className="no-results">
            <h3>Error</h3>
            <p>{error}</p>
          </div>
        ) : characters.length === 0 ? (
          <div className="no-results">
            <h3>No Characters Found</h3>
            <p>Try adjusting your search criteria</p>
          </div>
        ) : (
          <>
            <div className="characters-grid">
              {characters.map(character => (
                <Link key={character.id} to={`/characters/${character.id}`} className="character-card">
                  {character.photo_url ? (
                    <img 
                      src={character.photo_url} 
                      alt={character.name}
                      className="character-image"
                      onError={(e) => {
                        e.target.style.display = 'none';
                        e.target.nextSibling.style.display = 'flex';
                      }}
                    />
                  ) : (
                    <div className="character-image-placeholder">
                      ⚔️
                    </div>
                  )}
                  <h3 className="character-name">{character.name}</h3>
                  <div className="character-meta">Source: {character.source}</div>
                  {character.actor && (
                    <div className="character-actor">Played by {character.actor}</div>
                  )}
                  {character.description && (
                    <p className="character-description">{character.description}</p>
                  )}
                </Link>
              ))}
            </div>

            <div className="pagination">
              <button
                className="page-button"
                onClick={() => handlePageChange(pagination.page - 1)}
                disabled={pagination.page <= 1}
              >
                Previous
              </button>
              
              <span>
                Page {pagination.page} of {pagination.pages} 
                ({pagination.total} total characters)
              </span>
              
              <button
                className="page-button"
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

export default CharactersPage;
