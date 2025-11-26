// Set the current year in footer
document.getElementById('year').textContent = new Date().getFullYear();

// Smooth Scroll for all navigation links - EXACT IMPLEMENTATION
document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      const target = this.getAttribute('href');
      if (target === '#' || !target) return;
      
      e.preventDefault();
      const element = document.querySelector(target);
      if (element) {
        const navHeight = 80;
        const elementPosition = element.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.scrollY - navHeight;
        
        window.scrollTo({
          top: offsetPosition,
          behavior: 'smooth'
        });
        
        history.pushState(null, null, target);
      }
    });
  });
});

// Countdown Timer for Registration Deadline
(function(){
  const display = document.getElementById('whyTimer');
  if(!display) return;
  // Get the target date
  const end = new Date('2025-11-22T23:59:59').getTime();
   
  // Get the current date and time
  const now = new Date().getTime();

  // Check if the target date is in the past
  if (now > end) {
    display.textContent = 'Registration Closed';
    return; // Stop the function
  }

  // If the target date is in the future, set up the interval
  function fmt(n){ return String(n).padStart(2,'0'); }
   
  function tick(){
    const rightNow = new Date().getTime();
    let diff = end - rightNow;

    if(diff <= 0){
      display.textContent = 'Registration Closed';
      clearInterval(timerInterval); // Stop the interval
      return;
    }

    const days = Math.floor(diff / (1000*60*60*24));
    diff -= days*(1000*60*60*24);
    const hours = Math.floor(diff / (1000*60*60));
    diff -= hours*(1000*60*60);
    const mins = Math.floor(diff / (1000*60));
    diff -= mins*(1000*60);
    const secs = Math.floor(diff / 1000);
    
    display.textContent = `${days}d ${fmt(hours)}h ${fmt(mins)}m ${fmt(secs)}s`;
  }
   
  tick(); // Run once immediately
  const timerInterval = setInterval(tick, 1000); // Update every second
})();

// Scroll Animation Observer
try {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target); // Stop observing once it's visible
      }
    });
  }, {
    threshold: 0.1 // Triggers when 10% of the element is in view
  });

  // Select all elements to animate
  const sectionsToAnimate = document.querySelectorAll('.scroll-animate');
  sectionsToAnimate.forEach((section) => {
    observer.observe(section);
  });
} catch (e) {
  console.error('IntersectionObserver is not supported by this browser.');
  // Fallback for old browsers: just show everything
  const sectionsToAnimate = document.querySelectorAll('.scroll-animate');
  sectionsToAnimate.forEach((section) => {
    section.classList.add('is-visible');
  });
}

// Registration Form Handling
const mainForm = document.getElementById('mainRegForm');
const preview = document.getElementById('preview');
const formMsg = document.getElementById('formMsg');
const clearBtn = document.getElementById('clearBtn');

const teamSizeSelect = document.getElementById('teamSize');
const memberInputsContainer = document.getElementById('memberInputsContainer');

const submitBtn = document.getElementById('submitBtn'); 
const formActions = document.querySelector('.form-actions');
const agreeCheckbox = document.getElementById('agree');

function generateMemberInputs() {
  const size = parseInt(teamSizeSelect.value, 10);
  memberInputsContainer.innerHTML = ''; 
   
  for (let i = 1; i <= size; i++) { 
    const label = (i === 1) ? 'Member 1 (Team Lead)' : `Member ${i}`;
    
    const memberGroup = document.createElement('div');
    memberGroup.className = 'form-group';
    memberGroup.innerHTML = `<label>${label}</label>`;
    
    const grid = document.createElement('div');
    grid.className = 'member-detail-grid';
    
    // Create the 4 inputs for each member
    grid.innerHTML = `
      <div class="form-group member-name-field">
        <label for="member${i}_name">Name *</label>
        <input type="text" id="member${i}_name" class="input member-input" placeholder="Full name" required>
      </div>
      <div class="form-group">
        <label for="member${i}_contact">Contact No. *</label>
        <input type="text" id="member${i}_contact" class="input member-input" placeholder="+91 XXXXXXXXXX" required>
      </div>
      <div class="form-group">
        <label for="member${i}_email">Email ID *</label>
        <input type="email" id="member${i}_email" class="input member-input" placeholder="member@domain.com" required>
      </div>
      <div class="form-group member-name-field">
        <label for="member${i}_github">GitHub Profile Link</label>
        <input type="url" id="member${i}_github" class="input member-input" placeholder="https://github.com/username">
      </div>
    `;
    
    memberGroup.appendChild(grid);
    memberInputsContainer.appendChild(memberGroup);
  }
   
  document.querySelectorAll('.member-input').forEach(input => {
    input.addEventListener('input', updatePreview);
  });
  updatePreview();
}


