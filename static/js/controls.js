/**
 * Cygnus Loop Simulation - Control System
 * Handles time navigation, camera controls, and performance settings
 */

class SimulationControls {
    constructor(simulation) {
        this.simulation = simulation;
        this.isPlaying = false;
        this.currentTime = 0; // years from present
        this.playbackSpeed = 1.0;
        this.autoRotate = false;
        
        // Time control state
        this.timeStep = 10; // years per frame when playing
        this.maxTime = 5000;
        this.minTime = -8000;
        
        // Performance settings
        this.starCount = 5000;
        this.quality = 'medium';
        
        // Initialize controls
        this.initializeControls();
        this.bindEvents();
        
        console.log('SimulationControls initialized');
    }
    
    initializeControls() {
        // Get DOM elements
        this.elements = {
            // Time controls
            playPauseBtn: document.getElementById('btn-play-pause'),
            rewindBtn: document.getElementById('btn-rewind'),
            backwardBtn: document.getElementById('btn-backward'),
            forwardBtn: document.getElementById('btn-forward'),
            fastForwardBtn: document.getElementById('btn-fast-forward'),
            timeSlider: document.getElementById('time-slider'),
            speedSlider: document.getElementById('speed-slider'),
            timeDisplay: document.getElementById('time-display'),
            speedDisplay: document.getElementById('speed-display'),
            
            // Camera controls
            earthBtn: document.getElementById('btn-earth'),
            closeupBtn: document.getElementById('btn-closeup'),
            insideBtn: document.getElementById('btn-inside'),
            overviewBtn: document.getElementById('btn-overview'),
            resetCameraBtn: document.getElementById('btn-reset-camera'),
            autoRotateBtn: document.getElementById('btn-auto-rotate'),
            
            // Info displays
            loopAge: document.getElementById('loop-age'),
            loopRadius: document.getElementById('loop-radius'),
            loopAngular: document.getElementById('loop-angular'),
            loopVelocity: document.getElementById('loop-velocity'),
            cameraDistance: document.getElementById('camera-distance'),
            cameraPosition: document.getElementById('camera-position'),
            
            // Performance controls
            qualityLow: document.getElementById('btn-quality-low'),
            qualityMedium: document.getElementById('btn-quality-medium'),
            qualityHigh: document.getElementById('btn-quality-high'),
            starCountSlider: document.getElementById('star-count-slider'),
            starCountValue: document.getElementById('star-count-value'),
            starCountDisplay: document.getElementById('star-count-display'),
            fpsDisplay: document.getElementById('fps-display')
        };
        
        // Set initial values
        this.updateTimeDisplay();
        this.updateSpeedDisplay();
        this.updateStarCountDisplay();
    }
    
