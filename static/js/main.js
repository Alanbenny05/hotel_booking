/**
 * Hotel Booking System - Main JavaScript
 */

// ===================================================
// Utility Functions
// ===================================================

/**
 * Calculate the number of nights between two dates
 */
function calculateNights(checkInDate, checkOutDate) {
    if (!checkInDate || !checkOutDate) return 0;
    const one_day = 1000 * 60 * 60 * 24;
    const date1 = new Date(checkInDate);
    const date2 = new Date(checkOutDate);
    const time_difference = date2.getTime() - date1.getTime();
    const days_difference = Math.ceil(time_difference / one_day);
    return days_difference;
}

/**
 * Format currency
 */
function formatCurrency(amount) {
    return '$' + parseFloat(amount).toFixed(2);
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toastHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    const toastContainer = document.createElement('div');
    toastContainer.innerHTML = toastHtml;
    toastContainer.classList.add('position-fixed', 'bottom-0', 'end-0', 'p-3');
    document.body.appendChild(toastContainer);
    
    setTimeout(() => {
        toastContainer.remove();
    }, 3000);
}

// ===================================================
// Date Validation
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    // Set minimum date for check-in inputs to today
    const checkInInputs = document.querySelectorAll('input[name="check_in"]');
    const today = new Date().toISOString().split('T')[0];
    
    checkInInputs.forEach(input => {
        if (input.type === 'date') {
            input.min = today;
        }
    });

    // Disable past dates in datepickers
    document.querySelectorAll('input[type="date"]').forEach(input => {
        if (input.name === 'check_in' && !input.min) {
            input.min = today;
        }
    });
});

// ===================================================
// Booking Form Functionality
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    const checkInInput = document.querySelector('input[name="check_in"]');
    const checkOutInput = document.querySelector('input[name="check_out"]');
    const pricePerNightElement = document.getElementById('pricePerNight');
    const nightsElement = document.getElementById('nights');
    const totalPriceElement = document.getElementById('totalPrice');

    // Function to calculate total
    function updateTotal() {
        if (checkInInput && checkOutInput && checkInInput.value && checkOutInput.value) {
            const nights = calculateNights(checkInInput.value, checkOutInput.value);
            const pricePerNightText = pricePerNightElement ? pricePerNightElement.textContent : '';
            const pricePerNight = parseFloat(pricePerNightText.replace('$', ''));

            if (nights > 0 && !isNaN(pricePerNight)) {
                const total = nights * pricePerNight;
                if (nightsElement) nightsElement.textContent = nights;
                if (totalPriceElement) totalPriceElement.textContent = formatCurrency(total);
            }
        }
    }

    // Update check-out minimum date when check-in changes
    if (checkInInput) {
        checkInInput.addEventListener('change', function() {
            if (checkOutInput) {
                const checkInDate = new Date(this.value);
                const checkOutDate = new Date(checkInDate);
                checkOutDate.setDate(checkOutDate.getDate() + 1);
                checkOutInput.min = checkOutDate.toISOString().split('T')[0];
            }
            updateTotal();
        });
    }

    // Update total when check-out changes
    if (checkOutInput) {
        checkOutInput.addEventListener('change', updateTotal);
    }

    // Calculate total on page load
    updateTotal();
});

// ===================================================
// Star Rating Interactive UI
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    const ratingButtons = document.querySelectorAll('input[name="rating"]');
    const ratingDisplay = document.querySelector('.rating-display');

    ratingButtons.forEach((button) => {
        button.addEventListener('change', function() {
            const rating = this.value;
            // Visual feedback when rating is selected
            if (ratingDisplay) {
                let stars = '';
                for (let i = 0; i < rating; i++) {
                    stars += '<i class="fas fa-star text-warning"></i>';
                }
                ratingDisplay.innerHTML = stars;
            }
        });
    });
});

// ===================================================
// Room Availability AJAX Check
// ===================================================

function checkRoomAvailability(roomId, checkIn, checkOut) {
    if (!checkIn || !checkOut) return;

    const formData = new FormData();
    formData.append('room_id', roomId);
    formData.append('check_in', checkIn);
    formData.append('check_out', checkOut);

    fetch('/api/check-availability/', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.available) {
            showToast('Room is available for selected dates!', 'success');
        } else {
            showToast('Room is not available for selected dates.', 'warning');
        }
    })
    .catch(error => {
        console.error('Error checking availability:', error);
    });
}

// ===================================================
// CSRF Token Helper
// ===================================================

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

// ===================================================
// Form Validation Feedback
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    // Bootstrap form validation
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
});

// ===================================================
// Smooth Scroll to Booking Form
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    const bookingLinks = document.querySelectorAll('a[href="#booking"]');
    
    bookingLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const bookingSection = document.querySelector('#booking');
            if (bookingSection) {
                bookingSection.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
});

// ===================================================
// Navbar Active Link Highlighting
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    const currentLocation = location.pathname;
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');

    navLinks.forEach(link => {
        let href = link.getAttribute('href');
        
        if (href && href !== '#' && currentLocation.includes(href)) {
            link.classList.add('active');
        }
    });
});

// ===================================================
// Image Lazy Loading
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    if ('IntersectionObserver' in window) {
        const images = document.querySelectorAll('img[data-src]');
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                    imageObserver.unobserve(img);
                }
            });
        });

        images.forEach(img => imageObserver.observe(img));
    }
});

// ===================================================
// Dropdown Menu Enhancement
// ===================================================

document.addEventListener('DOMContentLoaded', function() {
    const dropdowns = document.querySelectorAll('.dropdown');
    
    dropdowns.forEach(dropdown => {
        dropdown.addEventListener('show.bs.dropdown', function() {
            this.classList.add('show');
        });

        dropdown.addEventListener('hide.bs.dropdown', function() {
            this.classList.remove('show');
        });
    });
});

// ===================================================
// Local Storage for Form Data
// ===================================================

// Save form data to localStorage before submitting
document.addEventListener('DOMContentLoaded', function() {
    const bookingForms = document.querySelectorAll('#bookingForm');
    
    bookingForms.forEach(form => {
        // Load saved data
        const savedData = localStorage.getItem('bookingFormData');
        if (savedData) {
            const data = JSON.parse(savedData);
            Object.keys(data).forEach(key => {
                const field = form.querySelector(`[name="${key}"]`);
                if (field) {
                    field.value = data[key];
                }
            });
        }

        // Save data on change
        form.querySelectorAll('input, select, textarea').forEach(field => {
            field.addEventListener('change', function() {
                const formData = new FormData(form);
                const data = Object.fromEntries(formData);
                localStorage.setItem('bookingFormData', JSON.stringify(data));
            });
        });

        // Clear saved data on submit
        form.addEventListener('submit', function() {
            localStorage.removeItem('bookingFormData');
        });
    });
});

// ===================================================
// Page Loading Animation
// ===================================================

window.addEventListener('load', function() {
    // Remove loading spinner if exists
    const loader = document.querySelector('.loader');
    if (loader) {
        loader.style.display = 'none';
    }

    // Fade in content
    document.body.style.opacity = '1';
});

// ===================================================
// Console Log Styling (for development)
// ===================================================

if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    console.log(
        '%cHotel Booking System',
        'color: #1a2a4a; font-size: 20px; font-weight: bold;'
    );
    console.log(
        '%cBuilt with Django & Bootstrap',
        'color: #c9a84c; font-size: 14px;'
    );
}
