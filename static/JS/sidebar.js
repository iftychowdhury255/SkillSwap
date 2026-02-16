/**
 * SkillSwap Sidebar JavaScript
 * Handles sidebar interactions and responsive behavior
 */

document.addEventListener('DOMContentLoaded', function () {
    // Get all sidebar links
    const sidebarLinks = document.querySelectorAll('.sidebar-link');
    const currentPath = window.location.pathname;

    // Highlight active link based on current URL
    sidebarLinks.forEach(link => {
        const linkPath = new URL(link.href).pathname;

        if (currentPath === linkPath || currentPath.startsWith(linkPath + '/')) {
            link.classList.add('active');
            // Removed auto-scroll behavior to prevent unwanted page scrolling
        }
    });

    // Add smooth scrolling for all sidebar links
    sidebarLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            // Don't prevent default - let the link navigate
            // Just add a visual effect
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = '';
            }, 150);
        });
    });

    // Mobile sidebar auto-close on link click
    if (window.innerWidth < 768) {
        sidebarLinks.forEach(link => {
            link.addEventListener('click', function () {
                // Close mobile navbar if open
                const navbarCollapse = document.querySelector('.navbar-collapse');
                if (navbarCollapse && navbarCollapse.classList.contains('show')) {
                    const bsCollapse = new bootstrap.Collapse(navbarCollapse, {
                        toggle: false
                    });
                    bsCollapse.hide();
                }
            });
        });
    }

    // Add hover effect enhancement for AI help button
    const aiButton = document.querySelector('.btn-ai-ask');
    if (aiButton) {
        aiButton.addEventListener('mouseenter', function () {
            this.style.transform = 'translateY(-3px) scale(1.02)';
        });

        aiButton.addEventListener('mouseleave', function () {
            this.style.transform = '';
        });
    }

    // Smooth scrollbar for sidebar navigation
    const sidebarNav = document.querySelector('.sidebar-nav');
    // Removed smooth scroll behavior to prevent unwanted page scrolling

    // Add ripple effect to sidebar links
    sidebarLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;

            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.classList.add('ripple-effect');

            this.appendChild(ripple);

            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
    // Console log for debugging (remove in production)
    console.log('SkillSwap Sidebar initialized successfully');
});