    bindEvents() {
        // Time control events
        this.elements.playPauseBtn.addEventListener('click', () => this.togglePlayPause());
        this.elements.rewindBtn.addEventListener('click', () => this.rewind());
        this.elements.backwardBtn.addEventListener('click', () => this.stepBackward());
        this.elements.forwardBtn.addEventListener('click', () => this.stepForward());
        this.elements.fastForwardBtn.addEventListener('click', () => this.fastForward());
        
        this.elements.timeSlider.addEventListener('input', (e) => this.setTime(parseFloat(e.target.value)));
        this.elements.speedSlider.addEventListener('input', (e) => this.setSpeed(parseFloat(e.target.value)));
        
        // Camera control events
        this.elements.earthBtn.addEventListener('click', () => this.setCameraPosition('earth'));
        this.elements.closeupBtn.addEventListener('click', () => this.setCameraPosition('closeup'));
        this.elements.insideBtn.addEventListener('click', () => this.setCameraPosition('inside'));
        this.elements.overviewBtn.addEventListener('click', () => this.setCameraPosition('overview'));
        this.elements.resetCameraBtn.addEventListener('click', () => this.resetCamera());
        this.elements.autoRotateBtn.addEventListener('click', () => this.toggleAutoRotate());
        
        // Performance control events
        this.elements.qualityLow.addEventListener('click', () => this.setQuality('low'));
        this.elements.qualityMedium.addEventListener('click', () => this.setQuality('medium'));
        this.elements.qualityHigh.addEventListener('click', () => this.setQuality('high'));
        this.elements.starCountSlider.addEventListener('input', (e) => this.setStarCount(parseInt(e.target.value)));
        
        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboard(e));
    }
    
    // Time Control Methods
    togglePlayPause() {
        this.isPlaying = !this.isPlaying;
        this.elements.playPauseBtn.textContent = this.isPlaying ? 'ø' : '¶';
        
        if (this.isPlaying) {
            this.startAnimation();
        } else {
            this.stopAnimation();
        }
    }
    
    startAnimation() {
        if (this.animationFrame) {
            cancelAnimationFrame(this.animationFrame);
        }
        this.animate();
    }
    
    stopAnimation() {
        if (this.animationFrame) {
            cancelAnimationFrame(this.animationFrame);
            this.animationFrame = null;
        }
    }
    
    animate() {
        if (this.isPlaying) {
            // Update time
            const deltaTime = this.timeStep * this.playbackSpeed;
            this.currentTime += deltaTime;
            
            // Clamp to valid range
            if (this.currentTime > this.maxTime) {
                this.currentTime = this.maxTime;
                this.pause();
            } else if (this.currentTime < this.minTime) {
                this.currentTime = this.minTime;
                this.pause();
            }
            
            // Update simulation
            this.updateSimulation();
            this.updateTimeDisplay();
            
            this.animationFrame = requestAnimationFrame(() => this.animate());
        }
    }
    
    pause() {
        this.isPlaying = false;
        this.elements.playPauseBtn.textContent = '¶';
        this.stopAnimation();
    }
    
    rewind() {
        this.setSpeed(-Math.abs(this.playbackSpeed));
        if (!this.isPlaying) this.togglePlayPause();
    }
    
    fastForward() {
        this.setSpeed(Math.abs(this.playbackSpeed) * 2);
        if (!this.isPlaying) this.togglePlayPause();
    }
    
    stepBackward() {
        this.pause();
        this.setTime(this.currentTime - this.timeStep);
    }
    
    stepForward() {
        this.pause();
        this.setTime(this.currentTime + this.timeStep);
    }
    
    setTime(time) {
        this.currentTime = Math.max(this.minTime, Math.min(this.maxTime, time));
        this.elements.timeSlider.value = this.currentTime;
        this.updateSimulation();
        this.updateTimeDisplay();
    }
    
    setSpeed(speed) {
        this.playbackSpeed = Math.max(0.1, Math.min(10, speed));
        this.elements.speedSlider.value = this.playbackSpeed;
        this.updateSpeedDisplay();
    }
    
    updateTimeDisplay() {
        const absTime = Math.abs(this.currentTime);
        const timeStr = this.currentTime < 0 ? 
            `-${absTime.toFixed(0)} years ago` : 
            this.currentTime === 0 ? 'Present' :
            `+${absTime.toFixed(0)} years`;
        
        this.elements.timeDisplay.textContent = timeStr;
        this.elements.timeSlider.value = this.currentTime;
    }
    
    updateSpeedDisplay() {
        this.elements.speedDisplay.textContent = `${this.playbackSpeed.toFixed(1)}x`;
    }
    
    // Camera Control Methods
    setCameraPosition(position) {
        if (this.simulation && this.simulation.setCameraPosition) {
            this.simulation.setCameraPosition(position);
        }
        
        // Update button states
        document.querySelectorAll('#camera-controls button').forEach(btn => {
            btn.classList.remove('active');
        });
        document.getElementById(`btn-${position}`).classList.add('active');
    }
    
    resetCamera() {
        if (this.simulation && this.simulation.resetCamera) {
            this.simulation.resetCamera();
        }
    }
    
    toggleAutoRotate() {
        this.autoRotate = !this.autoRotate;
        this.elements.autoRotateBtn.classList.toggle('active', this.autoRotate);
        
        if (this.simulation && this.simulation.setAutoRotate) {
            this.simulation.setAutoRotate(this.autoRotate);
        }
    }
    
    // Performance Control Methods
    setQuality(quality) {
        this.quality = quality;
        
        // Update button states
        document.querySelectorAll('#performance-panel .control-group button').forEach(btn => {
            btn.classList.remove('active');
        });
        document.getElementById(`btn-quality-${quality}`).classList.add('active');
        
        if (this.simulation && this.simulation.setQuality) {
            this.simulation.setQuality(quality);
        }
    }
    
    setStarCount(count) {
        this.starCount = count;
        this.updateStarCountDisplay();
        
        if (this.simulation && this.simulation.setStarCount) {
            this.simulation.setStarCount(count);
        }
    }
    
    updateStarCountDisplay() {
        this.elements.starCountValue.textContent = this.starCount.toLocaleString();
        this.elements.starCountDisplay.textContent = this.starCount.toLocaleString();
        this.elements.starCountSlider.value = this.starCount;
    }
    
    // Update simulation state
    updateSimulation() {
        if (this.simulation && this.simulation.updateTime) {
            this.simulation.updateTime(this.currentTime);
        }
    }
    
    // Update info displays
    updateInfo(loopState, cameraInfo) {
        if (loopState) {
            this.elements.loopAge.textContent = `${Math.round(loopState.age_years)} years`;
            this.elements.loopRadius.textContent = `${loopState.radius.toFixed(1)} ly`;
            this.elements.loopAngular.textContent = `${loopState.angular_size.toFixed(2)}°`;
            this.elements.loopVelocity.textContent = `${Math.round(loopState.velocity)} km/s`;
        }
        
        if (cameraInfo) {
            this.elements.cameraDistance.textContent = `${cameraInfo.distance.toFixed(0)} ly`;
            this.elements.cameraPosition.textContent = `${cameraInfo.ra.toFixed(1)}°, ${cameraInfo.dec.toFixed(1)}°`;
        }
    }
    
    // Update FPS display
    updateFPS(fps) {
        this.elements.fpsDisplay.textContent = Math.round(fps);
        
        // Color code FPS display
        if (fps > 50) {
            this.elements.fpsDisplay.style.color = '#4CAF50'; // Green
        } else if (fps > 30) {
            this.elements.fpsDisplay.style.color = '#FFC107'; // Yellow
        } else {
            this.elements.fpsDisplay.style.color = '#F44336'; // Red
        }
    }
    
    // Keyboard shortcuts
    handleKeyboard(event) {
        if (event.target.tagName === 'INPUT') return; // Don't interfere with inputs
        
        switch (event.code) {
            case 'Space':
                event.preventDefault();
                this.togglePlayPause();
                break;
            case 'ArrowLeft':
                event.preventDefault();
                this.stepBackward();
                break;
            case 'ArrowRight':
                event.preventDefault();
                this.stepForward();
                break;
            case 'KeyR':
                if (event.ctrlKey || event.metaKey) return;
                event.preventDefault();
                this.resetCamera();
                break;
            case 'KeyA':
                if (event.ctrlKey || event.metaKey) return;
                event.preventDefault();
                this.toggleAutoRotate();
                break;
            case 'Digit1':
                event.preventDefault();
                this.setCameraPosition('earth');
                break;
            case 'Digit2':
                event.preventDefault();
                this.setCameraPosition('closeup');
                break;
            case 'Digit3':
                event.preventDefault();
                this.setCameraPosition('inside');
                break;
            case 'Digit4':
                event.preventDefault();
                this.setCameraPosition('overview');
                break;
        }
    }
    
    // Public API for simulation
    getCurrentTime() {
        return this.currentTime;
    }
    
    getStarCount() {
        return this.starCount;
    }
    
    getQuality() {
        return this.quality;
    }
    
    isAutoRotating() {
        return this.autoRotate;
    }
    
    // Error handling
    showError(message) {
        const errorContainer = document.getElementById('error-container');
        errorContainer.innerHTML = `
            <div class="error-message">
                <strong>Error</strong><br>
                ${message}
            </div>
        `;
        errorContainer.style.display = 'block';
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            errorContainer.style.display = 'none';
        }, 5000);
    }
}