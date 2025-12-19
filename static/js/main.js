// TechBlog Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Like functionality with AJAX
    initializeLikeButtons();

    // Search functionality
    initializeSearch();

    // Form validation
    initializeForms();

    // Image preview for forms
    initializeImagePreview();
});

function initializeLikeButtons() {
    const likeButtons = document.querySelectorAll('.like-btn');

    likeButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const postSlug = this.dataset.slug;

            // Show loading state
            const originalHTML = this.innerHTML;
            this.innerHTML = '<div class="loading"></div>';
            this.disabled = true;

            fetch(`/post/${postSlug}/like/`, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                const likeCount = this.querySelector('.like-count');
                const likeIcon = this.querySelector('i');

                if (data.liked) {
                    likeIcon.className = 'fas fa-heart text-danger';
                    this.classList.add('active');
                } else {
                    likeIcon.className = 'far fa-heart';
                    this.classList.remove('active');
                }

                if (likeCount) {
                    likeCount.textContent = data.like_count;
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error liking post. Please try again.');
            })
            .finally(() => {
                this.innerHTML = originalHTML;
                this.disabled = false;
            });
        });
    });
}

function initializeSearch() {
    const searchForm = document.querySelector('form[action*="search"]');
    if (searchForm) {
        const searchInput = searchForm.querySelector('input[name="q"]');

        searchInput.addEventListener('input', function() {
            // You can add live search functionality here
            if (this.value.length > 2) {
                // Optional: Implement live search
            }
        });
    }
}

function initializeForms() {
    // Character counter for description fields
    const descriptionFields = document.querySelectorAll('textarea[maxlength]');
    descriptionFields.forEach(field => {
        const maxLength = field.getAttribute('maxlength');
        const counter = document.createElement('small');
        counter.className = 'form-text text-muted character-counter';
        counter.textContent = `${field.value.length}/${maxLength} characters`;

        field.parentNode.appendChild(counter);

        field.addEventListener('input', function() {
            const currentLength = this.value.length;
            counter.textContent = `${currentLength}/${maxLength} characters`;

            if (currentLength > maxLength) {
                counter.className = 'form-text text-danger character-counter';
            } else {
                counter.className = 'form-text text-muted character-counter';
            }
        });
    });
}

function initializeImagePreview() {
    const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');

    imageInputs.forEach(input => {
        input.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    // Create or update preview image
                    let preview = input.parentNode.querySelector('.image-preview');
                    if (!preview) {
                        preview = document.createElement('div');
                        preview.className = 'image-preview mt-2';
                        input.parentNode.appendChild(preview);
                    }

                    preview.innerHTML = `
                        <img src="${e.target.result}" class="img-thumbnail" style="max-height: 200px;">
                        <small class="d-block text-muted mt-1">Image Preview</small>
                    `;
                };
                reader.readAsDataURL(file);
            }
        });
    });
}

// Utility function to get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Toast notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();

    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');

    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;

    toastContainer.appendChild(toast);

    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();

    // Remove toast after it's hidden
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}