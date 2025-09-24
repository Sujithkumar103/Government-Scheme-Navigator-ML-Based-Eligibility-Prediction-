/**
 * Authentication-related JavaScript functionality
 * For Indian Government Schemes Finder
 */

document.addEventListener('DOMContentLoaded', function() {
    // Common form validations
    setupFormValidations();
    
    // Enable password strength meter
    setupPasswordStrengthMeter();
    
    // Mobile number formatting
    setupMobileNumberInput();
    
    // Aadhar number formatting
    setupAadharNumberInput();
    
    // OTP input enhancements
    setupOTPInput();
});

/**
 * Set up form validations
 */
function setupFormValidations() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            form.classList.add('was-validated');
            
            // Check password confirmation if present
            const password = form.querySelector('input[name="password"]');
            const confirmPassword = form.querySelector('input[name="confirm_password"]');
            
            if (password && confirmPassword) {
                if (password.value !== confirmPassword.value) {
                    confirmPassword.setCustomValidity('Passwords do not match');
                    event.preventDefault();
                } else {
                    confirmPassword.setCustomValidity('');
                }
            }
        }, false);
    });
}

/**
 * Set up password strength meter
 */
function setupPasswordStrengthMeter() {
    const passwordInputs = document.querySelectorAll('input[type="password"][name="password"], input[type="password"][name="new_password"]');
    
    passwordInputs.forEach(passwordInput => {
        if (!passwordInput) return;
        
        // Create strength meter elements if they don't exist
        if (!passwordInput.nextElementSibling || !passwordInput.nextElementSibling.classList.contains('progress')) {
            const strengthIndicator = document.createElement('div');
            strengthIndicator.className = 'progress mt-2';
            strengthIndicator.style.height = '5px';
            strengthIndicator.innerHTML = '<div class="progress-bar" role="progressbar" style="width: 0%"></div>';
            
            passwordInput.parentNode.insertBefore(strengthIndicator, passwordInput.nextSibling);
        }
        
        const progressBar = passwordInput.nextElementSibling.querySelector('.progress-bar');
        
        passwordInput.addEventListener('input', function() {
            // Password strength calculation
            let strength = 0;
            
            // Basic length check
            if (this.value.length >= 8) strength += 25;
            
            // Complexity checks
            if (this.value.match(/[A-Z]/)) strength += 25;  // Has uppercase
            if (this.value.match(/[0-9]/)) strength += 25;  // Has number
            if (this.value.match(/[^A-Za-z0-9]/)) strength += 25;  // Has special character
            
            // Update progress bar
            progressBar.style.width = strength + '%';
            
            // Update class based on strength
            if (strength < 50) {
                progressBar.className = 'progress-bar bg-danger';
                this.setAttribute('data-strength', 'weak');
            } else if (strength < 75) {
                progressBar.className = 'progress-bar bg-warning';
                this.setAttribute('data-strength', 'medium');
            } else {
                progressBar.className = 'progress-bar bg-success';
                this.setAttribute('data-strength', 'strong');
            }
        });
    });
}

/**
 * Set up mobile number input formatting
 */
function setupMobileNumberInput() {
    const mobileInputs = document.querySelectorAll('input[name="mobile"]');
    
    mobileInputs.forEach(input => {
        if (!input) return;
        
        input.addEventListener('input', function() {
            // Remove non-digits
            this.value = this.value.replace(/[^0-9]/g, '');
            
            // Limit to 10 digits
            if (this.value.length > 10) {
                this.value = this.value.slice(0, 10);
            }
            
            // Validate format
            if (this.value.length === 10) {
                // Valid Indian mobile number format check (starts with 6-9)
                if (/^[6-9]\d{9}$/.test(this.value)) {
                    this.classList.remove('is-invalid');
                    this.classList.add('is-valid');
                } else {
                    this.classList.remove('is-valid');
                    this.classList.add('is-invalid');
                }
            } else if (this.value.length > 0) {
                this.classList.remove('is-valid');
                this.classList.add('is-invalid');
            } else {
                this.classList.remove('is-valid');
                this.classList.remove('is-invalid');
            }
        });
    });
}

