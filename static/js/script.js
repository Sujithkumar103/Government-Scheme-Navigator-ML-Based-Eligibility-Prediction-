document.addEventListener('DOMContentLoaded', function() {
    // Form validation
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            form.classList.add('was-validated');
        }, false);
    });

    // Calculate age from date of birth
    const dobInput = document.getElementById('dob');
    const ageInput = document.getElementById('age');
    
    if(dobInput && ageInput) {
        dobInput.addEventListener('change', function() {
            if(this.value) {
                const dob = new Date(this.value);
                const today = new Date();
                let age = today.getFullYear() - dob.getFullYear();
                const monthDiff = today.getMonth() - dob.getMonth();
                
                if(monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
                    age--;
                }
                
                ageInput.value = age;
            }
        });
    }
    
    // Mobile number validation - only allow numbers
    const mobileInput = document.getElementById('mobile');
    if(mobileInput) {
        mobileInput.addEventListener('input', function() {
            this.value = this.value.replace(/[^0-9]/g, '');
            
            // Limit to 10 digits
            if(this.value.length > 10) {
                this.value = this.value.slice(0, 10);
            }
        });
    }
    
    // Language selector
    const languageLinks = document.querySelectorAll('[data-bs-toggle="dropdown"] + .dropdown-menu .dropdown-item');
    languageLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            // Remove active class from all language links
            languageLinks.forEach(l => l.classList.remove('active'));
            // Add active class to clicked link
            this.classList.add('active');
        });
    });

    // Scheme type cards hover effect
    const schemeTypeCards = document.querySelectorAll('.scheme-type-card');
    if (schemeTypeCards) {
        schemeTypeCards.forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.classList.add('shadow');
                this.style.transform = 'translateY(-5px)';
                this.style.transition = 'all 0.3s ease';
            });
            
            card.addEventListener('mouseleave', function() {
                this.classList.remove('shadow');
                this.style.transform = 'translateY(0)';
            });
        });
    }
});
