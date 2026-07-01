/**
 * VibeWear AI - Animations JavaScript
 * ===================================
 * Advanced animations and transitions
 */

document.addEventListener('DOMContentLoaded', function() {
    initCounters();
    initTypingEffect();
    initMorphingText();
    initWaveAnimation();
    initBreathingElements();
    initStaggerAnimations();
});

/**
 * Animated Counters
 * Numbers that count up when visible
 */
function initCounters() {
    const counters = document.querySelectorAll('[data-counter]');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                const target = parseInt(counter.dataset.counter);
                const duration = parseInt(counter.dataset.duration) || 2000;
                const suffix = counter.dataset.suffix || '';
                
                animateCounter(counter, target, duration, suffix);
                observer.unobserve(counter);
            }
        });
    }, { threshold: 0.5 });
    
    counters.forEach(counter => observer.observe(counter));
}

function animateCounter(element, target, duration, suffix) {
    const start = 0;
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function (ease-out)
        const easeOut = 1 - Math.pow(1 - progress, 3);
        const current = Math.floor(start + (target - start) * easeOut);
        
        element.textContent = current.toLocaleString() + suffix;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

/**
 * Typing Effect
 * Text that types out character by character
 */
function initTypingEffect() {
    const typeElements = document.querySelectorAll('[data-typing]');
    
    typeElements.forEach(el => {
        const text = el.dataset.typing;
        const speed = parseInt(el.dataset.typingSpeed) || 50;
        const delay = parseInt(el.dataset.typingDelay) || 0;
        
        el.textContent = '';
        
        setTimeout(() => {
            typeText(el, text, speed);
        }, delay);
    });
}

function typeText(element, text, speed) {
    let index = 0;
    
    function type() {
        if (index < text.length) {
            element.textContent += text.charAt(index);
            index++;
            setTimeout(type, speed);
        }
    }
    
    type();
}

/**
 * Morphing Text Effect
 * Text that morphs between different words
 */
function initMorphingText() {
    const morphElements = document.querySelectorAll('[data-morph]');
    
    morphElements.forEach(el => {
        const words = JSON.parse(el.dataset.morph);
        const interval = parseInt(el.dataset.morphInterval) || 3000;
        let currentIndex = 0;
        
        setInterval(() => {
            currentIndex = (currentIndex + 1) % words.length;
            morphText(el, words[currentIndex]);
        }, interval);
    });
}

function morphText(element, newText) {
    element.style.animation = 'morphOut 0.3s ease forwards';
    
    setTimeout(() => {
        element.textContent = newText;
        element.style.animation = 'morphIn 0.3s ease forwards';
    }, 300);
}

/**
 * Wave Animation
 * Elements that animate in a wave pattern
 */
function initWaveAnimation() {
    const waveContainers = document.querySelectorAll('.wave-container');
    
    waveContainers.forEach(container => {
        const items = container.querySelectorAll('.wave-item');
        const delay = parseFloat(container.dataset.waveDelay) || 0.1;
        
        items.forEach((item, index) => {
            item.style.animationDelay = `${index * delay}s`;
        });
    });
}

/**
 * Breathing Animation
 * Elements that pulse like breathing
 */
function initBreathingElements() {
    const breathers = document.querySelectorAll('[data-breathe]');
    
    breathers.forEach(el => {
        const duration = parseFloat(el.dataset.breathe) || 4;
        el.style.animation = `breathe ${duration}s ease-in-out infinite`;
    });
}

/**
 * Stagger Animations
 * Elements that animate in sequence
 */
function initStaggerAnimations() {
    const staggerContainers = document.querySelectorAll('[data-stagger]');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const container = entry.target;
                const children = container.querySelectorAll('[data-stagger-item]');
                const delay = parseFloat(container.dataset.stagger) || 0.1;
                const animation = container.dataset.staggerAnimation || 'fadeInUp';
                
                children.forEach((child, index) => {
                    child.style.animationDelay = `${index * delay}s`;
                    child.classList.add(animation);
                });
                
                observer.unobserve(container);
            }
        });
    }, { threshold: 0.2 });
    
    staggerContainers.forEach(container => observer.observe(container));
}

/**
 * Smooth Scroll to Anchor
 */
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

/**
 * Scroll Progress Indicator
 */
function initScrollProgress() {
    const progressBar = document.querySelector('.scroll-progress');
    
    if (progressBar) {
        window.addEventListener('scroll', () => {
            const scrollTop = window.pageYOffset;
            const docHeight = document.documentElement.scrollHeight - window.innerHeight;
            const progress = (scrollTop / docHeight) * 100;
            
            progressBar.style.width = `${progress}%`;
        }, { passive: true });
    }
}