/**
 * Set up Aadhar number input formatting
 */
function setupAadharNumberInput() {
    const aadharInputs = document.querySelectorAll('input[name="aadhar_number"]');
    
    aadharInputs.forEach(input => {
        if (!input) return;
        
        input.addEventListener('input', function() {
            // Remove non-digits
            this.value = this.value.replace(/[^0-9]/g, '');
            
            // Limit to 12 digits
            if (this.value.length > 12) {
                this.value = this.value.slice(0, 12);
            }
            
            // Validate format
            if (this.value.length === 12) {
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
            } else if (this.value.length > 0) {
                this.classList.remove('is-valid');
                this.classList.add('is-invalid');
            } else {
                this.classList.remove('is-valid');
                this.classList.remove('is-invalid');
            }
        });
    });
}

/**
 * Set up OTP input enhancements
 */
function setupOTPInput() {
    const otpInputs = document.querySelectorAll('input[name="otp"]');
    
    otpInputs.forEach(input => {
        if (!input) return;
        
        // Apply formatting
        input.addEventListener('input', function() {
            // Remove non-digits
            this.value = this.value.replace(/[^0-9]/g, '');
            
            // Limit to 6 digits
            if (this.value.length > 6) {
                this.value = this.value.slice(0, 6);
            }
        });
        
        // Auto-submit when 6 digits are entered
        input.addEventListener('keyup', function() {
            if (this.value.length === 6) {
                const form = this.closest('form');
                if (form && !form.classList.contains('submitting')) {
                    form.classList.add('submitting');
                    
                    // Add visual feedback before submitting
                    this.classList.add('is-valid');
                    
                    // Short delay to show the validation state
                    setTimeout(() => {
                        form.submit();
                    }, 300);
                }
            }
        });
        
        // Focus the OTP input when the page loads
        if (window.location.href.includes('verify-mobile') && input.value.length === 0) {
            input.focus();
        }
    });
}

/**
 * Timer for OTP resend countdown
 * 
 * @param {number} duration - Countdown duration in seconds
 * @param {string} displayElementId - ID of element to display the countdown
 * @param {string} resendButtonId - ID of the resend button
 */
function startOtpResendTimer(duration, displayElementId, resendButtonId) {
    let timer = duration;
    const display = document.getElementById(displayElementId);
    const resendButton = document.getElementById(resendButtonId);
    
    if (!display || !resendButton) return;
    
    // Disable the resend button initially
    resendButton.disabled = true;
    
    const interval = setInterval(function() {
        const minutes = Math.floor(timer / 60);
        const seconds = timer % 60;
        
        display.textContent = minutes + ":" + (seconds < 10 ? "0" + seconds : seconds);
        
        if (--timer < 0) {
            clearInterval(interval);
            display.textContent = "0:00";
            resendButton.disabled = false;
        }
    }, 1000);
}

/**
 * Toggle password visibility
 * 
 * @param {string} inputId - ID of the password input field
 * @param {string} toggleId - ID of the toggle button/icon
 */
function togglePasswordVisibility(inputId, toggleId) {
    const passwordInput = document.getElementById(inputId);
    const toggleButton = document.getElementById(toggleId);
    
    if (!passwordInput || !toggleButton) return;
    
    toggleButton.addEventListener('click', function() {
        const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
        passwordInput.setAttribute('type', type);
        
        // Toggle icon
        if (type === 'password') {
            this.innerHTML = '<i class="fas fa-eye"></i>';
            this.setAttribute('title', 'Show password');
        } else {
            this.innerHTML = '<i class="fas fa-eye-slash"></i>';
            this.setAttribute('title', 'Hide password');
        }
    });
}
