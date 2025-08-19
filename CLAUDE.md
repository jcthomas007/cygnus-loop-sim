# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Goal:** Create an interactive 3D web-based simulation of the Cygnus Loop supernova remnant showing its temporal evolution over thousands of years.

**User:** Astrophotographer with 12-panel mosaic data in multiple spectral bands (Hα, O-III, R, G, B, L) and Gaia star catalog data.

**Target Platform:** Local development with web deployment capability, optimized for older laptop hardware.

This is a Python Flask web application that combines a lightweight backend with a Three.js frontend for 3D visualization of the Cygnus Loop supernova remnant evolution.

## Project Structure

- `app.py` - Flask main application with API endpoints
- `config.py` - Configuration for external data paths (user FITS/XPSD files)
- `models/` - Python modules for simulation logic
  - `expansion.py` - Supernova expansion modeling (linear + extensible for hydrodynamical)
  - `data_loader.py` - FITS/XPSD file processing utilities
- `static/` - Frontend assets
  - `js/simulation.js` - Main Three.js 3D application
  - `js/controls.js` - Camera and time navigation controls
  - `js/three.min.js` - Three.js library for 3D rendering
  - `css/style.css` - UI styling for controls and panels
  - `images/` - Processed texture cache
- `templates/index.html` - Main web interface
- `cache/` - Processed data cache directory
- `venv/` - Python virtual environment

## Development Setup

### Python Environment
```bash
# Activate virtual environment
source venv/bin/activate  # Unix/macOS
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Configure external data paths in config.py
# Update GAIA_DATA_PATH and LOOP_DATA_PATH to user's data locations

# Download Three.js library
curl -o static/js/three.min.js https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js

# Run the Flask application
python app.py
```

### Development Commands
- `python app.py` - Run the development server (http://localhost:5000)
- `pip install -r requirements.txt` - Install Python dependencies
- `pip freeze > requirements.txt` - Update requirements file

### Configuration
Update `config.py` with paths to user's external data:
```python
GAIA_DATA_PATH = "/path/to/gaia/xpsd/files"
LOOP_DATA_PATH = "/path/to/fits/files"
```

## Architecture Notes

**Technology Stack:**
- **Backend:** Flask (Python) - lightweight web server with API endpoints
- **Frontend:** HTML5 + Three.js for 3D rendering
- **Data Integration:** External FITS files and Gaia .xpsd files (no copying large files)
- **Caching:** Processed data cache for performance optimization

**Data Flow:**
```
User Data (External) → Flask API → Three.js Frontend → 3D Visualization
     ↓                    ↓              ↓
FITS Files         Processing Cache   Interactive Controls
.xpsd Files        Star Data          Time Navigation
```

**Key Constraints:**
- Must run on older laptop hardware (limited GPU/memory)
- Large files remain in original locations (no copying)
- Performance optimization with adjustable quality settings
- Real-time temporal navigation (-8000 to +5000 years from present)

## API Endpoints

- `GET /` - Main simulation interface
- `GET /api/stars` - Star catalog data for 3D rendering
- `GET /api/loop-state/<time>` - Loop geometry at specified time
- `GET /api/expansion-params` - Current model parameters
- `POST /api/expansion-params` - Update model parameters
- `GET /api/texture-data` - Processed mosaic texture information

## Implementation Status & Development Priorities

### ✅ Framework Complete (verify implementation)
- Flask backend with API endpoints
- Configuration system for external data paths
- Simple expansion model with extensibility
- Three.js scene setup and camera controls
- Time controls (play, rewind, speed adjustment)
- Performance controls for older hardware
- FITS file processing framework
- UI panels and styling
- Caching system for processed data

### 🟡 Partially Implemented (complete these)
- **XPSD Parser:** Framework exists but needs .xpsd format investigation
- **Texture Integration:** FITS processing works, mosaic stitching needed
- **Expansion Model:** Simple spherical model, ready for advanced physics

### ❌ Priority Development Tasks
1. **Complete file generation system** - All remaining model/template files
2. **Basic functionality testing** - Ensure 3D scene loads and responds
3. **FITS texture integration** - Display processed mosaic on 3D shell
4. **XPSD format investigation** - Research PixInsight database structure
5. **Performance optimization** - Smooth operation on target hardware

## Key Features to Implement

### Time Controls
- Play/pause, rewind, fast-forward buttons
- Time slider (-8000 to +5000 years)
- Speed adjustment (0.1x to 10x)
- Current time display with age information

### Spatial Controls
- Mouse drag rotation, scroll zoom
- Preset camera positions (Earth, closeup, inside, overview)
- Position display (distance, RA/Dec coordinates)
- Reset to Earth view

### Performance Controls
- Star count adjustment (1K-15K stars)
- Rendering quality (low/medium/high)
- FPS target selection

### Information Display
- Current Loop radius (light years and angular)
- Loop age and expansion velocity
- Scale indicators for current zoom level
- Performance stats (FPS, stars rendered)

## Data Integration Details

### Gaia Star Data (.xpsd files)
- **Location:** User-specified external directory
- **Format:** PixInsight database files (format needs investigation)
- **Processing:** Filter for Cygnus region, magnitude limits, convert to 3D coordinates
- **Current Status:** Sample data generation working, real parser needed

### Cygnus Loop FITS Data
- **Location:** User-specified external directory
- **Format:** 12-panel mosaic in multiple spectral bands (Hα, O-III, R, G, B, L)
- **Processing:** FITS → normalized PNG → web texture → 3D shell mapping
- **Current Status:** Individual FITS processing working, mosaic assembly needed

## Development Guidelines for Claude Code

### Core Principles
- **Prioritize functionality over visual polish** - Get basic simulation working first
- **Respect hardware limitations** - Include performance monitoring and controls
- **Maintain extensibility** - Code structure should support planned enhancements
- **Use external data paths** - Never copy large files into project directory
- **Include comprehensive error handling** - Graceful fallbacks for missing data
- **Follow scientific accuracy** - Realistic physics and observational constraints

### Error Handling & Fallbacks
- **Missing data files:** Automatic fallback to sample/placeholder data
- **FITS processing errors:** Skip problematic files, continue with available data
- **Performance issues:** Automatic quality reduction, star count limiting
- **Browser compatibility:** WebGL detection, graceful degradation

### Key Files to Understand

When implementing features:
1. **`app.py`** - Flask routes and API endpoint setup
2. **`config.py`** - External data path configuration
3. **`models/expansion.py`** - Supernova expansion physics (linear → hydrodynamical)
4. **`models/data_loader.py`** - FITS/XPSD file processing and caching
5. **`static/js/simulation.js`** - Main Three.js 3D application and rendering
6. **`static/js/controls.js`** - Time navigation and camera controls
7. **`static/css/style.css`** - UI styling for control panels