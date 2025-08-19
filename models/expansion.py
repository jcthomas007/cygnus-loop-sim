"""
Cygnus Loop Expansion Model
Physics-based simulation of supernova remnant expansion over time
"""

import numpy as np
import math
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class CygnusLoopExpansion:
    """
    Models the expansion of the Cygnus Loop supernova remnant
    Supports both simple linear and advanced hydrodynamical models
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize expansion model with configuration"""
        from config import SIMULATION_CONFIG
        self.config = config or SIMULATION_CONFIG
        
        # Physical constants
        self.c = 299792458  # Speed of light (m/s)
        self.ly_to_m = 9.461e15  # Light years to meters
        self.year_to_s = 31557600  # Year to seconds
        
        # Current observed parameters
        self.current_radius = self.config['CURRENT_RADIUS']  # light years
        self.expansion_velocity = self.config['EXPANSION_VELOCITY']  # km/s
        self.distance_to_earth = self.config['DISTANCE_TO_EARTH']  # light years
        
        # Estimated age at present (derived from radius and velocity)
        self.current_age = self._calculate_current_age()
        
        # Model parameters (can be updated)
        self.model_params = {
            'expansion_velocity': self.expansion_velocity,
            'current_radius': self.current_radius,
            'shell_thickness': 2.0,  # light years
            'density_profile': 'gaussian',
            'temperature': 1e6,  # Kelvin
            'model_type': 'linear'  # linear, sedov_taylor, or custom
        }
        
        logger.info(f"Initialized expansion model: age={self.current_age:.0f} years, radius={self.current_radius} ly")
    
    def _calculate_current_age(self) -> float:
        """Calculate current age based on radius and expansion velocity"""
        # Convert velocity from km/s to ly/year
        v_ly_per_year = (self.expansion_velocity * 1000) / (self.ly_to_m / self.year_to_s)
        return self.current_radius / v_ly_per_year
    
    def calculate_state(self, time_years: float) -> Dict:
        """
        Calculate Loop state at specified time (years from present)
        
        Args:
            time_years: Time in years relative to present (negative = past, positive = future)
            
        Returns:
            Dictionary containing loop state parameters
        """
        try:
            # Calculate age at specified time
            age_at_time = self.current_age + time_years
            
            if age_at_time <= 0:
                # Before supernova explosion
                return self._get_pre_explosion_state(time_years)
            
            # Calculate expansion based on model type
            if self.model_params['model_type'] == 'linear':
                state = self._calculate_linear_expansion(age_at_time, time_years)
            elif self.model_params['model_type'] == 'sedov_taylor':
                state = self._calculate_sedov_taylor_expansion(age_at_time, time_years)
            else:
                state = self._calculate_custom_expansion(age_at_time, time_years)
            
            # Add common parameters
            state.update({
                'time_years': time_years,
                'age_years': age_at_time,
                'distance_to_earth': self.distance_to_earth,
                'angular_size': self._calculate_angular_size(state['radius']),
                'model_type': self.model_params['model_type']
            })
            
            return state
            
        except Exception as e:
            logger.error(f"Error calculating state for time {time_years}: {e}")
            return self.get_current_state()
    
    def _calculate_linear_expansion(self, age: float, time_years: float) -> Dict:
        """Calculate expansion using simple linear model"""
        # Linear expansion: R(t) = v * t
        v_ly_per_year = (self.expansion_velocity * 1000) / (self.ly_to_m / self.year_to_s)
        radius = v_ly_per_year * age
        
        # Shell thickness grows with time but more slowly
        thickness = self.model_params['shell_thickness'] * (1 + age / self.current_age * 0.5)
        
        return {
            'radius': radius,
            'velocity': self.expansion_velocity,
            'shell_thickness': thickness,
            'density': self._calculate_density(radius, age),
            'temperature': self.model_params['temperature'],
            'opacity': self._calculate_opacity(radius, age),
            'color_temperature': self._calculate_color_temperature(age)
        }
    
    def _calculate_sedov_taylor_expansion(self, age: float, time_years: float) -> Dict:
        """Calculate expansion using Sedov-Taylor blast wave solution"""
        # Sedov-Taylor: R(t) = ¾ * (E*t²/Á)^(1/5)
        # For our purposes, we'll use a modified form that matches current observations
        
        # Scale to match current radius at current age
        scale_factor = self.current_radius / (self.current_age ** 0.4)
        radius = scale_factor * (age ** 0.4)
        
        # Velocity decreases with time: v  R/t
        velocity = self.expansion_velocity * (age / self.current_age) ** (-0.6)
        
        # Shell thickness increases more gradually
        thickness = self.model_params['shell_thickness'] * (age / self.current_age) ** 0.2
        
        return {
            'radius': radius,
            'velocity': velocity,
            'shell_thickness': thickness,
            'density': self._calculate_density(radius, age),
            'temperature': self.model_params['temperature'] * (age / self.current_age) ** (-0.4),
            'opacity': self._calculate_opacity(radius, age),
            'color_temperature': self._calculate_color_temperature(age)
        }
    
    def _calculate_custom_expansion(self, age: float, time_years: float) -> Dict:
        """Calculate expansion using custom model (placeholder for future enhancements)"""
        # For now, use linear model with some modifications
        return self._calculate_linear_expansion(age, time_years)
    
    def _get_pre_explosion_state(self, time_years: float) -> Dict:
        """Get state before supernova explosion"""
        return {
            'radius': 0.0,
            'velocity': 0.0,
            'shell_thickness': 0.0,
            'density': 0.0,
            'temperature': 0.0,
            'opacity': 0.0,
            'color_temperature': 0.0,
            'time_years': time_years,
            'age_years': 0.0,
            'distance_to_earth': self.distance_to_earth,
            'angular_size': 0.0,
            'model_type': self.model_params['model_type'],
            'pre_explosion': True
        }
    
    def _calculate_density(self, radius: float, age: float) -> float:
        """Calculate density based on radius and age"""
        # Density decreases as radius cubed (mass conservation)
        current_density = 1.0  # Normalized
        density_ratio = (self.current_radius / radius) ** 3
        return current_density * density_ratio
    
    def _calculate_opacity(self, radius: float, age: float) -> float:
        """Calculate opacity for rendering"""
        # Opacity decreases with expansion but stabilizes
        base_opacity = 0.7
        expansion_factor = radius / self.current_radius
        opacity = base_opacity / (1 + expansion_factor * 0.3)
        return max(0.1, min(1.0, opacity))
    
    def _calculate_color_temperature(self, age: float) -> float:
        """Calculate color temperature for rendering"""
        # Color temperature changes with age (cooling)
        base_temp = 8000  # Kelvin (bluish)
        cooling_factor = age / self.current_age
        color_temp = base_temp * (1 - cooling_factor * 0.3)
        return max(3000, color_temp)  # Don't go below red
    
    def _calculate_angular_size(self, radius: float) -> float:
        """Calculate angular size in degrees"""
        # Angular size = 2 * arctan(radius / distance)
        angular_size_rad = 2 * math.atan(radius / self.distance_to_earth)
        return math.degrees(angular_size_rad)
    
    def get_current_state(self) -> Dict:
        """Get current state (present day)"""
        return self.calculate_state(0.0)
    
    def get_parameters(self) -> Dict:
        """Get current model parameters"""
        return {
            **self.model_params,
            'current_age': self.current_age,
            'distance_to_earth': self.distance_to_earth
        }
    
    def update_parameters(self, new_params: Dict) -> Dict:
        """Update model parameters"""
        valid_params = {
            'expansion_velocity', 'current_radius', 'shell_thickness',
            'density_profile', 'temperature', 'model_type'
        }
        
        updated = {}
        for key, value in new_params.items():
            if key in valid_params:
                self.model_params[key] = value
                updated[key] = value
                logger.info(f"Updated parameter {key} = {value}")
        
        # Recalculate derived parameters if radius or velocity changed
        if 'expansion_velocity' in updated:
            self.expansion_velocity = updated['expansion_velocity']
        if 'current_radius' in updated:
            self.current_radius = updated['current_radius']
        
        if 'expansion_velocity' in updated or 'current_radius' in updated:
            self.current_age = self._calculate_current_age()
            updated['current_age'] = self.current_age
        
        return updated
    
    def get_time_series(self, time_points: List[float]) -> List[Dict]:
        """Get states for multiple time points"""
        return [self.calculate_state(t) for t in time_points]
    
    def validate_time(self, time_years: float) -> bool:
        """Validate if time is within reasonable bounds"""
        return self.config['TIME_MIN'] <= time_years <= self.config['TIME_MAX']