function updatePreview(){
  const team = document.getElementById('teamName').value.trim();
  const university = document.getElementById('universityName').value.trim();
  const teamSize = teamSizeSelect.value;
   
  const memberInputs = document.querySelectorAll('.member-input[id$="_name"]'); 
  let memberList = [];
  memberInputs.forEach(input => {
    const val = input.value.trim();
    if (val) {
      memberList.push(val);
    }
  });
   
  // Get lead info from Member 1 fields
  const leadEmailEl = document.getElementById('member1_email');
  const leadPhoneEl = document.getElementById('member1_contact');
  const leadEmail = leadEmailEl ? leadEmailEl.value.trim() : '';
  const leadPhone = leadPhoneEl ? leadPhoneEl.value.trim() : '';
   
  const cat = 'Student';
   
  const abs = document.getElementById('abstract').value.trim();
   
  if(preview){
    preview.innerHTML = `
      <strong>Team:</strong> ${team || '—'}<br>
      <strong>University:</strong> ${university || '—'}<br>
      <strong>Members (${teamSize}):</strong> ${memberList.length > 0 ? memberList.join(', ') : '—'}<br>
      <strong>Lead Contact:</strong> ${leadEmail || '—'} ${leadPhone?('| '+leadPhone):''}<br>
      <strong>Category:</strong> ${cat}<br>
      <strong>Abstract:</strong><div class="preview-abstract">${abs ? (abs.length>250?abs.slice(0,250)+'...':abs) : '—'}</div>
    `;
  }
}

['teamName','universityName','teamSize','abstract'].forEach(id=>{
  const el = document.getElementById(id);
  if(el) el.addEventListener('input', updatePreview);
});
teamSizeSelect.addEventListener('input', generateMemberInputs);


if(clearBtn){
  clearBtn.addEventListener('click', ()=>{
    ['teamName','universityName','abstract'].forEach(id=>{ const e=document.getElementById(id); if(e) e.value=''; });
    
    const sizeEl = document.getElementById('teamSize'); if(sizeEl) sizeEl.value='2';
    
    generateMemberInputs();
    
    if (formActions) formActions.style.display = 'flex';
    if (agreeCheckbox) agreeCheckbox.checked = false;
    if (submitBtn) submitBtn.disabled = true;

    if(formMsg) {
      formMsg.textContent='Form cleared.';
      formMsg.style.color = '#ffffff'; 
    }
    updatePreview();
  });
}

if (agreeCheckbox) {
  agreeCheckbox.addEventListener('input', () => {
    if (submitBtn) {
      submitBtn.disabled = !agreeCheckbox.checked;
    }
  });
}

