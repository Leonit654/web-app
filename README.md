# 🏛️ Valhalla - Vikings Database Web Application

A comprehensive web application that scrapes and displays data about Vikings and Norsemen TV show characters, plus Minnesota Vikings NFL team players with their statistics. Built with modern web technologies and deployed using Docker.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [Data Sources](#data-sources)
- [Development](#development)
- [Deployment](#deployment)
- [Contributing](#contributing)

## ✨ Features

### 🎭 TV Characters Database
- **Vikings TV Series**: Characters from the 2013 Netflix series with actor information and descriptions
- **Norsemen TV Series**: Characters from the Norwegian comedy series via Wikipedia and IMDB
- **Search & Filter**: Full-text search through character names, actors, and descriptions
- **Individual Pages**: Detailed character profiles with editing capabilities

### 🏈 NFL Players Database
- **Minnesota Vikings Roster**: Complete 2021 season player roster
- **Player Statistics**: Comprehensive 2021 season stats including rushing, passing, receiving, and defensive stats
- **Player Profiles**: Detailed information including college, experience, physical stats
- **Position Filtering**: Filter players by position (QB, RB, WR, etc.)

### 🔄 Data Pipeline
- **Automated Scraping**: Scheduled daily scraping to keep data up-to-date
- **Error Handling**: Robust error handling and logging
- **Data Validation**: Ensures data quality and consistency
- **Continuous Updates**: Pipeline runs automatically via Docker containers

### 🌐 Modern Web Interface
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Beautiful UI**: Viking-themed design with modern CSS and animations
- **Real-time Search**: Instant search results as you type
- **Pagination**: Efficient browsing of large datasets
- **Edit Functionality**: Update character and player information through the web interface

## 🏗️ Architecture

The application follows a modern microservices architecture:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   Database      │
│   (React)       │◄──►│   (FastAPI)     │◄──►│ (PostgreSQL)    │
│   Port: 3000    │    │   Port: 8000    │    │   Port: 5432    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         ▲                        ▲                        ▲
         │                        │                        │
         │              ┌─────────────────┐                │
         │              │   Scraper       │                │
         └──────────────►│   (Python)     │────────────────┘
                        │   Scheduled     │
                        └─────────────────┘
```

### Technology Stack

**Frontend**:
- React 18 with TypeScript
- Styled Components for styling
- React Router for navigation
- Axios for API communication

**Backend**:
- FastAPI (Python)
- SQLAlchemy ORM
- PostgreSQL database
- Pydantic for data validation
- FastAPI Pagination

**Scraping**:
- Selenium WebDriver for dynamic content
- BeautifulSoup for HTML parsing
- Schedule for automated runs
- Chrome headless browser

**Infrastructure**:
- Docker & Docker Compose
- Multi-container orchestration
- Persistent data volumes
- Network isolation

## 🚀 Getting Started

### Prerequisites

- Docker and Docker Compose installed on your system
- At least 4GB RAM for optimal performance
- Internet connection for scraping data

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd web-app
   ```

2. **Start the application**:
   ```bash
   docker-compose up -d
   ```

3. **Wait for initialization** (first run may take 5-10 minutes):
   - Database setup and migrations
   - Initial data scraping
   - Container startup

4. **Access the application**:
   - Frontend: http://localhost:3000
   - API Documentation: http://localhost:8000/docs
   - Database: localhost:5432 (user: valhalla_user, password: valhalla_pass)

### Manual Setup

If you prefer to run components individually:

1. **Database Setup**:
   ```bash
   # Start PostgreSQL
   docker run -d --name valhalla-db \
     -e POSTGRES_DB=valhalla_db \
     -e POSTGRES_USER=valhalla_user \
     -e POSTGRES_PASSWORD=valhalla_pass \
     -p 5432:5432 \
     -v ./database/init.sql:/docker-entrypoint-initdb.d/init.sql \
     postgres:15
   ```

2. **Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   export DATABASE_URL=postgresql://valhalla_user:valhalla_pass@localhost:5432/valhalla_db
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

3. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm start
   ```

4. **Scraper**:
   ```bash
   cd scraper
   pip install -r requirements.txt
   export DATABASE_URL=postgresql://valhalla_user:valhalla_pass@localhost:5432/valhalla_db
   python main.py
   ```

## 📚 API Documentation

### Base URL
- Local: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

### Main Endpoints

#### Characters
- `GET /characters/` - List all characters with filtering
- `GET /characters/{id}` - Get character by ID
- `PUT /characters/{id}` - Update character
- `GET /characters/sources` - Get available sources

#### Players
- `GET /players/` - List all players with filtering
- `GET /players/{id}` - Get player by ID
- `PUT /players/{id}` - Update player
- `GET /players/positions` - Get available positions

#### Statistics
- `GET /stats/summary` - Get database statistics

### Query Parameters

**Characters Endpoint**:
- `source`: Filter by source (vikings, norsemen)
- `search`: Search in name, actor, description
- `page`: Page number (default: 1)
- `size`: Items per page (default: 20)

**Players Endpoint**:
- `position`: Filter by position (QB, RB, WR, etc.)
- `search`: Search in name, position, college
- `page`: Page number (default: 1)
- `size`: Items per page (default: 20)

### Example Requests

```bash
# Get all Vikings characters
curl "http://localhost:8000/characters/?source=vikings"

# Search for quarterbacks
curl "http://localhost:8000/players/?position=QB"

# Get database statistics
curl "http://localhost:8000/stats/summary"
```

## 🔍 Data Sources

### Vikings TV Series
- **Source**: Vikings Fandom Wiki
- **URL**: https://vikings.fandom.com
- **Data Collected**: Character names, actors, descriptions, photos
- **Update Frequency**: Daily

### Norsemen TV Series
- **Sources**: 
  - Wikipedia: https://en.wikipedia.org/wiki/Norsemen_(TV_series)
  - IMDB: https://www.imdb.com/title/tt5905354/
- **Data Collected**: Character names, actors, descriptions
- **Update Frequency**: Daily

### Minnesota Vikings NFL
- **Source**: ESPN
- **URL**: https://www.espn.com/nfl/team/roster/_/name/min/minnesota-vikings
- **Data Collected**: 
  - Player information (name, position, number, college, etc.)
  - 2021 season statistics (rushing, passing, receiving, defense)
- **Update Frequency**: Daily

## 💻 Development

### Project Structure

```
web-app/
├── backend/                 # FastAPI backend
│   ├── database/           # Database configuration
│   ├── models/             # SQLAlchemy models
│   ├── schemas/            # Pydantic schemas
│   ├── main.py            # FastAPI application
│   └── requirements.txt   # Python dependencies
├── frontend/               # React frontend
│   ├── public/            # Static files
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   ├── styles/        # Styled components
│   │   └── types/         # TypeScript definitions
│   └── package.json       # Node dependencies
├── scraper/                # Data scraping service
│   ├── scrapers/          # Individual scrapers
│   ├── database/          # Database utilities
│   ├── main.py           # Scraper orchestrator
│   └── requirements.txt  # Python dependencies
├── database/              # Database initialization
│   └── init.sql          # Database schema
└── docker-compose.yml    # Container orchestration
```

### Database Schema

**Characters Table**:
- id, name, actor, description, photo_url, source
- created_at, updated_at timestamps

**Players Table**:
- Basic info: id, name, position, jersey_number, height, weight, age, college, experience, photo_url
- 2021 Stats: games_played, games_started, rushing_yards, passing_yards, receiving_yards, tackles, sacks, etc.
- Timestamps: created_at, updated_at

### Adding New Data Sources

1. Create a new scraper in `scraper/scrapers/`
2. Implement the scraping logic following existing patterns
3. Update `scraper/main.py` to include the new scraper
4. Add appropriate database models if needed
5. Update API endpoints if new data types are added

### Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `REACT_APP_API_URL`: API base URL for frontend

## 🚢 Deployment

### Docker Compose (Recommended)

The application is designed to be deployed using Docker Compose:

```bash
# Production deployment
docker-compose -f docker-compose.yml up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Update and restart
git pull
docker-compose up -d --build
```

### Individual Deployment

Each service can be deployed independently:

1. **Database**: PostgreSQL 15 with initialization scripts
2. **Backend**: FastAPI application on port 8000
3. **Frontend**: React application on port 3000
4. **Scraper**: Python service running on schedule

### Production Considerations

- Set up SSL certificates for HTTPS
- Configure proper CORS settings
- Set up monitoring and logging
- Use environment-specific configurations
- Set up backup strategy for database
- Consider using a reverse proxy (nginx)

## 📊 Monitoring & Maintenance

### Health Checks

- Backend: `GET /health`
- Database: Connection monitoring
- Scraper: Log file monitoring

### Logs

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs scraper
```

### Database Maintenance

```bash
# Backup database
docker exec valhalla-db pg_dump -U valhalla_user valhalla_db > backup.sql

# Restore database
docker exec -i valhalla-db psql -U valhalla_user valhalla_db < backup.sql
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Development Guidelines

- Follow existing code style and patterns
- Add appropriate error handling
- Include logging for debugging
- Update documentation for new features
- Test thoroughly before submitting

## 📝 License

This project is provided as-is for educational and demonstration purposes.

## 🆘 Support

For issues and questions:
1. Check existing issues in the repository
2. Create a new issue with detailed description
3. Include logs and error messages
4. Specify your environment (OS, Docker version, etc.)

## 🎯 Roadmap

- [ ] Add more TV series (Last Kingdom, Marco Polo)
- [ ] Include historical player seasons
- [ ] Add data export functionality
- [ ] Implement user authentication
- [ ] Add advanced analytics and charts
- [ ] Mobile application
- [ ] Real-time notifications for data updates

---

Built with ⚔️ by the Valhalla development team