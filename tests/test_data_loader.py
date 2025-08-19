"""
Tests for the data loader
"""

import pytest
import sys
import os
import tempfile
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_loader import DataLoader

class TestDataLoader:
    
    def setup_method(self):
        """Set up test fixtures"""
        # Create temporary directories for testing
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        
        # Mock config
        import config
        self.original_cache_dir = config.CACHE_DIR
        config.CACHE_DIR = self.temp_path / 'cache'
        
        self.data_loader = DataLoader()
    
    def teardown_method(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
        # Restore original config
        import config
        config.CACHE_DIR = self.original_cache_dir
    
    def test_initialization(self):
        """Test data loader initialization"""
        assert self.data_loader is not None
        assert self.data_loader.cache_dir.exists()
    
    def test_get_sample_stars(self):
        """Test sample star generation"""
        count = 100
        stars = self.data_loader.get_sample_stars(count)
        
        assert len(stars) == count
        
        # Check star structure
        star = stars[0]
        assert 'id' in star
        assert 'ra' in star
        assert 'dec' in star
        assert 'distance' in star
        assert 'position' in star
        assert 'magnitude' in star
        assert 'color' in star
        assert 'spectral_type' in star
        
        # Check position is 3D
        assert len(star['position']) == 3
        
        # Check color is RGB
        assert len(star['color']) == 3
        assert all(0 <= c <= 1 for c in star['color'])
        
        # Check magnitude is reasonable
        assert 4 <= star['magnitude'] <= 15
    
    def test_star_data_consistency(self):
        """Test that star data is consistent between calls"""
        count = 50
        stars1 = self.data_loader.get_sample_stars(count)
        stars2 = self.data_loader.get_sample_stars(count)
        
        # Should be identical (same random seed)
        assert len(stars1) == len(stars2)
        assert stars1[0]['ra'] == stars2[0]['ra']
        assert stars1[0]['dec'] == stars2[0]['dec']
    
    def test_get_star_data_caching(self):
        """Test star data caching"""
        count = 100
        
        # First call should generate data
        stars1 = self.data_loader.get_star_data(count)
        assert len(stars1) == count
        
        # Second call should use cache
        stars2 = self.data_loader.get_star_data(count)
        assert stars1 == stars2
    
    def test_color_temperature_conversion(self):
        """Test color temperature to RGB conversion"""
        # Test different temperatures
        temps = [3000, 5000, 8000, 15000]
        
        for temp in temps:
            r, g, b = self.data_loader._temp_to_rgb(temp)
            
            # Check RGB values are valid
            assert 0 <= r <= 1
            assert 0 <= g <= 1
            assert 0 <= b <= 1
        
        # Hotter stars should be bluer (higher B component)
        r1, g1, b1 = self.data_loader._temp_to_rgb(3000)  # Cool star
        r2, g2, b2 = self.data_loader._temp_to_rgb(15000) # Hot star
        
        # Hot star should have relatively more blue
        assert b2 > b1
    
    def test_get_texture_info(self):
        """Test texture information retrieval"""
        textures = self.data_loader.get_texture_info()
        
        assert isinstance(textures, list)
        
        # Should have at least sample textures
        if len(textures) > 0:
            texture = textures[0]
            assert 'name' in texture
            assert 'url' in texture
            assert 'type' in texture
    
    def test_cache_management(self):
        """Test cache size and memory management"""
        # Generate some data to cache
        self.data_loader.get_star_data(1000)
        self.data_loader.get_star_data(2000)
        
        # Check cache size tracking
        cache_size = self.data_loader.get_cache_size()
        assert cache_size > 0
        
        # Check memory usage info
        memory_info = self.data_loader.get_memory_usage()
        assert 'total_bytes' in memory_info
        assert 'star_cache_entries' in memory_info
        assert 'texture_cache_entries' in memory_info
        
        # Clear cache
        self.data_loader.clear_cache()
        assert self.data_loader.get_cache_size() == 0
    
    def test_cache_file_validation(self):
        """Test cache file validation"""
        # Create a test cache file
        cache_file = self.data_loader.cache_dir / 'test_cache.json'
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        
        test_data = {'test': 'data'}
        with open(cache_file, 'w') as f:
            json.dump(test_data, f)
        
        # Fresh file should be valid
        assert self.data_loader._is_cache_valid(cache_file)
        
        # Modify file time to make it old
        old_time = cache_file.stat().st_mtime - 100000
        os.utime(cache_file, (old_time, old_time))
        
        # Old file should be invalid
        assert not self.data_loader._is_cache_valid(cache_file)
    
    def test_star_data_bounds(self):
        """Test that star data is within expected bounds"""
        stars = self.data_loader.get_sample_stars(100)
        
        for star in stars:
            # RA should be around Cygnus region
            assert 280 <= star['ra'] <= 340
            
            # Dec should be around Cygnus region  
            assert 25 <= star['dec'] <= 55
            
            # Distance should be positive
            assert star['distance'] > 0
            
            # Position coordinates should be reasonable
            assert all(abs(pos) < 10000 for pos in star['position'])
    
    def test_error_handling(self):
        """Test error handling in data loading"""
        # Test with invalid star count
        stars = self.data_loader.get_star_data(-1)
        assert isinstance(stars, list)  # Should return empty or fallback
        
        # Test texture loading with missing files
        textures = self.data_loader.get_texture_info()
        assert isinstance(textures, list)  # Should return fallback
    
    def test_timestamp_function(self):
        """Test timestamp functionality"""
        timestamp = self.data_loader.get_timestamp()
        assert isinstance(timestamp, float)
        assert timestamp > 0
    
    def test_fits_file_detection(self):
        """Test FITS file detection"""
        # Should return False for non-existent path
        assert not self.data_loader._has_fits_files()
        
        # Create fake FITS file
        fits_dir = self.temp_path / 'fits'
        fits_dir.mkdir(exist_ok=True)
        (fits_dir / 'test.fits').touch()
        
        # Update path and test
        self.data_loader.loop_path = fits_dir
        assert self.data_loader._has_fits_files()
    
    def test_xpsd_file_detection(self):
        """Test XPSD file detection"""
        # Should return False for non-existent path
        assert not self.data_loader._has_xpsd_files()
        
        # Create fake XPSD file
        xpsd_dir = self.temp_path / 'xpsd'
        xpsd_dir.mkdir(exist_ok=True)
        (xpsd_dir / 'test.xpsd').touch()
        
        # Update path and test
        self.data_loader.gaia_path = xpsd_dir
        assert self.data_loader._has_xpsd_files()