/**
 * Intersection Observer for Reveal Animations
 */
function initRevealAnimations() {
    const reveals = document.querySelectorAll('[data-reveal]');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                const animation = el.dataset.reveal || 'fadeInUp';
                const delay = el.dataset.revealDelay || 0;
                
                setTimeout(() => {
                    el.classList.add(animation);
                    el.style.opacity = '1';
                }, delay);
                
                observer.unobserve(el);
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    });
    
    reveals.forEach(el => {
        el.style.opacity = '0';
        observer.observe(el);
    });
}

/**
 * Parallax Scroll Effect
 */
function initParallaxScroll() {
    const parallaxElements = document.querySelectorAll('[data-parallax-speed]');
    
    let ticking = false;
    
    window.addEventListener('scroll', () => {
        if (!ticking) {
            window.requestAnimationFrame(() => {
                const scrollY = window.pageYOffset;
                
                parallaxElements.forEach(el => {
                    const speed = parseFloat(el.dataset.parallaxSpeed) || 0.5;
                    const yPos = scrollY * speed;
                    el.style.transform = `translate3d(0, ${yPos}px, 0)`;
                });
                
                ticking = false;
            });
            
            ticking = true;
        }
    }, { passive: true });
}

/**
 * Magnetic Cursor Effect
 * Elements that follow cursor with delay
 */
function initMagneticCursor() {
    const magneticElements = document.querySelectorAll('.magnetic-cursor');
    
    magneticElements.forEach(el => {
        document.addEventListener('mousemove', (e) => {
            const rect = el.getBoundingClientRect();
            const centerX = rect.left + rect.width / 2;
            const centerY = rect.top + rect.height / 2;
            
            const deltaX = (e.clientX - centerX) * 0.1;
            const deltaY = (e.clientY - centerY) * 0.1;
            
            el.style.transform = `translate(${deltaX}px, ${deltaY}px)`;
        });
    });
}

/**
 * Animated Background Gradient
 */
function initAnimatedGradient() {
    const gradients = document.querySelectorAll('.animated-gradient');
    
    gradients.forEach(gradient => {
        const colors = JSON.parse(gradient.dataset.gradientColors || '["#8B5CF6", "#EC4899", "#06B6D4"]');
        const speed = parseFloat(gradient.dataset.gradientSpeed) || 5;
        
        let currentIndex = 0;
        
        setInterval(() => {
            currentIndex = (currentIndex + 1) % colors.length;
            const nextColor = colors[currentIndex];
            const prevColor = colors[(currentIndex - 1 + colors.length) % colors.length];
            
            gradient.style.background = `linear-gradient(135deg, ${prevColor}, ${nextColor})`;
        }, speed * 1000);
    });
}

/**
 * Ripple Click Effect
 */
function initRippleEffect() {
    const rippleElements = document.querySelectorAll('.ripple-effect');
    
    rippleElements.forEach(el => {
        el.addEventListener('click', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const ripple = document.createElement('span');
            ripple.className = 'ripple';
            ripple.style.cssText = `
                position: absolute;
                left: ${x}px;
                top: ${y}px;
                width: 0;
                height: 0;
                background: rgba(255, 255, 255, 0.3);
                border-radius: 50%;
                transform: translate(-50%, -50%);
                animation: ripple-expand 0.6s ease-out;
                pointer-events: none;
            `;
            
            this.appendChild(ripple);
            
            setTimeout(() => ripple.remove(), 600);
        });
    });
}

// Add ripple animation keyframes
const rippleStyle = document.createElement('style');
rippleStyle.textContent = `
    @keyframes ripple-expand {
        to {
            width: 200%;
            height: 200%;
            opacity: 0;
        }
    }
    
    @keyframes morphOut {
        to {
            opacity: 0;
            transform: translateY(-10px);
        }
    }
    
    @keyframes morphIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes breathe {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.05);
        }
    }
`;
document.head.appendChild(rippleStyle);

// Initialize additional animations
document.addEventListener('DOMContentLoaded', () => {
    initScrollProgress();
    initRevealAnimations();
    initParallaxScroll();
    initMagneticCursor();
    initAnimatedGradient();
    initRippleEffect();
});

// Export animation functions
window.VibeWearAnimations = {
    animateCounter,
    typeText,
    morphText,
    initCounters,
    initTypingEffect
};