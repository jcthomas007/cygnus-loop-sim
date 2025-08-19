/**
 * Cygnus Loop 3D Simulation - Main Application
 * Three.js-based 3D visualization with physics simulation
 */

class CygnusLoopSimulation {
    constructor() {
        // Core Three.js components
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.controls = null;
        
        // Simulation objects
        this.loopMesh = null;
        this.starField = null;
        this.starGeometry = null;
        this.starMaterial = null;
        
        // State
        this.currentTime = 0;
        this.loopState = null;
        this.starData = [];
        this.isInitialized = false;
        
        // Performance tracking
        this.frameCount = 0;
        this.lastFPSUpdate = 0;
        this.currentFPS = 0;
        
        // Settings
        this.settings = {
            starCount: 5000,
            quality: 'medium',
            autoRotate: false
        };
        
        // Configuration from server
        this.config = window.SIMULATION_CONFIG || {};
        
        console.log('CygnusLoopSimulation created');
    }
    
    async init() {
        try {
            console.log('Initializing simulation...');
            
            // Initialize Three.js
            this.initializeThreeJS();
            
            // Load data
            await this.loadStarData();
            await this.loadLoopData();
            
            // Create 3D objects
            this.createStarField();
            this.createCygnusLoop();
            this.createEnvironment();
            
            // Initialize controls
            this.initializeControls();
            
            // Start render loop
            this.startRenderLoop();
            
            // Initial update
            this.updateTime(0);
            
            this.isInitialized = true;
            console.log('Simulation initialized successfully');
            
        } catch (error) {
            console.error('Failed to initialize simulation:', error);
            throw error;
        }
    }
    
    initializeThreeJS() {
        // Create scene
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x000511);
        
        // Create camera
        const aspect = window.innerWidth / window.innerHeight;
        this.camera = new THREE.PerspectiveCamera(75, aspect, 0.1, 50000);
        this.camera.position.set(0, 0, 2600); // Earth's distance in light years
        
        // Create renderer
        this.renderer = new THREE.WebGLRenderer({ 
            antialias: true,
            powerPreference: 'high-performance'
        });
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        
        // Enable depth testing and alpha blending
        this.renderer.sortObjects = true;
        this.renderer.setClearColor(0x000511, 1.0);
        
        // Add to DOM
        const container = document.getElementById('webgl-container');
        container.appendChild(this.renderer.domElement);
        
        // Mouse controls (simplified orbit controls)
        this.setupMouseControls();
        
