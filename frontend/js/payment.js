// UPI Payment Proof Handler
document.addEventListener('DOMContentLoaded', () => {
  // Get registration data from sessionStorage (set by registration page)
  const regData = JSON.parse(sessionStorage.getItem('registrationData') || '{}');
  
  if (!regData.teamName) {
    // Redirect to registration if no data found
    console.warn('No registration data found - redirecting to registration page');
    window.location.href = '/';
    return;
  }
  
  // Calculate payment
  const teamSize = parseInt(regData.teamSize) || 3;
  const perHeadFee = 300; // Updated fee per person
  const totalAmount = teamSize * perHeadFee;
  
  // Update summary
  document.getElementById('summaryTeamName').textContent = regData.teamName;
  document.getElementById('summaryLeadName').textContent = regData.leadName;
  document.getElementById('summaryEmail').textContent = regData.leadEmail;
  document.getElementById('summaryTeamSize').textContent = teamSize + ' members';
  document.getElementById('totalPayment').textContent = totalAmount;
  
  // Update instruction amount if element exists
  const instructionAmountEl = document.getElementById('instructionAmount');
  if (instructionAmountEl) {
    instructionAmountEl.textContent = totalAmount;
  }
  
  // Update QR code amount display
  if (typeof updateQRAmount === 'function') {
    updateQRAmount(totalAmount);
  }
  
  // Handle payment proof form submission
  const form = document.getElementById('paymentProofForm');
  const submitBtn = document.getElementById('submitBtn');
  const statusDiv = document.getElementById('paymentStatus');
  const verificationInfo = document.getElementById('verificationInfo');
  
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const upiTransactionId = document.getElementById('upiTransactionId').value.trim();
    const screenshotFile = document.getElementById('paymentScreenshot').files[0];
    
    // Validation - only transaction ID is required
    if (!upiTransactionId) {
      statusDiv.innerHTML = '<p style="color: #ff6b6b; background: rgba(255,107,107,0.1); padding: 15px; border-radius: 8px;">⚠️ Please enter UPI Transaction ID</p>';
      return;
    }
    
    // Validate file size only if screenshot is provided
    if (screenshotFile && screenshotFile.size > 5 * 1024 * 1024) {
      statusDiv.innerHTML = '<p style="color: #ff6b6b; background: rgba(255,107,107,0.1); padding: 15px; border-radius: 8px;">⚠️ File size must be less than 5MB</p>';
      return;
    }
    
    // Show appropriate message based on screenshot availability
    const hasScreenshot = screenshotFile && screenshotFile.name;
    if (!hasScreenshot) {
      const confirmProceed = confirm('⚠️ No screenshot uploaded.\n\nYour payment will require manual verification by our team.\n\nDo you want to proceed?');
      if (!confirmProceed) {
        return;
      }
    }
    
    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Processing...';
    statusDiv.innerHTML = '<p style="color: var(--muted); background: rgba(123,97,255,0.1); padding: 15px; border-radius: 8px;">🔄 Submitting payment proof...</p>';
    
    try {
      // Get registration ID from stored data (already registered)
      const registrationId = regData.registrationId;
      
      if (!registrationId) {
        throw new Error('Registration ID not found. Please register again.');
      }
      
      // Upload payment proof with OCR verification (if screenshot provided)
      if (hasScreenshot) {
        statusDiv.innerHTML = '<p style="color: var(--secondary-color); background: rgba(94,231,223,0.1); padding: 15px; border-radius: 8px;">🔍 Verifying payment screenshot with AI...</p>';
      } else {
        statusDiv.innerHTML = '<p style="color: var(--secondary-color); background: rgba(94,231,223,0.1); padding: 15px; border-radius: 8px;">📝 Submitting payment for manual verification...</p>';
      }
      
      // Create FormData for file upload
      const formData = new FormData();
      if (hasScreenshot) {
        formData.append('screenshot', screenshotFile);
      }
      formData.append('registration_id', registrationId);
      formData.append('transaction_id', upiTransactionId);
      
      // Submit payment verification with screenshot
      const paymentResponse = await fetch('/api/payment-success', {
        method: 'POST',
        body: formData  // Send as multipart/form-data for file upload
      });
      
      const paymentResult = await paymentResponse.json();
      
      // Check if payment was successful
      if (!paymentResponse.ok) {
        throw new Error(paymentResult.error || 'Payment submission failed');
      }
      
      if (paymentResult.status === 'success' && paymentResult.verification_status === 'completed') {
        // Auto-verified by OCR - instant approval
        verificationInfo.style.display = 'block';
        statusDiv.innerHTML = `
          <div style="background: linear-gradient(135deg, rgba(123,255,159,0.1), rgba(94,231,223,0.1)); padding: 25px; border-radius: 12px; border: 2px solid #7bff9f;">
            <h3 style="color: #7bff9f; margin-top: 0;">✅ Payment Verified Automatically!</h3>
            <p style="margin: 15px 0; color: #ccc;">
              <strong>Transaction ID:</strong> ${upiTransactionId}<br>
              <strong>Amount:</strong> ₹${totalAmount}<br>
              <strong>Status:</strong> ✓ Auto-Verified via AI OCR
            </p>
            <p style="margin: 15px 0; color: #7bff9f; font-size: 0.95rem;">
              🎉 Your payment has been verified instantly using AI-powered OCR technology!
            </p>
            <p style="margin: 15px 0; color: #999; font-size: 0.95rem;">
              Your registration has been recorded. Selected teams will be contacted via email by our team.
            </p>
            <p style="color: var(--secondary-color); font-size: 0.9rem; margin-top: 20px;">
              🔄 Redirecting to System Check in <span id="countdown">5</span> seconds...
            </p>
          </div>
        `;
        
        // Clear session storage
        sessionStorage.removeItem('registrationData');
        
        // Countdown and redirect
        let countdown = 5;
        const countdownEl = document.getElementById('countdown');
        const countdownInterval = setInterval(() => {
          countdown--;
          if (countdownEl) countdownEl.textContent = countdown;
          if (countdown <= 0) {
            clearInterval(countdownInterval);
            window.location.href = paymentResult.redirect_url;
          }
        }, 1000);
        
      } else if (paymentResult.status === 'success' && paymentResult.verification_status === 'pending_review') {
        // Pending manual verification - THIS IS THE SUCCESS CASE
        verificationInfo.style.display = 'block';
        const screenshotStatus = paymentResult.has_screenshot ? 
          '📷 Screenshot uploaded - faster verification' : 
          '📝 Manual verification - no screenshot uploaded';
        const verificationTime = paymentResult.has_screenshot ? '1-5 minutes' : '5-15 minutes';
        
        statusDiv.innerHTML = `
          <div style="background: linear-gradient(135deg, rgba(123,255,159,0.1), rgba(94,231,223,0.1)); padding: 25px; border-radius: 12px; border: 2px solid #7bff9f;">
            <h3 style="color: #7bff9f; margin-top: 0;">✅ Payment Submitted Successfully!</h3>
            <p style="margin: 15px 0; color: #ccc;">
              <strong>Transaction ID:</strong> ${upiTransactionId}<br>
              <strong>Amount:</strong> ₹${totalAmount}<br>
              <strong>Status:</strong> ⏳ Pending Verification<br>
              <strong>Method:</strong> ${screenshotStatus}
            </p>
            <p style="margin: 15px 0; color: #7bff9f; font-size: 0.95rem;">
              🎉 Your payment details have been submitted successfully!
            </p>
            <p style="margin: 15px 0; color: #ccc; font-size: 0.95rem;">
              Our team will verify your payment within ${verificationTime}. Selected teams will be contacted via email manually.
            </p>
            <p style="color: var(--secondary-color); font-size: 0.9rem; margin-top: 20px;">
              🔄 Redirecting to Thank You page in <span id="countdown">5</span> seconds...
            </p>
          </div>
        `;
        
        // Clear session storage
        sessionStorage.removeItem('registrationData');
        
        // Countdown and redirect to thank you page
        let countdown = 5;
        const countdownEl = document.getElementById('countdown');
        const countdownInterval = setInterval(() => {
          countdown--;
          if (countdownEl) countdownEl.textContent = countdown;
          if (countdown <= 0) {
            clearInterval(countdownInterval);
            window.location.href = '/thank-you?payment=pending';
          }
        }, 1000);
        
      } else {
        throw new Error(paymentResult.error || 'Payment verification failed');
      }
      
    } catch (error) {
      statusDiv.innerHTML = `
        <div style="background: rgba(255,107,107,0.1); padding: 20px; border-radius: 8px; border: 2px solid #ff6b6b;">
          <h4 style="color: #ff6b6b; margin-top: 0;">❌ Submission Failed</h4>
          <p style="color: #ccc; margin: 10px 0;">${error.message}</p>
          <p style="color: #999; font-size: 0.9rem; margin-top: 15px;">
            Please try again or contact support if the issue persists.
          </p>
        </div>
      `;
      submitBtn.disabled = false;
      submitBtn.textContent = '✓ Submit Payment for Verification';
      verificationInfo.style.display = 'none';
    }
  });
});
