// Enhanced JavaScript for 3D Website with Advanced Animations

class DataEngineering3D {
    constructor() {
        this.init();
        this.setupEventListeners();
        this.startAnimations();
    }

    init() {
        console.log('Initializing 3D Data Engineering Experience...');
        
        // Initialize Three.js scene with enhanced features
        this.initThreeJS();
        
        // Initialize particle systems
        this.initParticles();
        
        // Initialize interactive elements
        this.initInteractiveElements();
        
        // Initialize data visualization
        this.initDataVisualization();
        
        // Start animation loop
        this.animate();
    }

    initThreeJS() {
        // Scene setup
        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        
        // Renderer with enhanced settings
        this.renderer = new THREE.WebGLRenderer({ 
            alpha: true, 
            antialias: true,
            powerPreference: "high-performance"
        });
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setClearColor(0x000000, 0);
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        
        document.getElementById('canvas-container').appendChild(this.renderer.domElement);

        // Enhanced particle system
        this.createAdvancedParticles();
        
        // Add geometric shapes
        this.addGeometricShapes();
        
        // Lighting setup
        this.setupLighting();
        
        // Camera position
        this.camera.position.z = 5;
    }

    createAdvancedParticles() {
        const particlesCount = 8000;
        const positions = new Float32Array(particlesCount * 3);
        const colors = new Float32Array(particlesCount * 3);
        const sizes = new Float32Array(particlesCount);

        for (let i = 0; i < particlesCount; i++) {
            // Position
            positions[i * 3] = (Math.random() - 0.5) * 15;
            positions[i * 3 + 1] = (Math.random() - 0.5) * 15;
            positions[i * 3 + 2] = (Math.random() - 0.5) * 15;

            // Color gradient
            const colorChoice = Math.random();
            if (colorChoice < 0.33) {
                colors[i * 3] = 0;     // R
                colors[i * 3 + 1] = 1; // G
                colors[i * 3 + 2] = 0.5; // B
            } else if (colorChoice < 0.66) {
                colors[i * 3] = 0;     // R
                colors[i * 3 + 1] = 0.8; // G
                colors[i * 3 + 2] = 1; // B
            } else {
                colors[i * 3] = 0.5;   // R
                colors[i * 3 + 1] = 1; // G
                colors[i * 3 + 2] = 0.8; // B
            }

            sizes[i] = Math.random() * 0.02 + 0.005;
        }

        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
        geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

        const material = new THREE.PointsMaterial({
            size: 0.05,
            vertexColors: true,
            transparent: true,
            opacity: 0.8,
            blending: THREE.AdditiveBlending,
            sizeAttenuation: true
        });

        this.particles = new THREE.Points(geometry, material);
        this.scene.add(this.particles);
    }

    addGeometricShapes() {
        // Add rotating geometric shapes
        const shapes = [];
        
        // Torus
        const torusGeometry = new THREE.TorusGeometry(1, 0.3, 16, 100);
        const torusMaterial = new THREE.MeshPhongMaterial({
            color: 0x00ff88,
            emissive: 0x00ff88,
            emissiveIntensity: 0.2,
            shininess: 100
        });
        const torus = new THREE.Mesh(torusGeometry, torusMaterial);
        torus.position.set(-3, 2, -2);
        shapes.push(torus);

        // Octahedron
        const octaGeometry = new THREE.OctahedronGeometry(0.8);
        const octaMaterial = new THREE.MeshPhongMaterial({
            color: 0x00ccff,
            emissive: 0x00ccff,
            emissiveIntensity: 0.2,
            shininess: 100
        });
        const octahedron = new THREE.Mesh(octaGeometry, octaMaterial);
        octahedron.position.set(3, -1, -1);
        shapes.push(octahedron);

        // Icosahedron
        const icosaGeometry = new THREE.IcosahedronGeometry(0.6);
        const icosaMaterial = new THREE.MeshPhongMaterial({
            color: 0xff00ff,
            emissive: 0xff00ff,
            emissiveIntensity: 0.2,
            shininess: 100
        });
        const icosahedron = new THREE.Mesh(icosaGeometry, icosaMaterial);
        icosahedron.position.set(0, 0, -3);
        shapes.push(icosahedron);

        this.shapes = shapes;
        shapes.forEach(shape => this.scene.add(shape));
    }

