"""
Tests for the expansion model
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.expansion import CygnusLoopExpansion

class TestCygnusLoopExpansion:
    
    def setup_method(self):
        """Set up test fixtures"""
        self.expansion = CygnusLoopExpansion()
    
    def test_initialization(self):
        """Test model initialization"""
        assert self.expansion.current_radius == 35
        assert self.expansion.expansion_velocity == 100
        assert self.expansion.distance_to_earth == 2600
        assert self.expansion.current_age > 0
    
    def test_current_state(self):
        """Test getting current state"""
        state = self.expansion.get_current_state()
        
        assert state is not None
        assert 'radius' in state
        assert 'velocity' in state
        assert 'age_years' in state
        assert 'time_years' in state
        assert state['time_years'] == 0
        assert state['radius'] > 0
    
    def test_future_expansion(self):
        """Test future expansion calculation"""
        future_time = 1000  # 1000 years in future
        state = self.expansion.calculate_state(future_time)
        
        assert state is not None
        assert state['time_years'] == future_time
        assert state['radius'] > self.expansion.current_radius
        assert state['age_years'] > self.expansion.current_age
    
    def test_past_expansion(self):
        """Test past expansion calculation"""
        past_time = -1000  # 1000 years ago
        state = self.expansion.calculate_state(past_time)
        
        assert state is not None
        assert state['time_years'] == past_time
        assert state['radius'] < self.expansion.current_radius
        assert state['age_years'] < self.expansion.current_age
    
    def test_pre_explosion_state(self):
        """Test state before supernova explosion"""
        very_old_time = -20000  # Way before explosion
        state = self.expansion.calculate_state(very_old_time)
        
        assert state is not None
        if state.get('pre_explosion', False):
            assert state['radius'] == 0
            assert state['velocity'] == 0
    
    def test_linear_model(self):
        """Test linear expansion model"""
        # Set to linear model
        self.expansion.model_params['model_type'] = 'linear'
        
        # Test proportional expansion
        time1 = 1000
        time2 = 2000
        
        state1 = self.expansion.calculate_state(time1)
        state2 = self.expansion.calculate_state(time2)
        
        # In linear model, radius should scale with time
        radius_ratio = state2['radius'] / state1['radius']
        age_ratio = state2['age_years'] / state1['age_years']
        
        # Should be approximately proportional
        assert abs(radius_ratio - age_ratio) < 0.1
    
    def test_sedov_taylor_model(self):
        """Test Sedov-Taylor expansion model"""
        self.expansion.model_params['model_type'] = 'sedov_taylor'
        
        time1 = 1000
        time2 = 2000
        
        state1 = self.expansion.calculate_state(time1)
        state2 = self.expansion.calculate_state(time2)
        
        # In Sedov-Taylor, expansion should slow down over time
        assert state2['velocity'] < state1['velocity']
        assert state2['radius'] > state1['radius']
    
    def test_angular_size_calculation(self):
        """Test angular size calculation"""
        state = self.expansion.get_current_state()
        
        assert 'angular_size' in state
        assert state['angular_size'] > 0
        assert state['angular_size'] < 10  # Should be reasonable for Cygnus Loop
    
    def test_parameter_updates(self):
        """Test updating model parameters"""
        original_velocity = self.expansion.expansion_velocity
        original_age = self.expansion.current_age
        
        # Update velocity
        new_params = {'expansion_velocity': 150}
        updated = self.expansion.update_parameters(new_params)
        
        assert 'expansion_velocity' in updated
        assert updated['expansion_velocity'] == 150
        assert self.expansion.expansion_velocity == 150
        
        # Age should be recalculated when velocity changes
        if 'current_age' in updated:
            assert updated['current_age'] != original_age
    
    def test_time_validation(self):
        """Test time validation"""
        assert self.expansion.validate_time(0)
        assert self.expansion.validate_time(-5000)
        assert self.expansion.validate_time(3000)
        assert not self.expansion.validate_time(-10000)  # Too far in past
        assert not self.expansion.validate_time(10000)   # Too far in future
    
    def test_time_series(self):
        """Test getting multiple time points"""
        time_points = [-1000, 0, 1000, 2000]
        states = self.expansion.get_time_series(time_points)
        
        assert len(states) == len(time_points)
        
        # Check that radius increases with time
        for i in range(1, len(states)):
            if not states[i-1].get('pre_explosion', False):
                assert states[i]['radius'] >= states[i-1]['radius']
    
    def test_physical_constraints(self):
        """Test that physical constraints are satisfied"""
        state = self.expansion.get_current_state()
        
        # Radius should be positive
        assert state['radius'] >= 0
        
        # Velocity should be positive
        assert state['velocity'] >= 0
        
        # Temperature should be positive
        assert state['temperature'] > 0
        
        # Opacity should be between 0 and 1
        assert 0 <= state['opacity'] <= 1
        
        # Angular size should be positive
        assert state['angular_size'] >= 0