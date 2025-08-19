"""
Configuration settings for Cygnus Loop Simulation
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.absolute()

# External data paths - users should update these to point to their data
GAIA_DATA_PATH = os.environ.get('GAIA_DATA_PATH', BASE_DIR / 'sample_data' / 'gaia')
LOOP_DATA_PATH = os.environ.get('LOOP_DATA_PATH', BASE_DIR / 'sample_data' / 'loop')

# Cache directory for processed data
CACHE_DIR = BASE_DIR / 'cache'
CACHE_DIR.mkdir(exist_ok=True)

# Static assets
STATIC_DIR = BASE_DIR / 'static'
IMAGES_DIR = STATIC_DIR / 'images'
IMAGES_DIR.mkdir(exist_ok=True)

# Flask configuration
FLASK_CONFIG = {
    'DEBUG': True,
    'HOST': '0.0.0.0',
    'PORT': 5001,
    'THREADED': True
}

# Simulation parameters
SIMULATION_CONFIG = {
    # Time range in years (relative to present)
    'TIME_MIN': -8000,  # 8000 years ago
    'TIME_MAX': 5000,   # 5000 years in future
    'TIME_CURRENT': 0,  # Present day
    
    # Physical parameters
    'EXPANSION_VELOCITY': 100,  # km/s
    'CURRENT_RADIUS': 35,       # light years
    'DISTANCE_TO_EARTH': 2600,  # light years
    
    # Rendering parameters
    'DEFAULT_STAR_COUNT': 5000,
    'MAX_STAR_COUNT': 15000,
    'MIN_STAR_COUNT': 1000,
    'DEFAULT_QUALITY': 'medium',  # low, medium, high
    'TARGET_FPS': 30
}

# Data processing parameters
DATA_CONFIG = {
    'FITS_CACHE_EXPIRY': 86400,  # 24 hours in seconds
    'TEXTURE_SIZE': 512,         # Default texture resolution
    'SPECTRAL_BANDS': ['Ha', 'OIII', 'R', 'G', 'B', 'L'],
    'MOSAIC_PANELS': 12
}

# Error handling
ERROR_CONFIG = {
    'ENABLE_FALLBACKS': True,
    'SAMPLE_DATA_GENERATION': True,
    'GRACEFUL_DEGRADATION': True
}