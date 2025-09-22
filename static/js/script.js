// Dynamic form functionality for adding ingredients and steps
document.addEventListener('DOMContentLoaded', function() {
    // Add ingredient functionality
    const addIngredientBtn = document.getElementById('add-ingredient');
    const ingredientsContainer = document.getElementById('ingredients-container');

    if (addIngredientBtn && ingredientsContainer) {
        addIngredientBtn.addEventListener('click', function() {
            const ingredientItem = document.createElement('div');
            ingredientItem.className = 'ingredient-item';
            ingredientItem.innerHTML = `
                <input type="text" name="ingredients[]" placeholder="Masukkan bahan" required>
                <button type="button" class="btn-remove" onclick="removeIngredient(this)">×</button>
            `;
            ingredientsContainer.appendChild(ingredientItem);
        });
    }

    // Add step functionality
    const addStepBtn = document.getElementById('add-step');
    const stepsContainer = document.getElementById('steps-container');

    if (addStepBtn && stepsContainer) {
        addStepBtn.addEventListener('click', function() {
            const stepItem = document.createElement('div');
            stepItem.className = 'step-item';
            stepItem.innerHTML = `
                <textarea name="steps[]" placeholder="Masukkan langkah" required></textarea>
                <button type="button" class="btn-remove" onclick="removeStep(this)">×</button>
            `;
            stepsContainer.appendChild(stepItem);
        });
    }

    // Form validation for recipe form
    const recipeForm = document.getElementById('recipeForm');
    if (recipeForm) {
        recipeForm.addEventListener('submit', function(e) {
            // Check if there's at least one ingredient
            const ingredients = document.querySelectorAll('input[name="ingredients[]"]');
            const hasValidIngredient = Array.from(ingredients).some(input => input.value.trim() !== '');

            if (!hasValidIngredient) {
                e.preventDefault();
                alert('Harap tambahkan minimal satu bahan!');
                return;
            }

            // Check if there's at least one step
            const steps = document.querySelectorAll('textarea[name="steps[]"]');
            const hasValidStep = Array.from(steps).some(textarea => textarea.value.trim() !== '');

            if (!hasValidStep) {
                e.preventDefault();
                alert('Harap tambahkan minimal satu langkah!');
                return;
            }
        });
    }

    // Password confirmation validation for register form
    const registerForm = document.querySelector('.auth-form');
    const confirmPasswordInput = document.getElementById('confirm_password');
    const passwordInput = document.getElementById('password');

    if (confirmPasswordInput && passwordInput) {
        confirmPasswordInput.addEventListener('input', function() {
            if (passwordInput.value !== confirmPasswordInput.value) {
                confirmPasswordInput.setCustomValidity('Password tidak sama');
            } else {
                confirmPasswordInput.setCustomValidity('');
            }
        });

        passwordInput.addEventListener('input', function() {
            if (confirmPasswordInput.value && passwordInput.value !== confirmPasswordInput.value) {
                confirmPasswordInput.setCustomValidity('Password tidak sama');
            } else {
                confirmPasswordInput.setCustomValidity('');
            }
        });
    }

    // Auto-hide flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(function(message) {
        setTimeout(function() {
            message.style.transition = 'opacity 0.3s ease';
            message.style.opacity = '0';
            setTimeout(function() {
                if (message && message.parentNode) {
                    message.remove();
                }
            }, 300);
        }, 5000);
    });

    // Image preview functionality
    const imageInput = document.getElementById('image');
    if (imageInput) {
        imageInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            const previewContainer = document.getElementById('image-preview-container');

            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    previewContainer.innerHTML = `
                        <img src="${e.target.result}" alt="Preview" class="image-preview">
                    `;
                };
                reader.readAsDataURL(file);
            } else {
                previewContainer.innerHTML = '';
            }
        });
    }

    // Dropdown functionality for recipe actions
    document.addEventListener('click', function(e) {
        // Close all dropdowns when clicking outside
        if (!e.target.closest('.recipe-actions-dropdown')) {
            document.querySelectorAll('.dropdown-menu').forEach(menu => {
                menu.style.display = 'none';
            });
        }
    });
});

// Functions for removing ingredients and steps
function removeIngredient(button) {
    button.parentElement.remove();
}

function removeStep(button) {
    button.parentElement.remove();
}

// Function to toggle dropdown menu
function toggleDropdown(event, dropdownId) {
    event.stopPropagation();
    const dropdown = document.getElementById(dropdownId);
    const isVisible = dropdown.style.display === 'block';

    // Close all other dropdowns
    document.querySelectorAll('.dropdown-menu').forEach(menu => {
        menu.style.display = 'none';
    });

    // Toggle current dropdown
    dropdown.style.display = isVisible ? 'none' : 'block';
}

// Remove ingredient function (updated for better robustness)
function removeIngredient(button) {
    const ingredientItem = button.parentNode;
    const container = ingredientItem.parentNode;

    // Don't remove if it's the only ingredient
    if (container.children.length > 1) {
        ingredientItem.remove();
    } else {
        alert('Harus ada minimal satu bahan!');
    }
}

// Remove step function (updated for better robustness)
function removeStep(button) {
    const stepItem = button.parentNode;
    const container = stepItem.parentNode;

    // Don't remove if it's the only step
    if (container.children.length > 1) {
        stepItem.remove();
    } else {
        alert('Harus ada minimal satu langkah!');
    }
}

// Smooth scrolling for navigation links
document.querySelectorAll('.nav-link').forEach(function(link) {
    link.addEventListener('click', function(e) {
        // Add a subtle animation effect
        this.style.transform = 'scale(0.95)';
        setTimeout(() => {
            this.style.transform = 'scale(1)';
        }, 150);
    });
});

// Enhanced form animations
document.querySelectorAll('input, textarea').forEach(function(field) {
    field.addEventListener('focus', function() {
        this.parentNode.classList.add('focused');
    });

    field.addEventListener('blur', function() {
        this.parentNode.classList.remove('focused');
    });
});

// Image preview functionality for file upload
const imageInput = document.getElementById('image');
const previewContainer = document.getElementById('image-preview-container');

if (imageInput && previewContainer) {
    imageInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        previewContainer.innerHTML = ''; // Clear previous preview

        if (file) {
            // Validate file type
            const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
            if (!validTypes.includes(file.type)) {
                previewContainer.innerHTML = `
                    <div class="image-preview-error">
                        Format file tidak didukung. Gunakan JPG, PNG, GIF, atau WebP.
                    </div>
                `;
                return;
            }

            // Validate file size (max 16MB)
            if (file.size > 16 * 1024 * 1024) {
                previewContainer.innerHTML = `
                    <div class="image-preview-error">
                        File terlalu besar. Maksimal 16MB.
                    </div>
                `;
                return;
            }

            // Create preview
            const reader = new FileReader();
            reader.onload = function(e) {
                previewContainer.innerHTML = `
                    <img src="${e.target.result}" alt="Preview" class="image-preview">
                    <p style="color: #a0a0a0; margin-top: 0.5rem; font-size: 0.9rem;">
                        ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)
                    </p>
                `;
            };
            reader.readAsDataURL(file);
        }
    });
}