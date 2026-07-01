/**
 * VibeWear AI - 3D Effects JavaScript
 * ===================================
 * Interactive 3D transformations and tilt effects
 */

document.addEventListener('DOMContentLoaded', function() {
    initTiltCards();
    init3DCards();
    initParallax();
    initMouseGlow();
});

/**
 * Tilt Card Effect
 * Cards that tilt based on mouse position
 */
function initTiltCards() {
    const tiltCards = document.querySelectorAll('.tilt-card');
    
    tiltCards.forEach(card => {
        card.addEventListener('mousemove', handleTilt);
        card.addEventListener('mouseleave', resetTilt);
    });
}

function handleTilt(e) {
    const card = e.currentTarget;
    const rect = card.getBoundingClientRect();
    
    // Calculate mouse position relative to card center
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    const centerX = rect.width / 2;
    const centerY = rect.height / 2;
    
    // Calculate rotation (max 15 degrees)
    const rotateX = ((y - centerY) / centerY) * -10;
    const rotateY = ((x - centerX) / centerX) * 10;
    
    // Apply transform
    card.style.transform = `
        perspective(1000px)
        rotateX(${rotateX}deg)
        rotateY(${rotateY}deg)
        translateZ(20px)
    `;
    
    // Update shadow position
    const shadow = card.querySelector('.tilt-shadow');
    if (shadow) {
        const shadowX = ((x - centerX) / centerX) * 20;
        const shadowY = ((y - centerY) / centerY) * 20;
        shadow.style.transform = `translateZ(-50px) translate(${shadowX}px, ${shadowY}px)`;
    }
}

function resetTilt(e) {
    const card = e.currentTarget;
    
    card.style.transform = `
        perspective(1000px)
        rotateX(0)
        rotateY(0)
        translateZ(0)
    `;
    
    const shadow = card.querySelector('.tilt-shadow');
    if (shadow) {
        shadow.style.transform = 'translateZ(-50px) translate(0, 0)';
    }
}

/**
 * 3D Card Flip Effect
 */
function init3DCards() {
    const flipCards = document.querySelectorAll('.card-3d.flippable');
    
    flipCards.forEach(card => {
        card.addEventListener('click', function() {
            this.classList.toggle('flipped');
        });
    });
}

/**
 * Parallax Effect
 * Elements that move at different speeds on scroll
 */
function initParallax() {
    const parallaxElements = document.querySelectorAll('[data-parallax]');
    
    if (parallaxElements.length === 0) return;
    
    const handleParallax = () => {
        const scrollY = window.pageYOffset;
        
        parallaxElements.forEach(el => {
            const speed = parseFloat(el.dataset.parallax) || 0.5;
            const yPos = -(scrollY * speed);
            el.style.transform = `translateY(${yPos}px)`;
        });
    };
    
    // Use requestAnimationFrame for smooth performance
    let ticking = false;
    
    window.addEventListener('scroll', () => {
        if (!ticking) {
            window.requestAnimationFrame(() => {
                handleParallax();
                ticking = false;
            });
            ticking = true;
        }
    }, { passive: true });
}

/**
 * Mouse Glow Effect
 * Glow that follows mouse cursor
 */
function initMouseGlow() {
    const glowElements = document.querySelectorAll('.mouse-glow');
    
    if (glowElements.length === 0) return;
    
    document.addEventListener('mousemove', (e) => {
        glowElements.forEach(el => {
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            el.style.setProperty('--mouse-x', `${x}px`);
            el.style.setProperty('--mouse-y', `${y}px`);
        });
    });
}

/**
 * 3D Carousel
 */
class Carousel3D {
    constructor(element, options = {}) {
        this.element = element;
        this.cards = element.querySelectorAll('.carousel-card');
        this.currentIndex = 0;
        this.autoplay = options.autoplay || false;
        this.interval = options.interval || 3000;
        
        this.init();
    }
    
    init() {
        this.updatePositions();
        
        if (this.autoplay) {
            this.startAutoplay();
        }
        
        // Navigation buttons
        const prevBtn = this.element.querySelector('.carousel-prev');
        const nextBtn = this.element.querySelector('.carousel-next');
        
        if (prevBtn) {
            prevBtn.addEventListener('click', () => this.prev());
        }
        
        if (nextBtn) {
            nextBtn.addEventListener('click', () => this.next());
        }
    }
    
    updatePositions() {
        const total = this.cards.length;
        
        this.cards.forEach((card, index) => {
            const offset = index - this.currentIndex;
            const absOffset = Math.abs(offset);
            
            // Calculate 3D position
            const translateX = offset * 250;
            const translateZ = -absOffset * 100;
            const rotateY = offset * -15;
            const opacity = absOffset > 2 ? 0 : 1 - (absOffset * 0.3);
            const scale = 1 - (absOffset * 0.1);
            
            card.style.cssText = `
                transform: 
                    translateX(${translateX}px)
                    translateZ(${translateZ}px)
                    rotateY(${rotateY}deg)
                    scale(${scale});
                opacity: ${opacity};
                z-index: ${total - absOffset};
                transition: all 0.6s cubic-bezier(0.23, 1, 0.32, 1);
            `;
        });
    }
    
