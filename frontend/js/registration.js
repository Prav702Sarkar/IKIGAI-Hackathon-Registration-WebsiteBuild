class RegistrationForm {
    constructor() {
        this.form = document.getElementById('registrationForm');
        this.messageDiv = document.getElementById('formMsg');
        this.init();
    }

    init() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        
        // Generate member input fields on team size change
        const teamSizeSelect = document.getElementById('teamSize');
        if (teamSizeSelect) {
            teamSizeSelect.addEventListener('change', () => this.generateMemberInputs());
            // Generate initial fields
            this.generateMemberInputs();
        }
        
        // Add character counter for abstract
        const abstract = document.getElementById('abstract');
        if (abstract) {
            abstract.addEventListener('input', this.updateCharacterCount.bind(this));
        }

        // Enable/disable submit button based on checkbox
        const agreeCheckbox = document.getElementById('agree');
        const submitBtn = document.getElementById('submitBtn');
        if (agreeCheckbox && submitBtn) {
            agreeCheckbox.addEventListener('change', () => {
                submitBtn.disabled = !agreeCheckbox.checked;
            });
        }

        // Clear button functionality
        const clearBtn = document.getElementById('clearBtn');
        if (clearBtn) {
            clearBtn.addEventListener('click', () => {
                this.form.reset();
                this.generateMemberInputs();
                submitBtn.disabled = true;
            });
        }
    }

    generateMemberInputs() {
        const teamSize = parseInt(document.getElementById('teamSize').value) || 2;
        const container = document.getElementById('memberInputsContainer');
        
        if (!container) return;
        
        container.innerHTML = '';
        
        for (let i = 1; i <= teamSize; i++) {
            const memberDiv = document.createElement('div');
            memberDiv.className = 'member-input-group';
            memberDiv.innerHTML = `
                <h5 style="color: var(--accent-2); margin-bottom: 12px; font-size: 0.95rem;">Member ${i} Details</h5>
                <div class="form-group-grid" style="grid-template-columns: 1fr 1fr;">
                    <div class="form-group">
                        <label for="member${i}Name">Full Name *</label>
                        <input class="input" id="member${i}Name" type="text" placeholder="Full name" required>
                    </div>
                    <div class="form-group">
                        <label for="member${i}Contact">Phone Number *</label>
                        <input class="input" id="member${i}Contact" type="tel" placeholder="10-digit phone" pattern="[0-9]{10}" required>
                    </div>
                </div>
                <div class="form-group-grid" style="grid-template-columns: 1fr 1fr;">
                    <div class="form-group">
                        <label for="member${i}Email">Email Address *</label>
                        <input class="input" id="member${i}Email" type="email" placeholder="email@example.com" required>
                    </div>
                    <div class="form-group">
                        <label for="member${i}Github">GitHub Profile *</label>
                        <input class="input" id="member${i}Github" type="url" placeholder="https://github.com/username" required>
                    </div>
                </div>
            `;
            container.appendChild(memberDiv);
        }
    }

    updateCharacterCount() {
        const abstract = document.getElementById('abstract');
        const text = abstract.value.trim();
        const wordCount = text.split(/\s+/).filter(word => word.length > 0).length;
        const counter = document.getElementById('charCount') || this.createCharacterCounter();
        counter.textContent = `${wordCount} words (150-300 words required)`;
        
        if (wordCount < 150) {
            counter.style.color = 'var(--warning-color)';
        } else if (wordCount > 300) {
            counter.style.color = 'var(--warning-color)';
        } else {
            counter.style.color = 'var(--success-color)';
        }
    }

    createCharacterCounter() {
        const counter = document.createElement('div');
        counter.id = 'charCount';
        counter.style.fontSize = '0.8rem';
        counter.style.marginTop = '5px';
        document.getElementById('abstract').parentNode.appendChild(counter);
        return counter;
    }

    async handleSubmit(e) {
        e.preventDefault();
        
        const submitBtn = this.form.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        
        // Validate form
        if (!this.validateForm()) {
            return;
        }

        // Disable submit button
        submitBtn.disabled = true;
        submitBtn.textContent = 'Registering...';

        try {
            const formData = this.getFormData();
            
            const response = await fetch('/api/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            const result = await response.json();

            if (response.ok) {
                this.showSuccess('Registration successful! Redirecting to payment...');
                
                // Store registration details for payment
                if (result.redirect_url) {
                    // Save complete registration data to sessionStorage for payment page
                    const registrationData = {
                        registrationId: result.registration_id,
                        teamName: result.team_name || formData.teamName,
                        leadName: formData.leadName,
                        leadEmail: formData.leadEmail,
                        teamSize: formData.teamSize,
                        paymentAmount: result.payment_amount
                    };
                    sessionStorage.setItem('registrationData', JSON.stringify(registrationData));
                    
                    // Redirect to payment page
                    setTimeout(() => {
                        window.location.href = result.redirect_url;
                    }, 1500);
                } else {
                    // Fallback
                    window.location.href = '/thank-you';
                }
                
            } else {
                this.showError(result.error || 'Registration failed. Please try again.');
            }

        } catch (error) {
            console.error('Registration error:', error);
            this.showError('Network error. Please check your connection and try again.');
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
        }
    }

    getFormData() {
        const teamSize = parseInt(document.getElementById('teamSize').value) || 0;
        const paymentAmount = teamSize * 300;
        
        // Collect all team members data
        const teamMembers = [];
        for (let i = 1; i <= teamSize; i++) {
            const member = {
                name: document.getElementById(`member${i}Name`)?.value.trim() || '',
                contact: document.getElementById(`member${i}Contact`)?.value.trim() || '',
                email: document.getElementById(`member${i}Email`)?.value.trim() || '',
                github: document.getElementById(`member${i}Github`)?.value.trim() || ''
            };
            teamMembers.push(member);
        }

        // First member is the team lead
        const leadMember = teamMembers[0] || {};
        
        return {
            teamName: document.getElementById('teamName').value.trim(),
            leadName: leadMember.name,
            leadEmail: leadMember.email,
            leadPhone: leadMember.contact,
            universityName: document.getElementById('universityName').value.trim(),
            teamSize: teamSize,
            teamMembers: JSON.stringify(teamMembers),
            abstract: document.getElementById('abstract').value.trim(),
            paymentAmount: paymentAmount
        };
    }

    validateForm() {
        const formData = this.getFormData();
        
        // Check team name and university
        if (!formData.teamName) {
            this.showError('Please enter your team name');
            return false;
        }
        if (!formData.universityName) {
            this.showError('Please enter your university name');
            return false;
        }
        
        // Validate team size
        if (!formData.teamSize || formData.teamSize < 2 || formData.teamSize > 4) {
            this.showError('Please select a valid team size (2-4 members)');
            return false;
        }

        // Validate all team member fields
        const teamMembers = JSON.parse(formData.teamMembers);
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        const phoneRegex = /^[0-9]{10}$/;
        
        for (let i = 0; i < teamMembers.length; i++) {
            const member = teamMembers[i];
            const memberNum = i + 1;
            
            if (!member.name) {
                this.showError(`Please enter name for Member ${memberNum}`);
                return false;
            }
            if (!member.contact || !phoneRegex.test(member.contact)) {
                this.showError(`Please enter valid 10-digit phone number for Member ${memberNum}`);
                return false;
            }
            if (!member.email || !emailRegex.test(member.email)) {
                this.showError(`Please enter valid email address for Member ${memberNum}`);
                return false;
            }
            if (!member.github || !member.github.startsWith('http')) {
                this.showError(`Please enter valid GitHub profile URL for Member ${memberNum}`);
                return false;
            }
        }

        // Validate abstract word count (150-300 words)
        const wordCount = formData.abstract.trim().split(/\s+/).filter(word => word.length > 0).length;
        if (wordCount < 150) {
            this.showError(`Idea abstract is too short. Required: 150-300 words. Current: ${wordCount} words`);
            return false;
        }
        if (wordCount > 300) {
            this.showError(`Idea abstract is too long. Required: 150-300 words. Current: ${wordCount} words`);
            return false;
        }

        // Check terms agreement
        if (!document.getElementById('agree').checked) {
            this.showError('Please confirm that the information provided is accurate');
            return false;
        }

        return true;
    }

    showSuccess(message) {
        this.messageDiv.innerHTML = `<div style="color: var(--success-color); padding: 10px; background: rgba(123, 255, 159, 0.1); border-radius: 5px;">✅ ${message}</div>`;
    }

    showError(message) {
        this.messageDiv.innerHTML = `<div style="color: var(--warning-color); padding: 10px; background: rgba(255, 107, 107, 0.1); border-radius: 5px;">❌ ${message}</div>`;
    }
}

// Initialize registration form when page loads
document.addEventListener('DOMContentLoaded', () => {
    new RegistrationForm();
});