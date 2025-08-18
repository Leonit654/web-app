import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import '../styles/Header.css';

const Header = () => {
  const location = useLocation();

  return (
    <header className="header-container">
      <nav className="header-nav">
        <Link to="/" className="nav-logo">⚔️ VALHALLA</Link>
        <div className="nav-links">
          <Link 
            to="/" 
            className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}
          >
            Home
          </Link>
          <Link 
            to="/characters" 
            className={`nav-link ${location.pathname.startsWith('/characters') ? 'active' : ''}`}
          >
            Characters
          </Link>
          <Link 
            to="/players" 
            className={`nav-link ${location.pathname.startsWith('/players') ? 'active' : ''}`}
          >
            NFL Players
          </Link>
        </div>
      </nav>
    </header>
  );
};

export default Header;
