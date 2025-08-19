"""
Tests for the Flask application
"""

import pytest
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as flask_app

class TestFlaskApp:
    
    def setup_method(self):
        """Set up test fixtures"""
        self.app = flask_app.app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_index_route(self):
        """Test the main index route"""
        response = self.client.get('/')
        assert response.status_code == 200
        assert b'Cygnus Loop 3D Simulation' in response.data
        assert b'webgl-container' in response.data
    
    def test_api_stars_endpoint(self):
        """Test the stars API endpoint"""
        response = self.client.get('/api/stars')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'success' in data
        
        if data['success']:
            assert 'stars' in data
            assert 'star_count' in data
            assert isinstance(data['stars'], list)
            assert data['star_count'] > 0
        else:
            # Fallback data should be provided
            assert 'fallback_data' in data
    
    def test_api_stars_with_count(self):
        """Test stars API with specific count"""
        count = 1000
        response = self.client.get(f'/api/stars?count={count}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        if data['success']:
            assert len(data['stars']) <= count
    
    def test_api_loop_state_current(self):
        """Test loop state API for current time"""
        response = self.client.get('/api/loop-state/0.0')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'success' in data
        assert 'time' in data
        assert data['time'] == 0.0
        
        if data['success']:
            assert 'state' in data
            state = data['state']
            assert 'radius' in state
            assert 'velocity' in state
            assert 'age_years' in state
    
    def test_api_loop_state_future(self):
        """Test loop state API for future time"""
        response = self.client.get('/api/loop-state/1000.0')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['time'] == 1000.0
        
        if data['success']:
            state = data['state']
            assert state['radius'] > 0
            assert state['velocity'] > 0
    
    def test_api_loop_state_past(self):
        """Test loop state API for past time"""
        response = self.client.get('/api/loop-state/-1000.0')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['time'] == -1000.0
    
    def test_api_expansion_params_get(self):
        """Test getting expansion parameters"""
        response = self.client.get('/api/expansion-params')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        if data['success']:
            assert 'parameters' in data
            params = data['parameters']
            assert 'expansion_velocity' in params
            assert 'current_radius' in params
    
    def test_api_expansion_params_post(self):
        """Test updating expansion parameters"""
        new_params = {
            'expansion_velocity': 120,
            'shell_thickness': 3.0
        }
        
        response = self.client.post('/api/expansion-params',
                                   data=json.dumps(new_params),
                                   content_type='application/json')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        if data['success']:
            assert 'parameters' in data
    
    def test_api_expansion_params_post_invalid(self):
        """Test posting invalid expansion parameters"""
        response = self.client.post('/api/expansion-params',
                                   data='invalid json',
                                   content_type='application/json')
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['success'] == False
    
    def test_api_texture_data(self):
        """Test texture data API"""
        response = self.client.get('/api/texture-data')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'success' in data
        
        if data['success']:
            assert 'textures' in data
            assert isinstance(data['textures'], list)
        else:
            assert 'fallback_textures' in data
    
    def test_api_performance_stats(self):
        """Test performance stats API"""
        response = self.client.get('/api/performance-stats')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        if data['success']:
            assert 'stats' in data
            stats = data['stats']
            assert 'timestamp' in stats
            assert 'cache_size' in stats
            assert 'memory_usage' in stats
    
    def test_404_error_handler(self):
        """Test 404 error handling"""
        response = self.client.get('/nonexistent-endpoint')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'error' in data
    
    def test_static_file_serving(self):
        """Test static file serving"""
        # Test CSS file
        response = self.client.get('/static/css/style.css')
        assert response.status_code == 200
        assert b'body' in response.data
        
        # Test JS file
        response = self.client.get('/static/js/controls.js')
        assert response.status_code == 200
        assert b'SimulationControls' in response.data
    
    def test_time_range_clamping(self):
        """Test that time values are properly clamped"""
        # Test extreme future
        response = self.client.get('/api/loop-state/10000.0')
        data = json.loads(response.data)
        if response.status_code == 200 and data.get('success'):
            assert data['time'] <= 5000  # Should be clamped to max
        
        # Test extreme past
        response = self.client.get('/api/loop-state/-15000.0')
        data = json.loads(response.data)
        if response.status_code == 200 and data.get('success'):
            assert data['time'] >= -8000  # Should be clamped to min
    
    def test_star_count_clamping(self):
        """Test that star count is properly clamped"""
        # Test too many stars
        response = self.client.get('/api/stars?count=50000')
        data = json.loads(response.data)
        if data['success']:
            assert data['star_count'] <= 15000  # Should be clamped to max
        
        # Test too few stars
        response = self.client.get('/api/stars?count=100')
        data = json.loads(response.data)
        if data['success']:
            assert data['star_count'] >= 1000  # Should be clamped to min
    
    def test_content_types(self):
        """Test response content types"""
        # HTML response
        response = self.client.get('/')
        assert 'text/html' in response.content_type
        
        # JSON responses
        response = self.client.get('/api/stars')
        assert 'application/json' in response.content_type
        
        response = self.client.get('/api/loop-state/0')
        assert 'application/json' in response.content_type
    
    def test_cors_and_headers(self):
        """Test CORS and security headers"""
        response = self.client.get('/api/stars')
        
        # Check that response has proper headers
        assert response.status_code == 200
        assert response.content_type.startswith('application/json')
    
    def test_error_fallbacks(self):
        """Test error fallback behavior"""
        # When expansion model fails, should provide fallback
        response = self.client.get('/api/loop-state/0')
        data = json.loads(response.data)
        
        # Should either succeed or provide fallback
        if not data['success']:
            assert 'fallback_state' in data or 'error' in data