        console.log('Three.js initialized');
    }
    
    setupMouseControls() {
        let isMouseDown = false;
        let mouseX = 0;
        let mouseY = 0;
        let targetRotationX = 0;
        let targetRotationY = 0;
        let rotationX = 0;
        let rotationY = 0;
        
        const canvas = this.renderer.domElement;
        
        canvas.addEventListener('mousedown', (event) => {
            isMouseDown = true;
            mouseX = event.clientX;
            mouseY = event.clientY;
        });
        
        canvas.addEventListener('mousemove', (event) => {
            if (isMouseDown) {
                const deltaX = event.clientX - mouseX;
                const deltaY = event.clientY - mouseY;
                
                targetRotationY += deltaX * 0.01;
                targetRotationX += deltaY * 0.01;
                
                mouseX = event.clientX;
                mouseY = event.clientY;
            }
        });
        
        canvas.addEventListener('mouseup', () => {
            isMouseDown = false;
        });
        
        canvas.addEventListener('wheel', (event) => {
            event.preventDefault();
            const scale = event.deltaY > 0 ? 1.1 : 0.9;
            this.camera.position.multiplyScalar(scale);
        });
        
        // Smooth rotation animation
        const updateRotation = () => {
            rotationX += (targetRotationX - rotationX) * 0.1;
            rotationY += (targetRotationY - rotationY) * 0.1;
            
            if (this.scene && !this.settings.autoRotate) {
                this.scene.rotation.x = rotationX;
                this.scene.rotation.y = rotationY;
            }
            
            requestAnimationFrame(updateRotation);
        };
        updateRotation();
    }
    
    async loadStarData() {
        try {
            console.log('Loading star data...');
            const response = await fetch(`/api/stars?count=${this.settings.starCount}`);
            const data = await response.json();
            
            if (data.success) {
                this.starData = data.stars;
                console.log(`Loaded ${this.starData.length} stars`);
            } else {
                console.warn('Failed to load star data, using fallback');
                this.starData = data.fallback_data || [];
            }
        } catch (error) {
            console.error('Error loading star data:', error);
            this.starData = [];
        }
    }
    
    async loadLoopData() {
        try {
            console.log('Loading initial loop state...');
            const response = await fetch('/api/loop-state/0');
            const data = await response.json();
            
            if (data.success) {
                this.loopState = data.state;
                console.log('Initial loop state loaded');
            } else {
                console.warn('Failed to load loop state');
                this.loopState = this.getDefaultLoopState();
            }
        } catch (error) {
            console.error('Error loading loop data:', error);
            this.loopState = this.getDefaultLoopState();
        }
    }
    
    getDefaultLoopState() {
        return {
            radius: 35,
            velocity: 100,
            shell_thickness: 2,
            opacity: 0.7,
            temperature: 1000000,
            age_years: 10000,
            angular_size: 3.2
        };
    }
    
    createStarField() {
        if (this.starData.length === 0) {
            console.warn('No star data available');
            return;
        }
        
        console.log('Creating star field...');
        
        // Create geometry for stars
        this.starGeometry = new THREE.BufferGeometry();
        
        const positions = new Float32Array(this.starData.length * 3);
        const colors = new Float32Array(this.starData.length * 3);
        const sizes = new Float32Array(this.starData.length);
        
        for (let i = 0; i < this.starData.length; i++) {
            const star = this.starData[i];
            const idx = i * 3;
            
            // Position (scale down for Three.js)
            positions[idx] = star.position[0] * 0.1;
            positions[idx + 1] = star.position[1] * 0.1;
            positions[idx + 2] = star.position[2] * 0.1;
            
            // Color
            colors[idx] = star.color[0];
            colors[idx + 1] = star.color[1];
            colors[idx + 2] = star.color[2];
            
            // Size based on magnitude (brighter = larger)
            sizes[i] = Math.max(0.5, 8 - star.magnitude);
        }
        
        this.starGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        this.starGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
        this.starGeometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1));
        
        // Create material for stars
        this.starMaterial = new THREE.PointsMaterial({
            size: 2,
            sizeAttenuation: true,
            vertexColors: true,
            transparent: true,
            opacity: 0.8,
            blending: THREE.AdditiveBlending
        });
        
        // Create star field
        this.starField = new THREE.Points(this.starGeometry, this.starMaterial);
        this.scene.add(this.starField);
        
        console.log(`Star field created with ${this.starData.length} stars`);
    }
    
    createCygnusLoop() {
        console.log('Creating Cygnus Loop...');
        
        // Create spherical shell geometry for the loop
        const radius = this.loopState.radius * 0.1; // Scale for Three.js
        const geometry = new THREE.SphereGeometry(radius, 64, 32);
        
        // Create material with transparency and emission
        const material = new THREE.MeshBasicMaterial({
            color: this.getLoopColor(),
            transparent: true,
            opacity: this.loopState.opacity || 0.5,
            side: THREE.DoubleSide,
            blending: THREE.AdditiveBlending,
            wireframe: false
        });
        
        // Create mesh
        this.loopMesh = new THREE.Mesh(geometry, material);
        this.loopMesh.position.set(0, 0, 0);
        
        this.scene.add(this.loopMesh);
        
        console.log('Cygnus Loop created');
    }
    
    getLoopColor() {
        // Color based on temperature and age
        const temp = this.loopState.color_temperature || 6000;
        
        if (temp > 8000) return 0x88ccff; // Blue
        if (temp > 6000) return 0xccccff; // Blue-white
        if (temp > 5000) return 0xffffcc; // Yellow-white
        if (temp > 4000) return 0xffcc88; // Orange
        return 0xff8844; // Red
    }
    
    createEnvironment() {
        // Add ambient light
        const ambientLight = new THREE.AmbientLight(0x404040, 0.1);
        this.scene.add(ambientLight);
        
        // Add subtle directional light
        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.1);
        directionalLight.position.set(1, 1, 1).normalize();
        this.scene.add(directionalLight);
        
        console.log('Environment created');
    }
    
    initializeControls() {
        // Initialize the control system
        window.controls = new SimulationControls(this);
        console.log('Controls initialized');
    }
    
    startRenderLoop() {
        const animate = () => {
            requestAnimationFrame(animate);
            this.render();
            this.updatePerformance();
        };
        animate();
        console.log('Render loop started');
    }
    
    render() {
        // Auto-rotate if enabled
        if (this.settings.autoRotate) {
            this.scene.rotation.y += 0.005;
        }
        
        // Render the scene
        this.renderer.render(this.scene, this.camera);
    }
    
    updatePerformance() {
        this.frameCount++;
        const now = performance.now();
        
        if (now - this.lastFPSUpdate > 1000) {
            this.currentFPS = this.frameCount;
            this.frameCount = 0;
            this.lastFPSUpdate = now;
            
            // Update FPS display
            if (window.controls) {
                window.controls.updateFPS(this.currentFPS);
            }
        }
    }
    
    async updateTime(timeYears) {
        if (!this.isInitialized) return;
        
        this.currentTime = timeYears;
        
        try {
            // Fetch new loop state
            const response = await fetch(`/api/loop-state/${timeYears}`);
            const data = await response.json();
            
            if (data.success) {
                this.loopState = data.state;
                this.updateLoopVisualization();
                
                // Update info display
                if (window.controls) {
                    window.controls.updateInfo(this.loopState, this.getCameraInfo());
                }
            }
        } catch (error) {
            console.error('Error updating time:', error);
        }
    }
    
    updateLoopVisualization() {
        if (!this.loopMesh || !this.loopState) return;
        
        // Update radius
        const newRadius = this.loopState.radius * 0.1;
        this.loopMesh.scale.setScalar(newRadius / (this.loopMesh.geometry.parameters.radius || 1));
        
        // Update opacity
        this.loopMesh.material.opacity = this.loopState.opacity || 0.5;
        
        // Update color
        this.loopMesh.material.color.setHex(this.getLoopColor());
        
        // Hide if before explosion
        if (this.loopState.pre_explosion) {
            this.loopMesh.visible = false;
        } else {
            this.loopMesh.visible = true;
        }
    }
    
    getCameraInfo() {
        const distance = this.camera.position.length() * 0.1; // Convert back to light years
        return {
            distance: distance,
            ra: 310, // Cygnus RA (simplified)
            dec: 40  // Cygnus Dec (simplified)
        };
    }
    
    // Camera position presets
    setCameraPosition(position) {
        const positions = {
            earth: new THREE.Vector3(0, 0, 2600),
            closeup: new THREE.Vector3(0, 0, 100),
            inside: new THREE.Vector3(0, 0, 10),
            overview: new THREE.Vector3(0, 0, 5000)
        };
        
        if (positions[position]) {
            this.animateCameraTo(positions[position]);
        }
    }
    
    animateCameraTo(targetPosition) {
        const startPosition = this.camera.position.clone();
        const duration = 2000; // 2 seconds
        const startTime = performance.now();
        
        const animate = () => {
            const elapsed = performance.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Smooth easing
            const eased = this.easeInOutCubic(progress);
            
            this.camera.position.lerpVectors(startPosition, targetPosition, eased);
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        animate();
    }
    
    easeInOutCubic(t) {
        return t < 0.5 ? 4 * t * t * t : (t - 1) * (2 * t - 2) * (2 * t - 2) + 1;
    }
    
    resetCamera() {
        this.setCameraPosition('earth');
        
        // Reset rotation
        if (this.scene) {
            this.scene.rotation.set(0, 0, 0);
        }
    }
    
    setAutoRotate(enabled) {
        this.settings.autoRotate = enabled;
    }
    
    setQuality(quality) {
        this.settings.quality = quality;
        
        // Adjust renderer settings based on quality
        switch (quality) {
            case 'low':
                this.renderer.setPixelRatio(0.5);
                if (this.starMaterial) {
                    this.starMaterial.size = 1;
                }
                break;
            case 'medium':
                this.renderer.setPixelRatio(1);
                if (this.starMaterial) {
                    this.starMaterial.size = 2;
                }
                break;
            case 'high':
                this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
                if (this.starMaterial) {
                    this.starMaterial.size = 3;
                }
                break;
        }
    }
    
    async setStarCount(count) {
        this.settings.starCount = count;
        
        // Reload star data with new count
        await this.loadStarData();
        
        // Recreate star field
        if (this.starField) {
            this.scene.remove(this.starField);
            this.starGeometry.dispose();
            this.starMaterial.dispose();
        }
        
        this.createStarField();
    }
    
    handleResize() {
        if (!this.camera || !this.renderer) return;
        
        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }
    
    pause() {
        // Pause any ongoing animations
    }
    
    resume() {
        // Resume animations
    }
    
    dispose() {
        // Clean up resources
        if (this.starGeometry) this.starGeometry.dispose();
        if (this.starMaterial) this.starMaterial.dispose();
        if (this.loopMesh) {
            this.loopMesh.geometry.dispose();
            this.loopMesh.material.dispose();
        }
        if (this.renderer) this.renderer.dispose();
    }
}

// Make it globally available
window.CygnusLoopSimulation = CygnusLoopSimulation;