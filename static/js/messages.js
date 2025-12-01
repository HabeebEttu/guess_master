document.addEventListener('DOMContentLoaded', function() {
    initializeToasts();
});

function initializeToasts() {
    const toastContainers = document.querySelectorAll('.toast-container');
    toastContainers.forEach(function(container, index) {
        const toast = container.querySelector('.toast');
        const closeBtn = toast.querySelector('.toast-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                dismissToast(container);
            });
        }
        setTimeout(function() {
            dismissToast(container);
        }, 5000 + (index * 200));
    });
}

function dismissToast(container) {
    container.style.animation = 'slideOutRight 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55) forwards';
    setTimeout(function() {
        container.remove();
        const messagesContainer = document.querySelector('.messages');
        if (messagesContainer && messagesContainer.children.length === 0) {
            messagesContainer.remove();
        }
    }, 400);
}

// Dismiss on click anywhere on the toast (except close button)
document.addEventListener('click', function(e) {
    const toastElement = e.target.closest('.toast');
    if (toastElement && !e.target.closest('.toast-close')) {
        const container = e.target.closest('.toast-container');
        if (container) {
            dismissToast(container);
        }
    }
});