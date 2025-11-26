import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import logging

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.sender_email = os.getenv('SENDER_EMAIL', 'your-email@gmail.com')
        self.sender_password = os.getenv('SENDER_PASSWORD', 'your-app-password')
        
    def send_email(self, recipient_email, subject, html_content, text_content=None):
        """Send email to recipient"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            
            # Create the plain-text and HTML version of your message
            if text_content:
                part1 = MIMEText(text_content, 'plain')
                msg.attach(part1)
            
            part2 = MIMEText(html_content, 'html')
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            print(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"Failed to send email to {recipient_email}: {str(e)}")
            return False
    
    def send_registration_confirmation(self, recipient_email, team_name, exam_link):
        """Send registration confirmation email after successful registration"""
        subject = "🎉 Welcome to IKIGAI Hackathon - Registration Successful!"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #7b61ff, #5ee7df); padding: 30px; text-align: center; color: white; border-radius: 10px 10px 0 0; }}
                .content {{ padding: 30px; background: #f9f9f9; }}
                .success-badge {{ background: #7bff9f; color: #1a1a1a; padding: 10px 20px; border-radius: 25px; display: inline-block; margin: 15px 0; font-weight: bold; }}
                .info-box {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #7b61ff; }}
                .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; background: #e9e9e9; border-radius: 0 0 10px 10px; }}
                .highlight {{ color: #7b61ff; font-weight: bold; }}
                .prize {{ color: #ffd86b; font-weight: bold; font-size: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 Registration Received!</h1>
                    <div class="success-badge">SHOOLINI × IKIGAI Hackathon</div>
                </div>
                <div class="content">
                    <h2>Hello {team_name} Team! 👋</h2>
                    <p>Thank you for registering for <strong>IKIGAI Hackathon - Build AI for Impact</strong>, a collaboration between <span class="highlight">Shoolini University</span> and <span class="highlight">Ikigai School of AI</span>!</p>
                    
                    <div class="info-box">
                        <h3>✅ Registration Details</h3>
                        <p><strong>Team Name:</strong> {team_name}</p>
                        <p><strong>Status:</strong> ✓ Successfully Registered</p>
                        <p><strong>Next Step:</strong> Complete Payment Submission</p>
                        <p><strong>Registration Deadline:</strong> 23 November 2025</p>
                    </div>
                    
                    <h3>📋 What Happens Next?</h3>
                    <ol style="line-height: 2;">
                        <li><strong>Step 1 - Payment Submission:</strong> Upload your UPI payment screenshot (₹300 per member)</li>
                        <li><strong>Step 2 - Manual Verification:</strong> Our admin team will <span class="highlight">manually verify</span> your payment within 24-48 hours</li>
                        <li><strong>Step 3 - Approval Confirmation:</strong> Once approved, you'll receive a <strong>confirmation email</strong></li>
                        <li><strong>Step 4 - Hackathon Details:</strong> Event schedule and guidelines will be shared after approval</li>
                    </ol>
                    
                    <div class="info-box" style="background: linear-gradient(135deg, rgba(255, 216, 107, 0.1), rgba(255, 122, 182, 0.1)); border-left: 4px solid #ffd86b;">
                        <h3>🏆 Prize Pool: <span class="prize">₹50,000</span></h3>
                        <p>Plus additional benefits like:</p>
                        <ul>
                            <li>🎓 <strong>Mentorship from Ikigai School of AI</strong></li>
                            <li>🎁 <strong>Exclusive GOODIES</strong> for winners</li>
                            <li>🚀 <strong>Industry exposure</strong> and networking opportunities</li>
                        </ul>
                    </div>
                    
                    <div class="info-box">
                        <h3>📋 Important Reminders</h3>
                        <ul>
                            <li>Team size: 2-4 members (Lead + up to 3 additional members)</li>
                            <li>Registration fee: ₹300 per member</li>
                            <li><strong>Complete payment submission to proceed to manual verification</strong></li>
                            <li>Keep your transaction ID and screenshot safe</li>
                            <li><strong>You will receive a confirmation email after admin approval</strong></li>
                        </ul>
                    </div>
                    
                    <h3>💡 Need Help?</h3>
                    <p>If you have any questions or need assistance:</p>
                    <p>
                        <strong>📧 Email:</strong> guideshoolinixikigai@gmail.com<br>
                        <strong>🌐 Website:</strong> Check your dashboard for updates
                    </p>
                    
                    <p style="margin-top: 30px;">We're excited to see your innovative AI solutions that create real-world impact!</p>
                    
                    <p style="margin-top: 20px;">Best regards,<br><strong>IKIGAI Hackathon Team</strong><br><em>Shoolini University × Ikigai School of AI</em></p>
                </div>
                <div class="footer">
                    <p>This is an automated confirmation email.</p>
                    <p>© 2025 IKIGAI Hackathon. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        PAYMENT VERIFIED SUCCESSFULLY!
        
        Hello {team_name} Team,
        
        Your payment has been automatically verified and your registration for IKIGAI Hackathon is confirmed!
        
        CONFIRMATION DETAILS:
        - Team Name: {team_name}
        - Payment Status: Verified & Confirmed
        - Verification Method: Automated OCR
        
        WHAT'S NEXT?
        1. Proctored exam link will be sent manually within 24-48 hours
        2. Check your email regularly for updates
        3. Prepare your team for the exam
        4. Complete hackathon schedule coming soon
        
        IMPORTANT:
        - Save this email
        - Exam link sent separately
        - Have webcam/microphone ready
        
        CONTACT US:
        Email: guideshoolinixikigai@gmail.com
        WhatsApp: +91-9350228989
        
        Best regards,
        IKIGAI Hackathon Team
        """
        
        return self.send_email(recipient_email, subject, html_content, text_content)
    
    def send_payment_pending_email(self, recipient_email, team_name, transaction_id, amount):
        """Send email after payment submission confirming manual verification process"""
        subject = "✅ Payment Submitted - Manual Verification in Progress | IKIGAI Hackathon"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #ffc107, #ff9800); padding: 30px; text-align: center; color: white; border-radius: 10px 10px 0 0; }}
                .content {{ padding: 30px; background: #f9f9f9; }}
                .warning-badge {{ background: #ffc107; color: #1a1a1a; padding: 10px 20px; border-radius: 25px; display: inline-block; margin: 15px 0; font-weight: bold; }}
                .info-box {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ffc107; }}
                .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; background: #e9e9e9; border-radius: 0 0 10px 10px; }}
                .highlight {{ color: #ff9800; font-weight: bold; }}
                .steps {{ background: linear-gradient(135deg, rgba(255, 193, 7, 0.1), rgba(255, 152, 0, 0.1)); padding: 20px; border-radius: 8px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✅ Payment Submitted Successfully!</h1>
                    <div class="warning-badge">Manual Verification in Progress</div>
                </div>
                <div class="content">
                    <h2>Hello {team_name} Team! 👋</h2>
                    <p>Thank you for submitting your payment for <strong>IKIGAI Hackathon</strong>. We have received your payment details and they are now <span class="highlight">under manual verification</span> by our admin team.</p>
                    
                    <div class="info-box">
                        <h3>📋 Payment Submission Details</h3>
                        <p><strong>Team Name:</strong> {team_name}</p>
                        <p><strong>Transaction ID:</strong> {transaction_id}</p>
                        <p><strong>Amount:</strong> ₹{amount}</p>
                        <p><strong>Status:</strong> ⏳ Awaiting Manual Verification</p>
                        <p><strong>Submitted:</strong> Just now</p>
                    </div>
                    
                    <div class="steps">
                        <h3>📋 Verification Process Timeline</h3>
                        <ol style="line-height: 2;">
                            <li>✅ <strong>Payment Submitted</strong> - Completed (You are here)</li>
                            <li>⏳ <strong>Manual Verification</strong> - Our admin team will verify your payment (Within 24-48 hours)</li>
                            <li>📧 <strong>Confirmation Email</strong> - You will receive an email once approved</li>
                            <li>🎉 <strong>Registration Confirmed</strong> - Ready for the hackathon!</li>
                        </ol>
                    </div>
                    
                    <div class="info-box">
                        <h3>⏰ What to Expect?</h3>
                        <ul>
                            <li>Our admin team will <strong>manually review</strong> your payment screenshot</li>
                            <li>Verification typically takes <span class="highlight">24-48 hours</span> (business hours)</li>
                            <li>Once approved, you'll receive a <strong>confirmation email</strong> automatically</li>
                            <li>No action needed from your side - just wait for our confirmation</li>
                        </ul>
                    </div>
                    
                    <div class="info-box">
                        <h3>📋 Important Notes</h3>
                        <ul>
                            <li>Keep this email for your records</li>
                            <li>Save your transaction ID: <strong>{transaction_id}</strong></li>
                            <li>Check your email regularly for approval confirmation</li>
                            <li>Contact us if you don't receive confirmation within 48 hours</li>
                        </ul>
                    </div>
                    
                    <h3>💡 Need Help?</h3>
                    <p>If you have questions about your payment verification:</p>
                    <p>
                        <strong>📧 Email:</strong> guideshoolinixikigai@gmail.com<br>
                        <strong>📱 WhatsApp:</strong> +91-9350228989<br>
                        <strong>Subject:</strong> Payment Verification - {transaction_id}
                    </p>
                    
                    <p style="margin-top: 30px;">Thank you for your patience! We'll notify you as soon as your payment is verified.</p>
                    
                    <p style="margin-top: 20px;">Best regards,<br><strong>IKIGAI Hackathon Team</strong><br><em>Shoolini University × Ikigai School of AI</em></p>
                </div>
                <div class="footer">
                    <p>This is an automated confirmation email.</p>
                    <p>© 2025 IKIGAI Hackathon. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        PAYMENT SUBMITTED - MANUAL VERIFICATION IN PROGRESS
        
        Hello {team_name} Team,
        
        Your payment submission has been received and is under manual verification.
        
        PAYMENT DETAILS:
        - Team Name: {team_name}
        - Transaction ID: {transaction_id}
        - Amount: ₹{amount}
        - Status: Awaiting Manual Verification
        
        VERIFICATION PROCESS:
        1. ✅ Payment Submitted (Completed)
        2. ⏳ Manual Verification (In Progress - 24-48 hours)
        3. 📧 Confirmation Email (You'll receive after approval)
        4. 🎉 Registration Confirmed
        
        WHAT TO EXPECT:
        - Admin team will manually review your payment
        - Typically takes 24-48 hours (business hours)
        - You'll receive confirmation email once approved
        - No action needed - just wait for confirmation
        
        IMPORTANT:
        - Save transaction ID: {transaction_id}
        - Check email regularly for approval
        - Contact us if no confirmation within 48 hours
        
        CONTACT US:
        Email: guideshoolinixikigai@gmail.com
        WhatsApp: +91-9350228989
        Subject: Payment Verification - {transaction_id}
        
        Thank you for your patience!
        
        Best regards,
        IKIGAI Hackathon Team
        Shoolini University × Ikigai School of AI
        """
        
        return self.send_email(recipient_email, subject, html_content, text_content)
    
    def send_payment_approval_email(self, recipient_email, team_name):
        """Send payment approval confirmation email after admin manual verification"""
        subject = "✅ Payment Approved - IKIGAI Hackathon Registration Confirmed!"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #7bff9f, #5ee7df); padding: 30px; text-align: center; color: white; border-radius: 10px 10px 0 0; }}
                .content {{ padding: 30px; background: #f9f9f9; }}
                .success-badge {{ background: #4caf50; color: white; padding: 12px 24px; border-radius: 25px; display: inline-block; margin: 15px 0; font-weight: bold; font-size: 18px; }}
                .info-box {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #4caf50; }}
                .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; background: #e9e9e9; border-radius: 0 0 10px 10px; }}
                .highlight {{ color: #4caf50; font-weight: bold; }}
                .prize {{ color: #ffd86b; font-weight: bold; font-size: 22px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 Payment Verified Successfully!</h1>
                    <div class="success-badge">✅ REGISTRATION CONFIRMED</div>
                </div>
                <div class="content">
                    <h2>Congratulations {team_name} Team! 🎊</h2>
                    <p>Your payment has been <span class="highlight">manually verified and approved</span> by our team. Your registration for <strong>IKIGAI Hackathon - Build AI for Impact</strong> is now <span class="highlight">fully confirmed</span>!</p>
                    
                    <div class="info-box">
                        <h3>✅ Registration Status</h3>
                        <p><strong>Team Name:</strong> {team_name}</p>
                        <p><strong>Payment Status:</strong> ✓ Approved & Verified</p>
                        <p><strong>Registration Status:</strong> ✓ Fully Confirmed</p>
                        <p><strong>Verified By:</strong> IKIGAI Hackathon Admin Team</p>
                    </div>
                    
                    <div class="info-box" style="background: linear-gradient(135deg, rgba(123, 255, 159, 0.1), rgba(94, 231, 223, 0.1)); border-left: 4px solid #5ee7df;">
                        <h3>🏆 What You're Competing For</h3>
                        <p style="text-align: center; margin: 15px 0;">
                            <span class="prize">Prize Pool: ₹50,000</span>
                        </p>
                        <p><strong>Additional Benefits:</strong></p>
                        <ul style="line-height: 1.8;">
                            <li>🎓 <strong>Mentorship from Ikigai School of AI</strong></li>
                            <li>🎁 <strong>Exclusive GOODIES</strong> for all winners</li>
                            <li>🚀 <strong>Industry exposure</strong> and networking opportunities</li>
                            <li>📜 <strong>Certificates</strong> for participation</li>
                        </ul>
                    </div>
                    
                    <h3>📅 What Happens Next?</h3>
                    <ol style="line-height: 2;">
                        <li><strong>Event Schedule:</strong> Detailed hackathon schedule will be shared soon via email</li>
                        <li><strong>Team Preparation:</strong> Start brainstorming AI ideas that create real-world impact</li>
                        <li><strong>Resources:</strong> Access to learning materials and guidelines (coming soon)</li>
                        <li><strong>Updates:</strong> Keep checking your email for important announcements</li>
                    </ol>
                    
                    <div class="info-box">
                        <h3>📋 Important Reminders</h3>
                        <ul>
                            <li>Save this confirmation email for your records</li>
                            <li>All team members should check their emails regularly</li>
                            <li>Event details and timeline will be shared before the hackathon</li>
                            <li>Prepare to showcase your innovative AI solutions!</li>
                        </ul>
                    </div>
                    
                    <h3>💡 Need Assistance?</h3>
                    <p>For any questions or support:</p>
                    <p>
                        <strong>📧 Email:</strong> guideshoolinixikigai@gmail.com<br>
                        <strong>📱 WhatsApp:</strong> +91-9350228989
                    </p>
                    
                    <p style="margin-top: 30px; font-size: 16px; color: #4caf50; font-weight: bold;">
                        We're excited to see your team's innovative AI solutions that create meaningful impact! 🚀
                    </p>
                    
                    <p style="margin-top: 20px;">Best regards,<br><strong>IKIGAI Hackathon Team</strong><br><em>Shoolini University × Ikigai School of AI</em></p>
                </div>
                <div class="footer">
                    <p>This is an official confirmation email from IKIGAI Hackathon.</p>
                    <p>© 2025 IKIGAI Hackathon. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        PAYMENT APPROVED - REGISTRATION CONFIRMED!
        
        Congratulations {team_name} Team!
        
        Your payment has been manually verified and approved by our admin team.
        Your registration for IKIGAI Hackathon is now FULLY CONFIRMED!
        
        REGISTRATION STATUS:
        - Team Name: {team_name}
        - Payment Status: ✓ Approved & Verified
        - Registration: ✓ Fully Confirmed
        - Verified By: Admin Team
        
        PRIZE POOL: ₹50,000
        Plus mentorship from Ikigai + exclusive goodies + certificates
        
        WHAT'S NEXT:
        1. Event schedule will be shared soon via email
        2. Start preparing your AI project ideas
        3. Access to resources coming soon
        4. Keep checking email for updates
        
        IMPORTANT:
        - Save this confirmation email
        - Check emails regularly for announcements
        - Prepare to showcase innovative AI solutions
        
        CONTACT US:
        Email: guideshoolinixikigai@gmail.com
        WhatsApp: +91-9350228989
        
        We're excited to see your team's innovative solutions!
        
        Best regards,
        IKIGAI Hackathon Team
        Shoolini University × Ikigai School of AI
        """
        
        return self.send_email(recipient_email, subject, html_content, text_content)
    
    def send_payment_decline_email(self, recipient_email, team_name, decline_reason):
        """Send email when payment is declined by admin"""
        subject = "❌ Payment Verification Issue - IKIGAI Hackathon"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #ff6b6b, #ff9800); padding: 30px; text-align: center; color: white; border-radius: 10px 10px 0 0; }}
                .content {{ padding: 30px; background: #f9f9f9; }}
                .error-badge {{ background: #ff6b6b; color: white; padding: 12px 24px; border-radius: 25px; display: inline-block; margin: 15px 0; font-weight: bold; font-size: 16px; }}
                .info-box {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ff6b6b; }}
                .contact-box {{ background: linear-gradient(135deg, rgba(255, 107, 107, 0.1), rgba(255, 152, 0, 0.1)); padding: 20px; border-radius: 8px; margin: 20px 0; border: 2px solid #ff9800; }}
                .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; background: #e9e9e9; border-radius: 0 0 10px 10px; }}
                .highlight {{ color: #ff9800; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>⚠️ Payment Verification Issue</h1>
                    <div class="error-badge">Action Required</div>
                </div>
                <div class="content">
                    <h2>Hello {team_name} Team,</h2>
                    <p>We regret to inform you that your payment submission for <strong>IKIGAI Hackathon</strong> could not be verified and has been <span class="highlight">declined</span> by our admin team.</p>
                    
                    <div class="info-box">
                        <h3>📋 Payment Status</h3>
                        <p><strong>Team Name:</strong> {team_name}</p>
                        <p><strong>Status:</strong> ❌ Payment Declined</p>
                        <p><strong>Reason:</strong> {decline_reason}</p>
                    </div>
                    
                    <div class="info-box">
                        <h3>🔍 Common Reasons for Decline</h3>
                        <ul>
                            <li>Unclear or invalid payment screenshot</li>
                            <li>Transaction ID doesn't match screenshot</li>
                            <li>Incorrect payment amount</li>
                            <li>Payment made to wrong UPI ID</li>
                            <li>Screenshot is blurry or unreadable</li>
                        </ul>
                    </div>
                    
                    <div class="contact-box">
                        <h3>💡 What Should You Do Now?</h3>
                        <p style="font-size: 16px; margin-bottom: 15px;"><strong>Please contact us immediately to resolve this issue!</strong></p>
                        
                        <p><strong>Contact Information:</strong></p>
                        <p>
                            📧 <strong>Email:</strong> guideshoolinixikigai@gmail.com<br>
                            📱 <strong>WhatsApp:</strong> +91-93502 28989 / +91-77230 14620<br>
                            <strong>Subject:</strong> Payment Issue - {team_name}
                        </p>
                        
                        <p style="margin-top: 15px;"><strong>In your message, please include:</strong></p>
                        <ul>
                            <li>Your team name: <strong>{team_name}</strong></li>
                            <li>Your original transaction ID</li>
                            <li>A clear screenshot of your payment</li>
                            <li>Any additional proof of payment</li>
                        </ul>
                    </div>
                    
                    <div class="info-box">
                        <h3>🔄 Re-registration Option</h3>
                        <p>If you need to submit a new payment or if this was declined in error, our admin team can <strong>reset your registration</strong> so you can re-register with correct payment details.</p>
                        <p style="margin-top: 10px; color: #ff9800; font-weight: bold;">Contact us to request a registration reset if needed.</p>
                    </div>
                    
                    <div class="info-box">
                        <h3>⏰ Important Deadline</h3>
                        <p>Registration deadline: <strong>23 November 2025</strong></p>
                        <p style="color: #ff6b6b; font-weight: bold;">Please resolve this issue before the deadline to secure your spot!</p>
                    </div>
                    
                    <p style="margin-top: 30px;">We apologize for any inconvenience. Our team is here to help you resolve this issue quickly.</p>
                    
                    <p style="margin-top: 20px;">Best regards,<br><strong>IKIGAI Hackathon Team</strong><br><em>Shoolini University × Ikigai School of AI</em></p>
                </div>
                <div class="footer">
                    <p>If you believe this is an error, please contact us immediately.</p>
                    <p>© 2025 IKIGAI Hackathon. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        PAYMENT VERIFICATION ISSUE - ACTION REQUIRED
        
        Hello {team_name} Team,
        
        Your payment submission for IKIGAI Hackathon has been DECLINED by our admin team.
        
        PAYMENT STATUS:
        - Team Name: {team_name}
        - Status: ❌ Payment Declined
        - Reason: {decline_reason}
        
        COMMON REASONS:
        - Unclear or invalid payment screenshot
        - Transaction ID mismatch
        - Incorrect payment amount
        - Payment to wrong UPI ID
        - Blurry screenshot
        
        WHAT TO DO NOW:
        CONTACT US IMMEDIATELY TO RESOLVE THIS!
        
        CONTACT INFORMATION:
        📧 Email: guideshoolinixikigai@gmail.com
        📱 WhatsApp: +91-93502 28989 / +91-77230 14620
        Subject: Payment Issue - {team_name}
        
        INCLUDE IN YOUR MESSAGE:
        - Team name: {team_name}
        - Original transaction ID
        - Clear payment screenshot
        - Any additional payment proof
        
        RE-REGISTRATION:
        If needed, our admin can reset your registration so you can re-register with correct payment details.
        
        DEADLINE: 23 November 2025
        Please resolve before deadline!
        
        We're here to help resolve this quickly.
        
        Best regards,
        IKIGAI Hackathon Team
        Shoolini University × Ikigai School of AI
        """
        
        return self.send_email(recipient_email, subject, html_content, text_content)
    
    def send_congratulations_email(self, recipient_email, team_name, score, rank, total_participants):
        """Send congratulations email to qualified teams"""
        subject = "🎊 Congratulations! You've Qualified for IKIGAI Hackathon"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #7bff9f, #5ee7df); padding: 20px; text-align: center; color: white; }}
                .content {{ padding: 20px; background: #f9f9f9; }}
                .results {{ background: white; padding: 15px; border-radius: 5px; margin: 15px 0; }}
                .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🏆 Congratulations!</h1>
                </div>
                <div class="content">
                    <h2>Hello {team_name} Team,</h2>
                    <p>We are excited to inform you that your team has <strong>successfully qualified</strong> for the IKIGAI Hackathon!</p>
                    
                    <div class="results">
                        <h3>Your Exam Results:</h3>
                        <p><strong>Score:</strong> {score}%</p>
                        <p><strong>Rank:</strong> {rank} out of {total_participants} participants</p>
                        <p><strong>Status:</strong> ✅ Qualified</p>
                    </div>
                    
                    <h3>🎯 Next Steps:</h3>
                    <ul>
                        <li><strong>Hackathon Date:</strong> [Insert Date Here]</li>
                        <li><strong>Venue:</strong> [Insert Venue Here] / Online</li>
                        <li><strong>Time:</strong> [Insert Time Here]</li>
                        <li>You will receive detailed instructions 3 days before the event</li>
                        <li>Join our Discord server: [Insert Discord Link]</li>
                    </ul>
                    
                    <p><strong>Preparation Tips:</strong></p>
                    <ul>
                        <li>Review the problem statement when released</li>
                        <li>Set up your development environment</li>
                        <li>Formulate your team strategy</li>
                        <li>Attend the orientation session</li>
                    </ul>
                    
                    <p>We're looking forward to seeing your innovative solutions!</p>
                    
                    <p>Best regards,<br>IKIGAI Hackathon Team</p>
                </div>
                <div class="footer">
                    <p>This is an automated message. Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, html_content)
    
    def send_rejection_email(self, recipient_email, team_name, score, cutoff_score):
        """Send rejection email to non-qualified teams"""
        subject = "IKIGAI Hackathon - Exam Results Update"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #ff6b6b, #ffa726); padding: 20px; text-align: center; color: white; }}
                .content {{ padding: 20px; background: #f9f9f9; }}
                .results {{ background: white; padding: 15px; border-radius: 5px; margin: 15px 0; }}
                .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>IKIGAI Hackathon Exam Results</h1>
                </div>
                <div class="content">
                    <h2>Hello {team_name} Team,</h2>
                    <p>Thank you for participating in the IKIGAI Hackathon qualification exam. We appreciate your time and effort.</p>
                    
                    <div class="results">
                        <h3>Your Exam Results:</h3>
                        <p><strong>Score:</strong> {score}%</p>
                        <p><strong>Cutoff Score:</strong> {cutoff_score}%</p>
                        <p><strong>Status:</strong> ❌ Not Qualified</p>
                    </div>
                    
                    <p>While you didn't qualify for this hackathon, we encourage you to:</p>
                    <ul>
                        <li>Continue practicing and improving your skills</li>
                        <li>Participate in future IKIGAI Hackathon events</li>
                        <li>Join our community for learning resources</li>
                        <li>Consider our workshops and training programs</li>
                    </ul>
                    
                    <p>We believe every developer has unique potential, and we hope to see you in our future events!</p>
                    
                    <p>For specific feedback on your performance, you can reply to this email.</p>
                    
                    <p>Best regards,<br>IKIGAI Hackathon Team</p>
                </div>
                <div class="footer">
                    <p>This is an automated message. Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, html_content)

# For testing without actual email setup
class MockEmailService:
    def __init__(self):
        self.sent_emails = []
    
    def send_email(self, recipient_email, subject, html_content, text_content=None):
        print(f"📧 [MOCK] Email would be sent to: {recipient_email}")
        print(f"📧 [MOCK] Subject: {subject}")
        self.sent_emails.append({
            'to': recipient_email,
            'subject': subject,
            'html': html_content
        })
        return True
    
    def send_registration_confirmation(self, recipient_email, team_name, exam_link):
        print(f"📧 [MOCK] Payment confirmation sent to: {recipient_email}")
        print(f"📧 [MOCK] Team: {team_name}")
        return True
    
    def send_payment_pending_email(self, recipient_email, team_name, transaction_id, amount):
        print(f"📧 [MOCK] Payment pending email sent to: {recipient_email}")
        print(f"📧 [MOCK] Team: {team_name}, Transaction: {transaction_id}, Amount: ₹{amount}")
        return True
    
    def send_payment_decline_email(self, recipient_email, team_name, decline_reason):
        print(f"📧 [MOCK] Payment decline email sent to: {recipient_email}")
        print(f"📧 [MOCK] Team: {team_name}, Reason: {decline_reason}")
        return True
    
    def send_payment_approval_email(self, recipient_email, team_name):
        print(f"📧 [MOCK] Payment approval email sent to: {recipient_email}")
        print(f"📧 [MOCK] Team: {team_name}")
        return True
    
    def send_congratulations_email(self, recipient_email, team_name, score, rank, total_participants):
        print(f"📧 [MOCK] Congratulations email sent to: {recipient_email}")
        print(f"📧 [MOCK] Score: {score}%, Rank: {rank}/{total_participants}")
        return True
    
    def send_rejection_email(self, recipient_email, team_name, score, cutoff_score):
        print(f"📧 [MOCK] Rejection email sent to: {recipient_email}")
        print(f"📧 [MOCK] Score: {score}%, Cutoff: {cutoff_score}%")
        return True

# Use mock email service for development, real one for production
def get_email_service():
    # Check if email credentials are set
    if os.getenv('SENDER_EMAIL') and os.getenv('SENDER_PASSWORD'):
        return EmailService()
    else:
        print("⚠️  Using mock email service. Set SENDER_EMAIL and SENDER_PASSWORD environment variables for real emails.")
        return MockEmailService()