    next() {
        this.currentIndex = (this.currentIndex + 1) % this.cards.length;
        this.updatePositions();
    }
    
    prev() {
        this.currentIndex = (this.currentIndex - 1 + this.cards.length) % this.cards.length;
        this.updatePositions();
    }
    
    startAutoplay() {
        this.autoplayInterval = setInterval(() => this.next(), this.interval);
    }
    
    stopAutoplay() {
        clearInterval(this.autoplayInterval);
    }
}

/**
 * Initialize 3D Carousels
 */
function init3DCarousels() {
    const carousels = document.querySelectorAll('.carousel-3d');
    
    carousels.forEach(carousel => {
        new Carousel3D(carousel, {
            autoplay: carousel.dataset.autoplay === 'true',
            interval: parseInt(carousel.dataset.interval) || 3000
        });
    });
}

/**
 * Magnetic Button Effect
 * Buttons that attract towards cursor
 */
function initMagneticButtons() {
    const magneticBtns = document.querySelectorAll('.magnetic-btn');
    
    magneticBtns.forEach(btn => {
        btn.addEventListener('mousemove', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left - rect.width / 2;
            const y = e.clientY - rect.top - rect.height / 2;
            
            this.style.transform = `translate(${x * 0.3}px, ${y * 0.3}px)`;
        });
        
        btn.addEventListener('mouseleave', function() {
            this.style.transform = 'translate(0, 0)';
        });
    });
}

/**
 * Scroll-triggered 3D Animations
 */
function initScroll3D() {
    const elements = document.querySelectorAll('[data-scroll-3d]');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                const animation = el.dataset.scroll3d;
                
                switch(animation) {
                    case 'flip':
                        el.style.transform = 'rotateY(0)';
                        break;
                    case 'slide-up':
                        el.style.transform = 'translateY(0) translateZ(0)';
                        break;
                    case 'scale':
                        el.style.transform = 'scale(1)';
                        break;
                    case 'rotate':
                        el.style.transform = 'rotate(0)';
                        break;
                }
                
                el.style.opacity = '1';
                observer.unobserve(el);
            }
        });
    }, {
        threshold: 0.2
    });
    
    elements.forEach(el => {
        // Set initial state
        const animation = el.dataset.scroll3d;
        el.style.transition = 'all 0.8s cubic-bezier(0.23, 1, 0.32, 1)';
        
        switch(animation) {
            case 'flip':
                el.style.transform = 'rotateY(90deg)';
                break;
            case 'slide-up':
                el.style.transform = 'translateY(50px) translateZ(-50px)';
                break;
            case 'scale':
                el.style.transform = 'scale(0.5)';
                break;
            case 'rotate':
                el.style.transform = 'rotate(-180deg)';
                break;
        }
        
        el.style.opacity = '0';
        observer.observe(el);
    });
}

/**
 * Floating Animation with Random Delays
 */
function initFloatingElements() {
    const floaters = document.querySelectorAll('.float-random');
    
    floaters.forEach((floater, index) => {
        const delay = Math.random() * -5;
        const duration = 4 + Math.random() * 4;
        
        floater.style.animationDelay = `${delay}s`;
        floater.style.animationDuration = `${duration}s`;
    });
}

/**
 * Glare Effect for Cards
 */
function initGlareEffect() {
    const glareCards = document.querySelectorAll('.glare-card');
    
    glareCards.forEach(card => {
        const glare = document.createElement('div');
        glare.className = 'card-glare';
        glare.style.cssText = `
            position: absolute;
            inset: 0;
            background: linear-gradient(
                105deg,
                transparent 40%,
                rgba(255, 255, 255, 0.1) 45%,
                rgba(255, 255, 255, 0.2) 50%,
                rgba(255, 255, 255, 0.1) 55%,
                transparent 60%
            );
            opacity: 0;
            transition: opacity 0.3s;
            pointer-events: none;
            border-radius: inherit;
        `;
        card.appendChild(glare);
        
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = ((e.clientX - rect.left) / rect.width) * 100;
            
            glare.style.background = `
                linear-gradient(
                    105deg,
                    transparent ${x - 30}%,
                    rgba(255, 255, 255, 0.1) ${x - 15}%,
                    rgba(255, 255, 255, 0.2) ${x}%,
                    rgba(255, 255, 255, 0.1) ${x + 15}%,
                    transparent ${x + 30}%
                )
            `;
            glare.style.opacity = '1';
        });
        
        card.addEventListener('mouseleave', () => {
            glare.style.opacity = '0';
        });
    });
}

// Initialize all 3D effects when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    init3DCarousels();
    initMagneticButtons();
    initScroll3D();
    initFloatingElements();
    initGlareEffect();
});

// Export classes and functions
window.VibeWear3D = {
    Carousel3D,
    handleTilt,
    resetTilt
};