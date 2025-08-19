"""
Cygnus Loop 3D Simulation - Flask Application
Interactive 3D web-based simulation of the Cygnus Loop supernova remnant
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
import os
import json
import logging
from pathlib import Path

# Import our modules
from config import FLASK_CONFIG, SIMULATION_CONFIG, DATA_CONFIG, ERROR_CONFIG
from models.expansion import CygnusLoopExpansion
from models.data_loader import DataLoader

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.update(FLASK_CONFIG)

# Initialize core components
try:
    expansion_model = CygnusLoopExpansion()
    data_loader = DataLoader()
    logger.info("Core components initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize core components: {e}")
    if not ERROR_CONFIG['ENABLE_FALLBACKS']:
        raise

@app.route('/')
def index():
    """Main simulation interface"""
    try:
        return render_template('index.html', 
                             simulation_config=SIMULATION_CONFIG,
                             data_config=DATA_CONFIG)
    except Exception as e:
        logger.error(f"Error rendering index page: {e}")
        return f"Error loading simulation: {e}", 500

@app.route('/api/stars')
def api_stars():
    """Get star catalog data for 3D rendering"""
    try:
        star_count = request.args.get('count', SIMULATION_CONFIG['DEFAULT_STAR_COUNT'], type=int)
        star_count = max(SIMULATION_CONFIG['MIN_STAR_COUNT'], 
                        min(star_count, SIMULATION_CONFIG['MAX_STAR_COUNT']))
        
        # Get star data from data loader
        stars = data_loader.get_star_data(star_count)
        
        return jsonify({
            'success': True,
            'star_count': len(stars),
            'stars': stars
        })
    except Exception as e:
        logger.error(f"Error getting star data: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'fallback_data': data_loader.get_sample_stars(1000) if ERROR_CONFIG['ENABLE_FALLBACKS'] else []
        })

@app.route('/api/loop-state/<path:time>')
def api_loop_state(time):
    """Get Loop geometry at specified time (years from present)"""
    try:
        # Convert time to float
        time = float(time)
        
        # Clamp time to valid range
        time = max(SIMULATION_CONFIG['TIME_MIN'], 
                  min(time, SIMULATION_CONFIG['TIME_MAX']))
        
        # Calculate loop state
        loop_state = expansion_model.calculate_state(time)
        
        return jsonify({
            'success': True,
            'time': time,
            'state': loop_state
        })
    except Exception as e:
        logger.error(f"Error calculating loop state for time {time}: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'fallback_state': expansion_model.get_current_state() if ERROR_CONFIG['ENABLE_FALLBACKS'] else None
        })

@app.route('/api/expansion-params', methods=['GET', 'POST'])
def api_expansion_params():
    """Get or update expansion model parameters"""
    try:
        if request.method == 'GET':
            params = expansion_model.get_parameters()
            return jsonify({
                'success': True,
                'parameters': params
            })
        
        elif request.method == 'POST':
            try:
                new_params = request.get_json()
            except Exception as json_error:
                return jsonify({'success': False, 'error': f'Invalid JSON: {str(json_error)}'}), 400
            
            if not new_params:
                return jsonify({'success': False, 'error': 'No parameters provided'}), 400
            
            updated_params = expansion_model.update_parameters(new_params)
            return jsonify({
                'success': True,
                'parameters': updated_params
            })
            
    except Exception as e:
        logger.error(f"Error handling expansion parameters: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/texture-data')
def api_texture_data():
    """Get processed mosaic texture information"""
    try:
        texture_info = data_loader.get_texture_info()
        
        return jsonify({
            'success': True,
            'textures': texture_info
        })
    except Exception as e:
        logger.error(f"Error getting texture data: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'fallback_textures': [] if not ERROR_CONFIG['ENABLE_FALLBACKS'] else [
                {'name': 'sample', 'url': '/static/images/sample_texture.png', 'type': 'composite'}
            ]
        })

@app.route('/api/performance-stats')
def api_performance_stats():
    """Get current performance statistics"""
    try:
        stats = {
            'timestamp': data_loader.get_timestamp(),
            'cache_size': data_loader.get_cache_size(),
            'memory_usage': data_loader.get_memory_usage(),
            'active_textures': len(data_loader.get_texture_info())
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        logger.error(f"Error getting performance stats: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/static/images/<path:filename>')
def serve_images(filename):
    """Serve processed image files"""
    try:
        from config import IMAGES_DIR
        return send_from_directory(IMAGES_DIR, filename)
    except Exception as e:
        logger.error(f"Error serving image {filename}: {e}")
        return "Image not found", 404

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    # Create necessary directories
    from config import CACHE_DIR, IMAGES_DIR
    CACHE_DIR.mkdir(exist_ok=True)
    IMAGES_DIR.mkdir(exist_ok=True)
    
    # Log startup information
    logger.info(f"Starting Cygnus Loop Simulation server...")
    logger.info(f"Host: {FLASK_CONFIG['HOST']}")
    logger.info(f"Port: {FLASK_CONFIG['PORT']}")
    logger.info(f"Debug: {FLASK_CONFIG['DEBUG']}")
    
    # Start the Flask development server
    app.run(
        host=FLASK_CONFIG['HOST'],
        port=FLASK_CONFIG['PORT'],
        debug=FLASK_CONFIG['DEBUG'],
        threaded=FLASK_CONFIG['THREADED']
    )