if(mainForm){
  mainForm.addEventListener('submit', async (e)=>{
    e.preventDefault(); 
    
    // --- Custom Validation ---
    
    // 1. Check abstract word count
    const abs = (document.getElementById('abstract')?.value || '').trim();
    // Split by spaces to count words
    const wordCount = abs === '' ? 0 : abs.split(/\s+/).length;

    if(wordCount < 150){ 
      if(formMsg) { 
        formMsg.style.color='#ff6b6b'; 
        formMsg.textContent = `Idea abstract is too short. Current: ${wordCount} words. (Min: 150 words).`; 
      }
      document.getElementById('abstract').focus();
      return; 
    }
    
    // 2. Check all *required* dynamic member inputs
    const memberInputs = document.querySelectorAll('.member-input[required]');
    let allMembersFilled = true;
    for (const input of memberInputs) {
      if (input.value.trim() === '') {
        allMembersFilled = false;
        input.focus(); 
        break;
      }
    }
    
    if (!allMembersFilled) {
       if(formMsg) { 
        formMsg.style.color='#ff6b6b'; 
        formMsg.textContent = 'Please fill in all member details (Name, Contact, Email).'; 
      }
      return;
    }
    // --- End of Validation ---

    // Collect form data
    const teamName = document.getElementById('teamName').value.trim();
    const universityName = document.getElementById('universityName').value.trim();
    const teamSize = parseInt(teamSizeSelect.value, 10);
    const abstract = abs;
    
    // Collect member details
    const teamMembers = [];
    for (let i = 1; i <= teamSize; i++) {
      const name = document.getElementById(`member${i}_name`)?.value.trim() || '';
      const contact = document.getElementById(`member${i}_contact`)?.value.trim() || '';
      const email = document.getElementById(`member${i}_email`)?.value.trim() || '';
      const github = document.getElementById(`member${i}_github`)?.value.trim() || '';
      
      teamMembers.push({
        name,
        contact,
        email,
        github
      });
    }
    
    // Lead info is from first member
    const leadName = teamMembers[0]?.name || '';
    const leadEmail = teamMembers[0]?.email || '';
    const leadPhone = teamMembers[0]?.contact || '';
    
    // Calculate payment amount (₹300 per person)
    const paymentAmount = teamSize * 300;
    
    // Prepare data for backend
    const registrationData = {
      teamName,
      universityName,
      teamSize,
      leadName,
      leadEmail,
      leadPhone,
      teamMembers: JSON.stringify(teamMembers),
      abstract,
      category: 'student',
      paymentAmount
    };

    // Show processing message
    if(formMsg) { 
      formMsg.style.color='var(--muted)'; 
      formMsg.textContent = 'Processing registration...'; 
    }
    
    try {
      // Submit to backend
      const response = await fetch('http://localhost:5000/api/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(registrationData)
      });
      
      const result = await response.json();
      
      if (response.ok && result.success) {
        // Success - store registration data for payment page
        sessionStorage.setItem('registrationData', JSON.stringify({
          registration_id: result.registration_id,
          teamName,
          leadEmail,
          leadName,
          leadPhone: leadPhone,
          teamSize,
          paymentAmount,
          universityName
        }));
        
        // Show success message
        if(formMsg) { 
          formMsg.style.color='#7bff9f'; 
          formMsg.textContent = 'Registration successful! Redirecting to payment...'; 
        }
        
        // Hide buttons
        if (formActions) {
          formActions.style.display = 'none';
        }
        
        // Redirect to payment page
        setTimeout(() => {
          window.location.href = "payment.html"; 
        }, 1500);
        
      } else {
        // Error from backend
        if(formMsg) { 
          formMsg.style.color='#ff6b6b'; 
          formMsg.textContent = result.error || 'Registration failed. Please try again.'; 
        }
      }
      
    } catch (error) {
      console.error('Registration error:', error);
      if(formMsg) { 
        formMsg.style.color='#ff6b6b'; 
        formMsg.textContent = 'Network error. Please check your connection and try again.'; 
      }
    }
  });
}

// Initial setup on page load
updatePreview();
generateMemberInputs(); 

/* Mobile Navigation Toggle Script */
try {
  const navToggle = document.getElementById('navToggle');
  const navLinks = document.getElementById('navLinks');

  if (navToggle && navLinks) {
    navToggle.addEventListener('click', () => {
      navToggle.classList.toggle('is-open');
      navLinks.classList.toggle('is-open');
    });
  }
} catch (e) {
  console.error('Error with mobile nav: ', e);
}
