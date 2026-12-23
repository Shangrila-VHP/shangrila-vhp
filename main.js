import Clarity from '@microsoft/clarity';

document.addEventListener('DOMContentLoaded', () => {
    console.log('Shangrila-VHP Website Loaded');
    Clarity.init('v8tqy4j717');

    // --- Mobile Navigation Toggle ---
    const navToggle = document.querySelector('.nav-toggle');
    const navLinks = document.querySelector('#primary-nav');

    const closeNav = () => {
        if (!navToggle || !navLinks) return;
        navLinks.classList.remove('is-open');
        navToggle.classList.remove('is-active');
        navToggle.setAttribute('aria-expanded', 'false');
    };

    if (navToggle && navLinks) {
        navToggle.addEventListener('click', (event) => {
            event.stopPropagation();
            const isOpen = navLinks.classList.toggle('is-open');
            navToggle.classList.toggle('is-active', isOpen);
            navToggle.setAttribute('aria-expanded', String(isOpen));
        });

        navLinks.querySelectorAll('a').forEach((link) => {
            link.addEventListener('click', closeNav);
        });

        document.addEventListener('click', (event) => {
            if (
                navLinks.classList.contains('is-open') &&
                !navLinks.contains(event.target) &&
                !navToggle.contains(event.target)
            ) {
                closeNav();
            }
        });

        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape' && navLinks.classList.contains('is-open')) {
                closeNav();
                navToggle.focus();
            }
        });
    }

    // --- Gallery Lightbox Modal ---
    const modal = document.querySelector('#gallery-modal');
    const items = Array.from(document.querySelectorAll('.gallery-item'));

    if (modal && items.length > 0) {
        const modalImg = modal.querySelector('#modal-image');
        const modalTitle = modal.querySelector('#modal-title');
        const modalDesc = modal.querySelector('#modal-description');
        const closeBtn = modal.querySelector('.modal-close');
        const prevBtn = modal.querySelector('.modal-prev');
        const nextBtn = modal.querySelector('.modal-next');

        let currentIndex = 0;
        let lastTrigger = null;

        const renderSlide = (index) => {
            currentIndex = (index + items.length) % items.length;
            const item = items[currentIndex];
            const img = item.querySelector('img');
            const desc = item.querySelector('.gallery-item-description p');

            if (modalImg && img) {
                modalImg.src = img.currentSrc || img.src;
                modalImg.alt = img.alt || '';
            }
            if (modalTitle) {
                modalTitle.textContent = img?.alt || 'Gallery Image';
            }
            if (modalDesc) {
                modalDesc.textContent = desc ? desc.textContent.replace(/\s+/g, ' ').trim() : '';
            }
        };

        const openModal = (index, trigger) => {
            lastTrigger = trigger || items[index];
            renderSlide(index);
            modal.classList.add('is-open');
            modal.setAttribute('aria-hidden', 'false');
            document.body.style.overflow = 'hidden';
            closeBtn?.focus();
        };

        const closeModal = () => {
            if (!modal.classList.contains('is-open')) return;
            modal.classList.remove('is-open');
            modal.setAttribute('aria-hidden', 'true');
            document.body.style.overflow = '';
            lastTrigger?.focus();
        };

        items.forEach((item, index) => {
            item.addEventListener('click', () => openModal(index, item));
            item.addEventListener('keydown', (event) => {
                if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault();
                    openModal(index, item);
                }
            });
        });

        closeBtn?.addEventListener('click', closeModal);
        prevBtn?.addEventListener('click', () => renderSlide(currentIndex - 1));
        nextBtn?.addEventListener('click', () => renderSlide(currentIndex + 1));

        modal.addEventListener('click', (event) => {
            if (event.target === modal) {
                closeModal();
            }
        });

        document.addEventListener('keydown', (event) => {
            if (!modal.classList.contains('is-open')) return;
            if (event.key === 'Escape') {
                closeModal();
            } else if (event.key === 'ArrowLeft') {
                renderSlide(currentIndex - 1);
            } else if (event.key === 'ArrowRight') {
                renderSlide(currentIndex + 1);
            }
        });
    }
});
