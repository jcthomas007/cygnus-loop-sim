"""
Data Loader for Cygnus Loop Simulation
Handles FITS file processing, XPSD star catalog parsing, and data caching
"""

import os
import json
import time
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import logging
import hashlib

# Import astronomical libraries with fallbacks
try:
    from astropy.io import fits
    from astropy.coordinates import SkyCoord
    from astropy import units as u
    ASTROPY_AVAILABLE = True
except ImportError:
    ASTROPY_AVAILABLE = False
    logging.warning("Astropy not available - using fallback data generation")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("PIL not available - texture processing disabled")

logger = logging.getLogger(__name__)

class DataLoader:
    """
    Handles loading and processing of astronomical data files
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize data loader"""
        from config import GAIA_DATA_PATH, LOOP_DATA_PATH, CACHE_DIR, DATA_CONFIG, ERROR_CONFIG
        
        self.gaia_path = Path(GAIA_DATA_PATH)
        self.loop_path = Path(LOOP_DATA_PATH)
        self.cache_dir = Path(CACHE_DIR)
        self.data_config = DATA_CONFIG
        self.error_config = ERROR_CONFIG
        
        # Create cache directories
        self.cache_dir.mkdir(exist_ok=True)
        (self.cache_dir / 'stars').mkdir(exist_ok=True)
        (self.cache_dir / 'textures').mkdir(exist_ok=True)
        
        # In-memory caches
        self._star_cache = {}
        self._texture_cache = {}
        
        # Performance tracking
        self._memory_usage = 0
        self._last_cleanup = time.time()
        
        logger.info(f"DataLoader initialized with paths: GAIA={self.gaia_path}, LOOP={self.loop_path}")
    
    def get_star_data(self, count: int = 5000) -> List[Dict]:
        """
        Get star catalog data for 3D rendering
        
        Args:
            count: Number of stars to return
            
        Returns:
            List of star dictionaries with position, magnitude, color data
        """
        cache_key = f"stars_{count}"
        
        # Check memory cache first
        if cache_key in self._star_cache:
            return self._star_cache[cache_key]
        
        # Check disk cache
        cache_file = self.cache_dir / 'stars' / f'{cache_key}.json'
        if cache_file.exists() and self._is_cache_valid(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    stars = json.load(f)
                self._star_cache[cache_key] = stars
                return stars
            except Exception as e:
                logger.warning(f"Failed to load cached stars: {e}")
        
        # Generate or load new data
        try:
            if self.gaia_path.exists() and self._has_xpsd_files():
                stars = self._load_gaia_stars(count)
            else:
                logger.info("GAIA data not found, generating sample stars")
                stars = self.get_sample_stars(count)
            
            # Cache the result
            self._cache_stars(cache_key, stars)
            return stars
            
        except Exception as e:
            logger.error(f"Error loading star data: {e}")
            if self.error_config['SAMPLE_DATA_GENERATION']:
                return self.get_sample_stars(count)
            raise
    
    def _has_xpsd_files(self) -> bool:
        """Check if XPSD files are available"""
        if not self.gaia_path.exists():
            return False
        return len(list(self.gaia_path.glob('*.xpsd'))) > 0
    
    def _load_gaia_stars(self, count: int) -> List[Dict]:
        """Load stars from GAIA XPSD files"""
        # TODO: Implement actual XPSD file parsing
        # For now, this is a placeholder that generates sample data
        logger.warning("XPSD parsing not yet implemented, generating sample data")
        return self.get_sample_stars(count)
    
    def get_sample_stars(self, count: int) -> List[Dict]:
        """Generate sample star data for testing"""
        stars = []
        
        # Define Cygnus constellation region (approximate)
        ra_center = 310.0  # degrees
        dec_center = 40.0  # degrees
        region_size = 30.0  # degrees
        
        np.random.seed(42)  # Reproducible results
        
        for i in range(count):
            # Random position in Cygnus region
            ra = ra_center + (np.random.random() - 0.5) * region_size
            dec = dec_center + (np.random.random() - 0.5) * region_size
            
            # Convert to Cartesian coordinates for 3D rendering
            # Assume distance for visualization
            distance = 100 + np.random.exponential(500)  # light years
            
            ra_rad = np.radians(ra)
            dec_rad = np.radians(dec)
            
            x = distance * np.cos(dec_rad) * np.cos(ra_rad)
            y = distance * np.cos(dec_rad) * np.sin(ra_rad)
            z = distance * np.sin(dec_rad)
            
            # Magnitude distribution (brighter stars are rarer)
            magnitude = np.random.gamma(2, 2) + 4  # Magnitude 4-14
            
            # Color based on magnitude and random spectral type
            spectral_types = ['O', 'B', 'A', 'F', 'G', 'K', 'M']
            spectral_probs = [0.00003, 0.13, 0.6, 3, 7.6, 12.1, 76.56997]  # Main sequence distribution (adjusted to sum to 100)
            spectral_type = np.random.choice(spectral_types, p=np.array(spectral_probs)/100)
            
            # Color temperature based on spectral type
            color_temps = {'O': 40000, 'B': 20000, 'A': 8500, 'F': 6500, 'G': 5500, 'K': 4000, 'M': 3000}
            color_temp = color_temps[spectral_type]
            
            # Convert color temperature to RGB (simplified)
            r, g, b = self._temp_to_rgb(color_temp)
            
            stars.append({
                'id': i,
                'ra': ra,
                'dec': dec,
                'distance': distance,
                'position': [x, y, z],
                'magnitude': magnitude,
                'color': [r, g, b],
                'spectral_type': spectral_type,
                'color_temp': color_temp
            })
        
        return stars
    
    def _temp_to_rgb(self, temp: float) -> Tuple[float, float, float]:
        """Convert color temperature to RGB values"""
        # Simplified black body radiation to RGB conversion
        temp = temp / 100
        
        if temp <= 66:
            r = 255
            g = temp
            g = 99.4708025861 * np.log(g) - 161.1195681661
            if temp >= 19:
                b = temp - 10
                b = 138.5177312231 * np.log(b) - 305.0447927307
            else:
                b = 0
        else:
            r = temp - 60
            r = 329.698727446 * (r ** -0.1332047592)
            g = temp - 60
            g = 288.1221695283 * (g ** -0.0755148492)
            b = 255
        
        # Normalize to 0-1 range
        r = max(0, min(255, r)) / 255
        g = max(0, min(255, g)) / 255
        b = max(0, min(255, b)) / 255
        
        return r, g, b
    
    def get_texture_info(self) -> List[Dict]:
        """Get information about available textures"""
        textures = []
        
        try:
            if self.loop_path.exists() and self._has_fits_files():
                textures = self._load_fits_textures()
            else:
                logger.info("FITS data not found, using sample textures")
                textures = self._get_sample_textures()
                
        except Exception as e:
            logger.error(f"Error loading texture info: {e}")
            if self.error_config['ENABLE_FALLBACKS']:
                textures = self._get_sample_textures()
        
        return textures
    
    def _has_fits_files(self) -> bool:
        """Check if FITS files are available"""
        if not self.loop_path.exists():
            return False
        return len(list(self.loop_path.glob('*.fits'))) > 0 or len(list(self.loop_path.glob('*.fit'))) > 0
    
    def _load_fits_textures(self) -> List[Dict]:
        """Load and process FITS files into web textures"""
        textures = []
        
        # Find FITS files
        fits_files = list(self.loop_path.glob('*.fits')) + list(self.loop_path.glob('*.fit'))
        
        for fits_file in fits_files:
            try:
                texture_info = self._process_fits_file(fits_file)
                if texture_info:
                    textures.append(texture_info)
            except Exception as e:
                logger.warning(f"Failed to process FITS file {fits_file}: {e}")
        
        return textures
    
    def _process_fits_file(self, fits_file: Path) -> Optional[Dict]:
        """Process a single FITS file into web texture"""
        if not ASTROPY_AVAILABLE:
            logger.warning("Astropy not available for FITS processing")
            return None
        
        try:
            # Generate cache filename
            file_hash = hashlib.md5(str(fits_file).encode()).hexdigest()
            cache_name = f"{fits_file.stem}_{file_hash}"
            texture_file = self.cache_dir / 'textures' / f"{cache_name}.png"
            
            # Check if already processed
            if texture_file.exists() and self._is_cache_valid(texture_file):
                return {
                    'name': fits_file.stem,
                    'url': f'/static/images/{texture_file.name}',
                    'type': 'fits_processed',
                    'source_file': str(fits_file),
                    'size': self.data_config['TEXTURE_SIZE']
                }
            
            # Process FITS file
            with fits.open(fits_file) as hdul:
                data = hdul[0].data
                header = hdul[0].header
                
                if data is None:
                    logger.warning(f"No data in FITS file {fits_file}")
                    return None
                
                # Normalize data to 0-255 range
                data = np.nan_to_num(data)
                data_min, data_max = np.percentile(data, [1, 99])  # Robust normalization
                normalized = np.clip((data - data_min) / (data_max - data_min) * 255, 0, 255).astype(np.uint8)
                
                # Resize if needed
                if PIL_AVAILABLE:
                    image = Image.fromarray(normalized, mode='L')
                    if image.size != (self.data_config['TEXTURE_SIZE'], self.data_config['TEXTURE_SIZE']):
                        image = image.resize((self.data_config['TEXTURE_SIZE'], self.data_config['TEXTURE_SIZE']))
                    
                    # Save as PNG
                    texture_file.parent.mkdir(exist_ok=True)
                    image.save(texture_file)
                    
                    return {
                        'name': fits_file.stem,
                        'url': f'/static/images/{texture_file.name}',
                        'type': 'fits_processed',
                        'source_file': str(fits_file),
                        'size': self.data_config['TEXTURE_SIZE'],
                        'header_info': dict(header) if header else {}
                    }
                
        except Exception as e:
            logger.error(f"Error processing FITS file {fits_file}: {e}")
            return None
    
    def _get_sample_textures(self) -> List[Dict]:
        """Get sample texture information for testing"""
        return [
            {
                'name': 'sample_composite',
                'url': '/static/images/sample_texture.png',
                'type': 'sample',
                'size': 512
            }
        ]
    
    def _cache_stars(self, cache_key: str, stars: List[Dict]):
        """Cache star data to disk and memory"""
        try:
            cache_file = self.cache_dir / 'stars' / f'{cache_key}.json'
            with open(cache_file, 'w') as f:
                json.dump(stars, f)
            
            self._star_cache[cache_key] = stars
            self._update_memory_usage()
            
        except Exception as e:
            logger.warning(f"Failed to cache stars: {e}")
    
    def _is_cache_valid(self, cache_file: Path) -> bool:
        """Check if cache file is still valid"""
        if not cache_file.exists():
            return False
        
        # Check age
        age = time.time() - cache_file.stat().st_mtime
        return age < self.data_config['FITS_CACHE_EXPIRY']
    
    def _update_memory_usage(self):
        """Update memory usage tracking"""
        import sys
        total_size = 0
        for cache in [self._star_cache, self._texture_cache]:
            total_size += sys.getsizeof(cache)
            for value in cache.values():
                total_size += sys.getsizeof(value)
        
        self._memory_usage = total_size
        
        # Cleanup if needed
        current_time = time.time()
        if current_time - self._last_cleanup > 300:  # 5 minutes
            self._cleanup_cache()
            self._last_cleanup = current_time
    
    def _cleanup_cache(self):
        """Clean up old cache entries"""
        # Remove old entries from memory cache
        if len(self._star_cache) > 10:
            # Keep only the 5 most recent entries
            keys = list(self._star_cache.keys())
            for key in keys[:-5]:
                del self._star_cache[key]
        
        logger.debug("Cache cleanup completed")
    
    def get_cache_size(self) -> int:
        """Get current cache size in bytes"""
        return self._memory_usage
    
    def get_memory_usage(self) -> Dict:
        """Get detailed memory usage information"""
        return {
            'total_bytes': self._memory_usage,
            'star_cache_entries': len(self._star_cache),
            'texture_cache_entries': len(self._texture_cache)
        }
    
    def get_timestamp(self) -> float:
        """Get current timestamp"""
        return time.time()
    
    def clear_cache(self):
        """Clear all caches"""
        self._star_cache.clear()
        self._texture_cache.clear()
        self._memory_usage = 0
        logger.info("All caches cleared")