    setupLighting() {
        // Ambient light
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.3);
        this.scene.add(ambientLight);

        // Point lights
        const pointLight1 = new THREE.PointLight(0x00ff88, 1, 100);
        pointLight1.position.set(5, 5, 5);
        pointLight1.castShadow = true;
        this.scene.add(pointLight1);

        const pointLight2 = new THREE.PointLight(0x00ccff, 1, 100);
        pointLight2.position.set(-5, -5, 5);
        pointLight2.castShadow = true;
        this.scene.add(pointLight2);

        // Spot light
        const spotLight = new THREE.SpotLight(0xffffff, 0.5);
        spotLight.position.set(0, 10, 0);
        spotLight.castShadow = true;
        this.scene.add(spotLight);

        this.lights = [pointLight1, pointLight2, spotLight];
    }

    initParticles() {
        // Create HTML particles for additional effects
        this.createHTMLParticles();
        this.createMatrixRain();
        this.createCyberpunkGrid();
    }

    createHTMLParticles() {
        const container = document.getElementById('particles');
        for (let i = 0; i < 100; i++) {
            const particle = document.createElement('div');
            particle.className = 'particle';
            particle.style.left = Math.random() * 100 + '%';
            particle.style.animationDelay = Math.random() * 20 + 's';
            particle.style.animationDuration = (15 + Math.random() * 15) + 's';
            container.appendChild(particle);
        }
    }

    createMatrixRain() {
        const matrixContainer = document.createElement('div');
        matrixContainer.className = 'matrix-rain';
        document.body.appendChild(matrixContainer);

        // Create matrix rain effect
        const columns = Math.floor(window.innerWidth / 20);
        for (let i = 0; i < columns; i++) {
            const column = document.createElement('div');
            column.style.position = 'absolute';
            column.style.left = i * 20 + 'px';
            column.style.top = '-100px';
            column.style.color = '#00ff88';
            column.style.fontFamily = 'monospace';
            column.style.fontSize = '16px';
            column.style.animation = `matrix-fall ${5 + Math.random() * 10}s linear infinite`;
            column.style.animationDelay = Math.random() * 5 + 's';
            
            // Add random characters
            let text = '';
            for (let j = 0; j < 50; j++) {
                text += String.fromCharCode(33 + Math.floor(Math.random() * 94)) + '<br>';
            }
            column.innerHTML = text;
            
            matrixContainer.appendChild(column);
        }

        // Add CSS animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes matrix-fall {
                to {
                    transform: translateY(100vh);
                }
            }
        `;
        document.head.appendChild(style);
    }

    createCyberpunkGrid() {
        const grid = document.createElement('div');
        grid.className = 'cyberpunk-grid';
        document.body.appendChild(grid);
    }

    initInteractiveElements() {
        // Mouse interaction
        this.mouseX = 0;
        this.mouseY = 0;
        
        document.addEventListener('mousemove', (event) => {
            this.mouseX = (event.clientX / window.innerWidth) * 2 - 1;
            this.mouseY = -(event.clientY / window.innerHeight) * 2 + 1;
            
            // Update camera position based on mouse
            this.camera.position.x = this.mouseX * 0.5;
            this.camera.position.y = this.mouseY * 0.5;
            this.camera.lookAt(0, 0, 0);
        });

        // Scroll parallax effect
        window.addEventListener('scroll', () => {
            const scrollY = window.scrollY;
            
            // Parallax for geometric shapes
            if (this.shapes) {
                this.shapes.forEach((shape, index) => {
                    shape.position.y += scrollY * 0.001 * (index + 1);
                });
            }
        });

        // Click interactions
        document.addEventListener('click', (event) => {
            this.createClickEffect(event.clientX, event.clientY);
        });
    }

    createClickEffect(x, y) {
        // Create ripple effect at click position
        const ripple = document.createElement('div');
        ripple.style.position = 'fixed';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        ripple.style.width = '0px';
        ripple.style.height = '0px';
        ripple.style.border = '2px solid #00ff88';
        ripple.style.borderRadius = '50%';
        ripple.style.transform = 'translate(-50%, -50%)';
        ripple.style.pointerEvents = 'none';
        ripple.style.transition = 'all 1s ease-out';
        ripple.style.zIndex = '9999';
        
        document.body.appendChild(ripple);
        
        // Animate ripple
        setTimeout(() => {
            ripple.style.width = '100px';
            ripple.style.height = '100px';
            ripple.style.opacity = '0';
        }, 10);
        
        // Remove ripple
        setTimeout(() => {
            document.body.removeChild(ripple);
        }, 1000);
    }

    initDataVisualization() {
        // Enhanced chart animations
        this.initEnhancedCharts();
        this.initRealTimeData();
    }

    initEnhancedCharts() {
        // Get chart contexts
        const contexts = {
            price: document.getElementById('priceChart')?.getContext('2d'),
            category: document.getElementById('categoryChart')?.getContext('2d'),
            geo: document.getElementById('geoChart')?.getContext('2d'),
            trend: document.getElementById('trendChart')?.getContext('2d')
        };

        // Enhanced chart configurations
        const chartConfigs = {
            price: {
                type: 'bar',
                data: {
                    labels: ['$0-1k', '$1k-5k', '$5k-10k', '$10k-20k', '$20k+'],
                    datasets: [{
                        label: 'Product Count',
                        data: [120, 450, 280, 150, 80],
                        backgroundColor: 'rgba(0, 255, 136, 0.6)',
                        borderColor: 'rgba(0, 255, 136, 1)',
                        borderWidth: 2,
                        borderRadius: 10
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2000,
                        easing: 'easeInOutQuart'
                    },
                    plugins: {
                        legend: {
                            labels: { color: 'white', font: { size: 14 } }
                        }
                    },
                    scales: {
                        y: {
                            ticks: { color: 'white', font: { size: 12 } },
                            grid: { color: 'rgba(255, 255, 255, 0.1)' }
                        },
                        x: {
                            ticks: { color: 'white', font: { size: 12 } },
                            grid: { color: 'rgba(255, 255, 255, 0.1)' }
                        }
                    }
                }
            },
            category: {
                type: 'doughnut',
                data: {
                    labels: ['Electronics', 'Industrial', 'Textiles', 'Chemicals', 'Food'],
                    datasets: [{
                        data: [35, 25, 20, 12, 8],
                        backgroundColor: [
                            'rgba(0, 255, 136, 0.8)',
                            'rgba(0, 204, 255, 0.8)',
                            'rgba(255, 0, 136, 0.8)',
                            'rgba(255, 204, 0, 0.8)',
                            'rgba(136, 0, 255, 0.8)'
                        ],
                        borderWidth: 2,
                        borderColor: 'rgba(255, 255, 255, 0.2)'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        animateRotate: true,
                        animateScale: true,
                        duration: 2000
                    },
                    plugins: {
                        legend: {
                            labels: { color: 'white', font: { size: 14 } }
                        }
                    }
                }
            },
            geo: {
                type: 'radar',
                data: {
                    labels: ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Pune'],
                    datasets: [{
                        label: 'Supplier Count',
                        data: [85, 72, 68, 45, 38, 52],
                        backgroundColor: 'rgba(0, 255, 136, 0.2)',
                        borderColor: 'rgba(0, 255, 136, 1)',
                        borderWidth: 2,
                        pointBackgroundColor: 'rgba(0, 255, 136, 1)',
                        pointBorderColor: '#fff',
                        pointHoverBackgroundColor: '#fff',
                        pointHoverBorderColor: 'rgba(0, 255, 136, 1)'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2000
                    },
                    plugins: {
                        legend: {
                            labels: { color: 'white', font: { size: 14 } }
                        }
                    },
                    scales: {
                        r: {
                            ticks: { color: 'white', backdropColor: 'transparent' },
                            grid: { color: 'rgba(255, 255, 255, 0.1)' },
                            pointLabels: { color: 'white', font: { size: 12 } }
                        }
                    }
                }
            },
            trend: {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Products Added',
                        data: [120, 190, 300, 500, 420, 580],
                        backgroundColor: 'rgba(0, 255, 136, 0.2)',
                        borderColor: 'rgba(0, 255, 136, 1)',
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        pointBackgroundColor: 'rgba(0, 255, 136, 1)',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2000,
                        easing: 'easeInOutQuart'
                    },
                    plugins: {
                        legend: {
                            labels: { color: 'white', font: { size: 14 } }
                        }
                    },
                    scales: {
                        y: {
                            ticks: { color: 'white', font: { size: 12 } },
                            grid: { color: 'rgba(255, 255, 255, 0.1)' }
                        },
                        x: {
                            ticks: { color: 'white', font: { size: 12 } },
                            grid: { color: 'rgba(255, 255, 255, 0.1)' }
                        }
                    }
                }
            }
        };

        // Initialize charts
        this.charts = {};
        Object.keys(contexts).forEach(key => {
            if (contexts[key]) {
                this.charts[key] = new Chart(contexts[key], chartConfigs[key]);
            }
        });
    }

    initRealTimeData() {
        // Simulate real-time data updates
        setInterval(() => {
            this.updateChartData();
        }, 5000);
    }

    updateChartData() {
        // Update trend chart with new data point
        if (this.charts.trend) {
            const chart = this.charts.trend;
            const newData = Math.floor(Math.random() * 200) + 400;
            
            chart.data.datasets[0].data.shift();
            chart.data.datasets[0].data.push(newData);
            
            chart.update('none'); // Update without animation for smooth real-time effect
        }

        // Update price chart with slight variations
        if (this.charts.price) {
            const chart = this.charts.price;
            chart.data.datasets[0].data = chart.data.datasets[0].data.map(value => 
                Math.max(50, value + (Math.random() - 0.5) * 20)
            );
            chart.update('none');
        }
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        // Animate particles
        if (this.particles) {
            this.particles.rotation.y += 0.001;
            this.particles.rotation.x += 0.0005;
            
            // Add wave effect
            const positions = this.particles.geometry.attributes.position.array;
            const time = Date.now() * 0.001;
            
            for (let i = 0; i < positions.length; i += 3) {
                positions[i + 1] += Math.sin(time + positions[i] * 0.01) * 0.001;
            }
            
            this.particles.geometry.attributes.position.needsUpdate = true;
        }

        // Animate geometric shapes
        if (this.shapes) {
            this.shapes.forEach((shape, index) => {
                shape.rotation.x += 0.01 * (index + 1);
                shape.rotation.y += 0.01 * (index + 1);
                
                // Floating effect
                shape.position.y += Math.sin(Date.now() * 0.001 + index) * 0.01;
            });
        }

        // Animate lights
        if (this.lights) {
            this.lights.forEach((light, index) => {
                const time = Date.now() * 0.001;
                light.position.x = Math.sin(time + index) * 5;
                light.position.z = Math.cos(time + index) * 5;
            });
        }

        // Render scene
        this.renderer.render(this.scene, this.camera);
    }

    setupEventListeners() {
        // Window resize
        window.addEventListener('resize', () => {
            this.camera.aspect = window.innerWidth / window.innerHeight;
            this.camera.updateProjectionMatrix();
            this.renderer.setSize(window.innerWidth, window.innerHeight);
        });

        // Keyboard controls
        document.addEventListener('keydown', (event) => {
            switch(event.key) {
                case 'ArrowUp':
                    this.camera.position.z += 0.5;
                    break;
                case 'ArrowDown':
                    this.camera.position.z -= 0.5;
                    break;
                case ' ':
                    this.toggleAnimation();
                    break;
            }
        });

        // Touch gestures for mobile
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', (event) => {
            touchStartX = event.touches[0].clientX;
            touchStartY = event.touches[0].clientY;
        });

        document.addEventListener('touchmove', (event) => {
            const touchX = event.touches[0].clientX;
            const touchY = event.touches[0].clientY;
            
            const deltaX = (touchX - touchStartX) / window.innerWidth;
            const deltaY = (touchY - touchStartY) / window.innerHeight;
            
            this.camera.position.x = deltaX * 5;
            this.camera.position.y = -deltaY * 5;
        });
    }

    toggleAnimation() {
        this.animationPaused = !this.animationPaused;
        if (!this.animationPaused) {
            this.animate();
        }
    }

    startAnimations() {
        // Start GSAP animations
        this.startGSAPAnimations();
        
        // Start counter animations
        this.startCounterAnimations();
        
        // Start scroll animations
        this.startScrollAnimations();
    }

    startGSAPAnimations() {
        // Animate hero content
        gsap.timeline()
            .from('.hero h1', {
                duration: 1.5,
                y: 50,
                opacity: 0,
                ease: 'power3.out'
            })
            .from('.hero p', {
                duration: 1.5,
                y: 30,
                opacity: 0,
                ease: 'power3.out'
            }, '-=0.8')
            .from('.cta-buttons', {
                duration: 1.5,
                y: 20,
                opacity: 0,
                ease: 'power3.out'
            }, '-=0.8');

        // Animate feature cards
        gsap.utils.toArray('.feature-card').forEach((card, index) => {
            gsap.from(card, {
                scrollTrigger: {
                    trigger: card,
                    start: 'top 80%',
                    toggleActions: 'play none none reverse'
                },
                duration: 1,
                y: 50,
                opacity: 0,
                ease: 'power3.out',
                delay: index * 0.1
            });
        });
    }

    startCounterAnimations() {
        const counters = document.querySelectorAll('.stat-number');
        
        counters.forEach(counter => {
            const target = parseInt(counter.getAttribute('data-target'));
            const duration = 2000;
            const increment = target / (duration / 16);
            let current = 0;
            
            const updateCounter = () => {
                current += increment;
                if (current < target) {
                    counter.textContent = Math.ceil(current);
                    requestAnimationFrame(updateCounter);
                } else {
                    counter.textContent = target;
                }
            };
            
            // Start when element is in view
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        updateCounter();
                        observer.unobserve(entry.target);
                    }
                });
            });
            
            observer.observe(counter);
        });
    }

    startScrollAnimations() {
        // Parallax effects
        gsap.utils.toArray('.feature-card').forEach((card, index) => {
            gsap.to(card, {
                scrollTrigger: {
                    trigger: card,
                    start: 'top bottom',
                    end: 'bottom top',
                    scrub: 1
                },
                y: -50,
                ease: 'none'
            });
        });

        // Reveal animations
        gsap.utils.toArray('section').forEach(section => {
            gsap.from(section.children, {
                scrollTrigger: {
                    trigger: section,
                    start: 'top 70%',
                    toggleActions: 'play none none reverse'
                },
                duration: 1,
                y: 30,
                opacity: 0,
                stagger: 0.2
            });
        });
    }
}

// Initialize the 3D experience
document.addEventListener('DOMContentLoaded', () => {
    // Hide loader after initialization
    setTimeout(() => {
        document.getElementById('loader').classList.add('hidden');
    }, 1500);
    
    // Initialize the 3D application
    window.dataEngineering3D = new DataEngineering3D();
    
    console.log('3D Data Engineering Experience initialized successfully!');
});

// Performance monitoring
if (window.performance) {
    window.addEventListener('load', () => {
        const perfData = window.performance.timing;
        const pageLoadTime = perfData.loadEventEnd - perfData.navigationStart;
        console.log(`Page load time: ${pageLoadTime}ms`);
    });
}
