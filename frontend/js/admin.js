// Admin Panel JavaScript - Updated for separate member columns structure
let currentStorageMode = 'mysql';
let allRegistrations = [];

// Initialize admin panel
document.addEventListener('DOMContentLoaded', () => {
    console.log('✅ Admin panel DOM loaded');
    console.log('🔍 Starting initialization...');
    
    // Detect storage mode
    detectStorageMode();
    
    // Load dashboard data
    loadDashboardStats();
    
    // Setup event listeners
    setupEventListeners();
    
    // Load initial data
    loadAllRegistrations();
    
    console.log('✅ Admin panel initialization complete');
});

// Detect if backend is using MySQL or CSV
async function detectStorageMode() {
    try {
        const response = await fetch('/api/storage-mode');
        if (response.ok) {
            const data = await response.json();
            currentStorageMode = data.mode;
            updateStorageModeIndicator(data.mode);
        }
    } catch (error) {
        console.log('Storage mode detection failed, assuming MySQL');
        currentStorageMode = 'mysql';
    }
}

// Update UI to show current storage mode
function updateStorageModeIndicator(mode) {
    const indicator = document.createElement('div');
    indicator.className = 'storage-mode-indicator';
    indicator.innerHTML = `
        <div style="position: fixed; top: 20px; right: 20px; background: ${mode === 'csv' ? '#ff9800' : '#4caf50'}; color: white; padding: 10px 20px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 9999; font-size: 14px; font-weight: 600;">
            <span style="margin-right: 8px;">${mode === 'csv' ? '📁' : '🗄️'}</span>
            Storage: ${mode.toUpperCase()}
            ${mode === 'csv' ? '<span style="margin-left: 10px; font-size: 12px; opacity: 0.9;">(Fallback Mode)</span>' : ''}
        </div>
    `;
    document.body.appendChild(indicator);
}

// Setup event listeners
function setupEventListeners() {
    // Export buttons
    document.getElementById('export-all')?.addEventListener('click', exportAllRegistrations);
    document.getElementById('export-qualified')?.addEventListener('click', exportQualifiedTeams);
    document.getElementById('export-dashboard-report')?.addEventListener('click', exportDashboardReport);
    document.getElementById('export-paid')?.addEventListener('click', exportPaidRegistrations);
    document.getElementById('export-failed')?.addEventListener('click', exportFailedRegistrations);
    document.getElementById('export-team-2')?.addEventListener('click', exportTeam2);
    document.getElementById('export-team-3')?.addEventListener('click', exportTeam3);
    document.getElementById('export-team-4')?.addEventListener('click', exportTeam4);
    
    // View all teams button
    document.getElementById('view-all-teams')?.addEventListener('click', () => {
        switchTab('all-teams');
    });
    
    // Filter dropdown
    document.getElementById('status-filter')?.addEventListener('change', filterRegistrations);
}

// Load dashboard statistics
async function loadDashboardStats() {
    console.log('📊 Loading dashboard stats...');
    try {
        const response = await fetch('/api/admin/dashboard-stats');
        console.log('📊 Stats response status:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Stats load failed:', errorText);
            throw new Error('Failed to load stats: ' + response.status);
        }
        
        const stats = await response.json();
        console.log('📊 Stats data received:', stats);
        
        // Update primary stats
        const totalRegEl = document.getElementById('total-registrations');
        const paidRegEl = document.getElementById('paid-registrations');
        const pendingPayEl = document.getElementById('pending-payments');
        const revenueEl = document.getElementById('total-revenue');
        
        if (totalRegEl) totalRegEl.textContent = stats.total_registrations || 0;
        if (paidRegEl) paidRegEl.textContent = stats.paid_registrations || 0;
        if (pendingPayEl) pendingPayEl.textContent = stats.pending_payments || 0;
        if (revenueEl) revenueEl.textContent = `₹${stats.total_revenue || 0}`;
        
        console.log('✅ Dashboard stats loaded successfully');
        
    } catch (error) {
        console.error('❌ Error loading dashboard stats:', error);
        showNotification('Failed to load dashboard statistics: ' + error.message, 'error');
    }
}

// Load all registrations
async function loadAllRegistrations() {
    console.log('📋 Loading all registrations...');
    try {
        const response = await fetch('/api/admin/registrations');
        console.log('📋 Registrations response status:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Registrations load failed:', errorText);
            throw new Error('Failed to load registrations: ' + response.status);
        }
        
        const data = await response.json();
        console.log('📋 Registrations data received:', data);
        
        allRegistrations = data.registrations || [];
        console.log('📋 Total registrations:', allRegistrations.length);
        
        // Display in tables
        displayAllRegistrations(allRegistrations);
        displayPendingPayments(allRegistrations.filter(r => 
            r.payment_status !== 'completed' && r.payment_status !== 'failed'
        ));
        displayPaidRegistrations(allRegistrations.filter(r => r.payment_status === 'completed'));
        displayFailedRegistrations(allRegistrations.filter(r => r.payment_status === 'failed'));
        displayTeamsBySize(2, allRegistrations.filter(r => r.team_size === 2));
        displayTeamsBySize(3, allRegistrations.filter(r => r.team_size === 3));
        displayTeamsBySize(4, allRegistrations.filter(r => r.team_size === 4));
        
        console.log('✅ Registrations loaded and displayed successfully');
        
    } catch (error) {
        console.error('❌ Error loading registrations:', error);
        document.getElementById('all-teams-body').innerHTML = `
            <tr><td colspan="11" style="text-align: center; padding: 40px; color: #999;">
                <p style="font-size: 18px; margin-bottom: 10px;">❌ Failed to load registrations</p>
                <p style="font-size: 14px;">${error.message}</p>
                <button onclick="loadAllRegistrations()" style="margin-top: 15px; padding: 8px 20px; background: #7b61ff; color: white; border: none; border-radius: 6px; cursor: pointer;">
                    🔄 Retry
                </button>
            </td></tr>
        `;
    }
}

// Helper function to create member card HTML
function createMemberCard(name, email, phone, github, isLead = false) {
    const borderColor = isLead ? '#7b61ff' : '#667eea';
    const icon = isLead ? '👤' : '👥';
    
    // Ensure GitHub URL is properly formatted
    let githubLink = '';
    if (github && github.trim()) {
        const githubUrl = github.startsWith('http') ? github : `https://${github}`;
        githubLink = `<a href="${escapeHtml(githubUrl)}" target="_blank" rel="noopener noreferrer" style="font-size: 12px; color: #4caf50; text-decoration: none; font-weight: 600; display: inline-block; margin-top: 4px; padding: 4px 8px; background: rgba(76, 175, 80, 0.1); border-radius: 4px; border: 1px solid #4caf50;">🔗 GitHub Profile</a>`;
    } else {
        githubLink = '<span style="font-size: 11px; color: #666; font-style: italic;">No GitHub</span>';
    }
    
    return `
        <div style="padding: 10px; background: #2a2a2a; border-radius: 6px; border-left: 3px solid ${borderColor}; min-width: 180px;">
            <strong style="color: ${borderColor}; font-size: 13px; display: block; margin-bottom: 6px;">${icon} ${escapeHtml(name || 'N/A')}</strong>
            <div style="font-size: 11px; color: #aaa; margin-bottom: 3px;">📧 ${escapeHtml(email || 'N/A')}</div>
            <div style="font-size: 11px; color: #aaa; margin-bottom: 6px;">📱 ${escapeHtml(phone || 'N/A')}</div>
            ${githubLink}
        </div>
    `;
}

// Display all registrations in table
function displayAllRegistrations(registrations) {
    const tbody = document.getElementById('all-teams-body');
    
    if (!tbody) {
        console.log('⚠️ All teams body element not found');
        return;
    }
    
    if (!registrations || registrations.length === 0) {
        tbody.innerHTML = `
            <tr><td colspan="11" style="text-align: center; padding: 40px; color: #999;">
                <p style="font-size: 18px; margin-bottom: 10px;">📭 No registrations yet</p>
                <p style="font-size: 14px;">Registrations will appear here as teams sign up</p>
            </td></tr>
        `;
        return;
    }
    
    tbody.innerHTML = registrations.map(reg => {
        const paymentStatus = getPaymentStatusBadge(reg.payment_status);
        
        // Lead (Member 1) - using lead_name, lead_email, contact_phone, lead_github
        const member1 = createMemberCard(reg.lead_name, reg.lead_email, reg.contact_phone, reg.lead_github, true);
        
        // Members 2, 3, 4 from separate columns
        const member2 = reg.member2_name ? 
            createMemberCard(reg.member2_name, reg.member2_email, reg.member2_phone, reg.member2_github) :
            '<span style="color: #666; font-size: 11px;">—</span>';
            
        const member3 = reg.member3_name ? 
            createMemberCard(reg.member3_name, reg.member3_email, reg.member3_phone, reg.member3_github) :
            '<span style="color: #666; font-size: 11px;">—</span>';
            
        const member4 = reg.member4_name ? 
            createMemberCard(reg.member4_name, reg.member4_email, reg.member4_phone, reg.member4_github) :
            '<span style="color: #666; font-size: 11px;">—</span>';
        
        // Format abstract with "View Full" button
        const abstract = reg.idea_abstract || 'No abstract provided';
        const abstractPreview = abstract.length > 80 ? abstract.substring(0, 80) + '...' : abstract;
        const abstractHTML = `
            <div style="padding: 6px; background: #2a2a2a; border-radius: 6px; max-width: 250px;">
                <div style="font-size: 11px; color: #ccc; line-height: 1.3;">${escapeHtml(abstractPreview)}</div>
                ${abstract.length > 80 ? `<button onclick="showFullAbstract('${escapeHtml(reg.team_name)}', \`${escapeHtml(abstract)}\`)" style="margin-top: 6px; padding: 3px 6px; background: #667eea; border: none; color: white; border-radius: 3px; cursor: pointer; font-size: 10px;">View Full</button>` : ''}
            </div>
        `;
        
        return `
            <tr>
                <td>${reg.id}</td>
                <td><strong style="color: #7b61ff;">${escapeHtml(reg.team_name || 'N/A')}</strong></td>
                <td>${member1}</td>
                <td>${member2}</td>
                <td>${member3}</td>
                <td>${member4}</td>
                <td><span style="color: #aaa; font-size: 12px;">🎓 ${escapeHtml(reg.university || 'N/A')}</span></td>
                <td>${reg.team_size} members</td>
                <td>${abstractHTML}</td>
                <td>${paymentStatus}</td>
                <td style="font-weight: 600; color: #4caf50;">₹${reg.payment_amount || 0}</td>
            </tr>
        `;
    }).join('');
}

// Display pending payments
function displayPendingPayments(pending) {
    const tbody = document.getElementById('pending-teams-body');
    
    if (!tbody) {
        console.log('⚠️ Pending teams body element not found');
        return;
    }
    
    if (!pending || pending.length === 0) {
        tbody.innerHTML = `
            <tr><td colspan="13" style="text-align: center; padding: 40px; color: #999;">
                <p style="font-size: 18px; margin-bottom: 10px;">✅ No pending payments</p>
                <p style="font-size: 14px;">All payments have been verified</p>
            </td></tr>
        `;
        return;
    }
    
    tbody.innerHTML = pending.map(reg => {
        const statusBadge = getPaymentStatusBadge(reg.payment_status);
        const transactionId = reg.payment_id || 'Not submitted';
        const screenshotPath = reg.payment_screenshot;
        
        const screenshotBtn = screenshotPath ? 
            `<button onclick="viewScreenshot('${screenshotPath.replace(/\\/g, '\\\\')}')" 
                style="padding: 4px 12px; background: #667eea; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 12px;">
                📷 View
            </button>` : 
            '<span style="color: #ff9800; font-size: 11px;">⚠️ No screenshot</span>';
        
        // Lead and members
        const member1 = createMemberCard(reg.lead_name, reg.lead_email, reg.contact_phone, reg.lead_github, true);
        const member2 = reg.member2_name ? createMemberCard(reg.member2_name, reg.member2_email, reg.member2_phone, reg.member2_github) : '<span style="color: #666; font-size: 9px;">—</span>';
        const member3 = reg.member3_name ? createMemberCard(reg.member3_name, reg.member3_email, reg.member3_phone, reg.member3_github) : '<span style="color: #666; font-size: 9px;">—</span>';
        const member4 = reg.member4_name ? createMemberCard(reg.member4_name, reg.member4_email, reg.member4_phone, reg.member4_github) : '<span style="color: #666; font-size: 9px;">—</span>';
        
        // Abstract preview
        const abstract = reg.idea_abstract || 'No abstract';
        const abstractPreview = abstract.length > 40 ? abstract.substring(0, 40) + '...' : abstract;
        const abstractHTML = `
            <div style="font-size: 9px; color: #ccc; max-width: 130px;">
                ${escapeHtml(abstractPreview)}
                ${abstract.length > 40 ? `<br><button onclick="showFullAbstract('${escapeHtml(reg.team_name)}', \`${escapeHtml(abstract)}\`)" style="margin-top: 2px; padding: 1px 4px; background: #667eea; border: none; color: white; border-radius: 2px; cursor: pointer; font-size: 8px;">View</button>` : ''}
            </div>
        `;
        
        const actionButtons = reg.payment_id ? 
            `<div style="display: flex; gap: 8px; justify-content: center; flex-wrap: wrap;">
                <button onclick="approvePayment(${reg.id})" 
                    style="padding: 6px 16px; background: #4caf50; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 13px; font-weight: 600;">
                    ✓ Approve
                </button>
                <button onclick="declinePayment(${reg.id})" 
                    style="padding: 6px 16px; background: #f44336; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 13px; font-weight: 600;">
                    ✗ Decline
                </button>
                <button onclick="resetRegistration(${reg.id}, '${escapeHtml(reg.team_name)}')" 
                    style="padding: 6px 16px; background: #ff9800; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 13px; font-weight: 600;">
                    🔄 Reset
                </button>
            </div>` : 
            `<div style="display: flex; gap: 8px; justify-content: center;">
                <span style="color: #999; font-size: 12px;">⏳ Awaiting submission</span>
                <button onclick="resetRegistration(${reg.id}, '${escapeHtml(reg.team_name)}')" 
                    style="padding: 4px 10px; background: #ff9800; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 11px;">
                    🔄 Reset
                </button>
            </div>`;
        
        return `
            <tr>
                <td>${reg.id}</td>
                <td><strong style="color: #7b61ff;">${escapeHtml(reg.team_name || 'N/A')}</strong></td>
                <td>${member1}</td>
                <td>${member2}</td>
                <td>${member3}</td>
                <td>${member4}</td>
                <td style="font-size: 10px; color: #aaa;">🎓 ${escapeHtml(reg.university || 'N/A')}</td>
                <td>${reg.team_size}</td>
                <td>${abstractHTML}</td>
                <td>₹${reg.payment_amount || 0}</td>
                <td>${statusBadge}</td>
                <td style="font-family: monospace; font-size: 10px;">
                    ${escapeHtml(transactionId)}<br>
                    ${screenshotBtn}
                </td>
                <td>${actionButtons}</td>
            </tr>
        `;
    }).join('');
}

// Display paid registrations
function displayPaidRegistrations(paid) {
    const tbody = document.getElementById('paid-teams-body');
    
    if (!tbody) return;
    
    if (!paid || paid.length === 0) {
        tbody.innerHTML = `
            <tr><td colspan="12" style="text-align: center; padding: 40px; color: #999;">
                <p style="font-size: 18px; margin-bottom: 10px;">📭 No paid registrations yet</p>
            </td></tr>
        `;
        return;
    }
    
    tbody.innerHTML = paid.map(reg => {
        const paymentDate = reg.payment_date ? new Date(reg.payment_date).toLocaleString() : 'N/A';
        const transactionId = reg.payment_id || 'N/A';
        
        const member1 = createMemberCard(reg.lead_name, reg.lead_email, reg.contact_phone, reg.lead_github, true);
        const member2 = reg.member2_name ? createMemberCard(reg.member2_name, reg.member2_email, reg.member2_phone, reg.member2_github) : '<span style="color: #666;">—</span>';
        const member3 = reg.member3_name ? createMemberCard(reg.member3_name, reg.member3_email, reg.member3_phone, reg.member3_github) : '<span style="color: #666;">—</span>';
        const member4 = reg.member4_name ? createMemberCard(reg.member4_name, reg.member4_email, reg.member4_phone, reg.member4_github) : '<span style="color: #666;">—</span>';
        
        const abstract = reg.idea_abstract || 'No abstract';
        const abstractPreview = abstract.length > 50 ? abstract.substring(0, 50) + '...' : abstract;
        const abstractHTML = `
            <div style="font-size: 10px; color: #ccc; max-width: 180px;">
                ${escapeHtml(abstractPreview)}
                ${abstract.length > 50 ? `<br><button onclick="showFullAbstract('${escapeHtml(reg.team_name)}', \`${escapeHtml(abstract)}\`)" style="margin-top: 3px; padding: 2px 5px; background: #667eea; border: none; color: white; border-radius: 3px; cursor: pointer; font-size: 9px;">View</button>` : ''}
            </div>
        `;
        
        return `
            <tr>
                <td>${reg.id}</td>
                <td><strong style="color: #7b61ff;">${escapeHtml(reg.team_name || 'N/A')}</strong></td>
                <td>${member1}</td>
                <td>${member2}</td>
                <td>${member3}</td>
                <td>${member4}</td>
                <td style="font-size: 11px; color: #aaa;">🎓 ${escapeHtml(reg.university || 'N/A')}</td>
                <td>${reg.team_size}</td>
                <td>${abstractHTML}</td>
                <td style="color: #4caf50; font-weight: 600;">₹${reg.payment_amount || 0}</td>
                <td style="font-family: monospace; font-size: 10px;">${escapeHtml(transactionId)}</td>
                <td style="font-size: 10px; color: #999;">${paymentDate}</td>
            </tr>
        `;
    }).join('');
}

// Display failed registrations
function displayFailedRegistrations(failed) {
    const tbody = document.getElementById('failed-teams-body');
    
    if (!tbody) return;
    
    if (!failed || failed.length === 0) {
        tbody.innerHTML = `
            <tr><td colspan="9" style="text-align: center; padding: 40px; color: #999;">
                <p style="font-size: 18px; margin-bottom: 10px;">✅ No failed payments</p>
            </td></tr>
        `;
        return;
    }
    
    tbody.innerHTML = failed.map(reg => {
        const transactionId = reg.payment_id || 'Not submitted';
        const reason = reg.decline_reason || 'Payment declined';
        
        return `
            <tr>
                <td>${reg.id}</td>
                <td>${escapeHtml(reg.lead_name)}</td>
                <td style="font-size: 12px;">${escapeHtml(reg.lead_email)}</td>
                <td>${escapeHtml(reg.contact_phone || 'N/A')}</td>
                <td style="font-size: 12px; color: #aaa;">🎓 ${escapeHtml(reg.university || 'N/A')}</td>
                <td>${reg.team_size} members</td>
                <td style="color: #f44336;">₹${reg.payment_amount || 0}</td>
                <td style="font-family: monospace; font-size: 11px;">${escapeHtml(transactionId)}</td>
                <td style="font-size: 12px; color: #f44336;">${escapeHtml(reason)}</td>
                <td>
                    <button onclick="resetRegistration(${reg.id}, '${escapeHtml(reg.team_name)}')" 
                        style="padding: 6px 14px; background: #ff9800; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 12px; font-weight: 600;">
                        🔄 Reset
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

// Display teams by size
function displayTeamsBySize(teamSize, teams) {
    const tbody = document.getElementById(`team-${teamSize}-body`);
    
    if (!tbody) return;
    
    if (!teams || teams.length === 0) {
        const colspan = teamSize + 4;
        tbody.innerHTML = `
            <tr><td colspan="${colspan}" style="text-align: center; padding: 40px; color: #999;">
                <p style="font-size: 18px; margin-bottom: 10px;">📭 No ${teamSize}-member teams yet</p>
            </td></tr>
        `;
        return;
    }
    
    tbody.innerHTML = teams.map(reg => {
        const paymentStatus = getPaymentStatusBadge(reg.payment_status);
        
        const leadDetails = `
            <div style="padding: 8px; background: #2a2a2a; border-radius: 6px; border-left: 3px solid #7b61ff;">
                <strong style="color: #7b61ff;">👤 ${escapeHtml(reg.lead_name)}</strong><br>
                <span style="font-size: 12px; color: #aaa;">📧 ${escapeHtml(reg.lead_email)}</span><br>
                <span style="font-size: 12px; color: #aaa;">📱 ${escapeHtml(reg.contact_phone || 'N/A')}</span>
            </div>
        `;
        
        let memberCells = '';
        const members = [
            { name: reg.member2_name, email: reg.member2_email, phone: reg.member2_phone, github: reg.member2_github },
            { name: reg.member3_name, email: reg.member3_email, phone: reg.member3_phone, github: reg.member3_github },
            { name: reg.member4_name, email: reg.member4_email, phone: reg.member4_phone, github: reg.member4_github }
        ];
        
        for (let i = 0; i < teamSize - 1; i++) {
            const member = members[i];
            if (member && member.name) {
                // Format GitHub link properly
                let githubLink = '';
                if (member.github && member.github.trim()) {
                    const githubUrl = member.github.startsWith('http') ? member.github : `https://${member.github}`;
                    githubLink = `<a href="${escapeHtml(githubUrl)}" target="_blank" rel="noopener noreferrer" style="font-size: 12px; color: #4caf50; text-decoration: none; font-weight: 600; display: inline-block; margin-top: 6px; padding: 4px 8px; background: rgba(76, 175, 80, 0.1); border-radius: 4px; border: 1px solid #4caf50;">🔗 GitHub Profile</a>`;
                } else {
                    githubLink = '<span style="font-size: 11px; color: #666; font-style: italic;">No GitHub</span>';
                }
                
                memberCells += `
                    <td>
                        <div style="padding: 10px; background: #252525; border-radius: 6px; border-left: 3px solid #667eea;">
                            <strong style="color: #667eea; display: block; margin-bottom: 6px;">${escapeHtml(member.name)}</strong>
                            <div style="font-size: 12px; color: #aaa; margin-bottom: 3px;">📧 ${escapeHtml(member.email || 'N/A')}</div>
                            <div style="font-size: 12px; color: #aaa; margin-bottom: 6px;">📱 ${escapeHtml(member.phone || 'N/A')}</div>
                            ${githubLink}
                        </div>
                    </td>
                `;
            } else {
                memberCells += `
                    <td>
                        <div style="padding: 8px; background: #1a1a1a; border-radius: 6px; text-align: center;">
                            <span style="color: #666; font-size: 12px;">No data</span>
                        </div>
                    </td>
                `;
            }
        }
        
        return `
            <tr>
                <td>${reg.id}</td>
                <td><strong style="color: #7b61ff;">${escapeHtml(reg.team_name || 'N/A')}</strong></td>
                <td>${leadDetails}</td>
                <td><span style="color: #aaa; font-size: 13px;">🎓 ${escapeHtml(reg.university || 'N/A')}</span></td>
                ${memberCells}
                <td>${paymentStatus}</td>
                <td style="font-weight: 600; color: #4caf50;">₹${reg.payment_amount || 0}</td>
            </tr>
        `;
    }).join('');
}

// Export functions
function exportAllRegistrations() {
    exportToCSV(allRegistrations, 'all_registrations');
}

function exportPaidRegistrations() {
    const paid = allRegistrations.filter(r => r.payment_status === 'completed');
    exportToCSV(paid, 'paid_registrations');
}

function exportFailedRegistrations() {
    const failed = allRegistrations.filter(r => r.payment_status === 'failed');
    exportToCSV(failed, 'failed_registrations');
}

function exportTeam2() {
    const teams = allRegistrations.filter(r => r.team_size === 2);
    exportToCSV(teams, '2_member_teams');
}

function exportTeam3() {
    const teams = allRegistrations.filter(r => r.team_size === 3);
    exportToCSV(teams, '3_member_teams');
}

function exportTeam4() {
    const teams = allRegistrations.filter(r => r.team_size === 4);
    exportToCSV(teams, '4_member_teams');
}

function exportQualifiedTeams() {
    const qualified = allRegistrations.filter(r => r.payment_status === 'completed');
    exportToCSV(qualified, 'qualified_teams');
}

function exportDashboardReport() {
    const reportData = [{
        'Total Registrations': allRegistrations.length,
        'Paid Teams': allRegistrations.filter(r => r.payment_status === 'completed').length,
        'Pending Payments': allRegistrations.filter(r => r.payment_status === 'pending').length,
        'Failed Payments': allRegistrations.filter(r => r.payment_status === 'failed').length,
        'Total Revenue': allRegistrations.reduce((sum, r) => r.payment_status === 'completed' ? sum + (r.payment_amount || 0) : sum, 0),
        '2-Member Teams': allRegistrations.filter(r => r.team_size === 2).length,
        '3-Member Teams': allRegistrations.filter(r => r.team_size === 3).length,
        '4-Member Teams': allRegistrations.filter(r => r.team_size === 4).length
    }];
    downloadCSV(reportData, 'dashboard_report');
}

// Generic CSV export function
function exportToCSV(data, filename) {
    if (!data || data.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }
    
    const csvData = data.map(reg => {
        return {
            'ID': reg.id,
            'Team Name': reg.team_name,
            'Lead Name': reg.lead_name,
            'Lead Email': reg.lead_email,
            'Lead Phone': reg.contact_phone || '',
            'Lead GitHub': reg.lead_github || '',
            'Member 2 Name': reg.member2_name || '',
            'Member 2 Email': reg.member2_email || '',
            'Member 2 Phone': reg.member2_phone || '',
            'Member 2 GitHub': reg.member2_github || '',
            'Member 3 Name': reg.member3_name || '',
            'Member 3 Email': reg.member3_email || '',
            'Member 3 Phone': reg.member3_phone || '',
            'Member 3 GitHub': reg.member3_github || '',
            'Member 4 Name': reg.member4_name || '',
            'Member 4 Email': reg.member4_email || '',
            'Member 4 Phone': reg.member4_phone || '',
            'Member 4 GitHub': reg.member4_github || '',
            'University': reg.university || '',
            'Team Size': reg.team_size,
            'Category': reg.category || 'student',
            'Idea Abstract': (reg.idea_abstract || '').substring(0, 500),
            'Prototype Link': reg.prototype_link || '',
            'Payment Status': reg.payment_status,
            'Payment Amount': reg.payment_amount,
            'Transaction ID': reg.payment_id || '',
            'Payment Date': reg.payment_date || '',
            'Registration Date': reg.registration_date,
            'Decline Reason': reg.decline_reason || ''
        };
    });
    
    downloadCSV(csvData, filename);
}

// Approve payment
window.approvePayment = async function(regId) {
    if (!confirm('Approve this payment?')) return;
    
    try {
        const response = await fetch(`/api/admin/approve-payment/${regId}`, { method: 'POST' });
        if (!response.ok) throw new Error('Failed to approve payment');
        
        const result = await response.json();
        showNotification(result.message || 'Payment approved!', 'success');
        loadAllRegistrations();
        loadDashboardStats();
    } catch (error) {
        showNotification('Failed to approve payment: ' + error.message, 'error');
    }
}

// Decline payment
window.declinePayment = async function(regId) {
    const reason = prompt('Enter reason for declining payment (optional):');
    if (reason === null) return;
    if (!confirm('Decline this payment?')) return;
    
    try {
        const response = await fetch(`/api/admin/decline-payment/${regId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ reason: reason || 'Payment declined by admin' })
        });
        
        if (!response.ok) throw new Error('Failed to decline payment');
        
        const result = await response.json();
        showNotification(result.message || 'Payment declined!', 'success');
        loadAllRegistrations();
        loadDashboardStats();
    } catch (error) {
        showNotification('Failed to decline payment: ' + error.message, 'error');
    }
}

// Reset registration
window.resetRegistration = async function(regId, teamName) {
    const confirmation = confirm(
        `⚠️ RESET REGISTRATION\n\n` +
        `Team: ${teamName}\n\n` +
        `This will permanently delete this registration from the database.\n` +
        `The team will be able to re-register with fresh data.\n\n` +
        `Are you sure you want to proceed?`
    );
    
    if (!confirmation) return;
    
    // Double confirmation for safety
    const doubleCheck = prompt('Type "RESET" to confirm deletion:');
    if (doubleCheck !== 'RESET') {
        showNotification('Reset cancelled - confirmation text did not match', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`/api/admin/reset-registration/${regId}`, {
            method: 'POST'
        });
        
        if (!response.ok) throw new Error('Failed to reset registration');
        
        const result = await response.json();
        showNotification(result.message || 'Registration reset successfully!', 'success');
        loadAllRegistrations();
        loadDashboardStats();
    } catch (error) {
        showNotification('Failed to reset registration: ' + error.message, 'error');
    }
}

// Download CSV
function downloadCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `${filename}_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showNotification('CSV exported successfully!', 'success');
}

// Convert to CSV
function convertToCSV(data) {
    if (!data || data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const rows = data.map(row => 
        headers.map(header => {
            const value = row[header] || '';
            const escaped = String(value).replace(/"/g, '""');
            return escaped.includes(',') || escaped.includes('\n') ? `"${escaped}"` : escaped;
        }).join(',')
    );
    
    return [headers.join(','), ...rows].join('\n');
}

// Filter registrations
function filterRegistrations(e) {
    const filter = e.target.value;
    let filtered = allRegistrations;
    
    if (filter !== 'all') {
        filtered = allRegistrations.filter(r => r.payment_status === filter);
    }
    
    displayAllRegistrations(filtered);
}

// Get payment status badge
function getPaymentStatusBadge(status) {
    const badges = {
        'completed': '<span class="status-badge status-completed">✅ Paid</span>',
        'verified': '<span class="status-badge status-completed">✅ Verified</span>',
        'pending': '<span class="status-badge status-pending">⏳ Pending</span>',
        'pending_review': '<span class="status-badge status-warning">⚠️ Review</span>',
        'failed': '<span class="status-badge status-failed">❌ Failed</span>'
    };
    return badges[status] || badges['pending'];
}

// Switch tab
function switchTab(tabName) {
    const btn = document.querySelector(`[data-tab="${tabName}"]`);
    if (btn) btn.click();
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.innerHTML = `
        <div style="position: fixed; bottom: 20px; right: 20px; background: ${type === 'error' ? '#f44336' : type === 'success' ? '#4caf50' : type === 'warning' ? '#ff9800' : '#2196f3'}; color: white; padding: 16px 24px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 10000; font-size: 14px; animation: slideIn 0.3s ease;">
            ${message}
        </div>
    `;
    document.body.appendChild(notification);
    setTimeout(() => notification.remove(), 3000);
}

// Escape HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// View screenshot
window.viewScreenshot = function(screenshotPath) {
    const filename = screenshotPath.split(/[\\/]/).pop();
    const screenshotUrl = `/api/payment-screenshot/${filename}`;
    
    const modal = document.createElement('div');
    modal.style.cssText = 'position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.9); z-index: 10000; display: flex; align-items: center; justify-content: center; padding: 20px;';
    
    modal.innerHTML = `
        <div style="position: relative; max-width: 90%; max-height: 90%; background: white; border-radius: 12px; padding: 20px;">
            <button onclick="this.parentElement.parentElement.remove()" 
                style="position: absolute; top: 10px; right: 10px; background: #ff4444; color: white; border: none; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; font-size: 20px;">×</button>
            <h3 style="margin: 0 0 15px 0; color: #333;">Payment Screenshot</h3>
            <img src="${screenshotUrl}" style="max-width: 100%; max-height: 70vh; display: block; margin: 0 auto; border-radius: 8px;" alt="Payment Screenshot">
            <div style="margin-top: 15px; text-align: center;">
                <a href="${screenshotUrl}" download style="display: inline-block; padding: 10px 20px; background: #667eea; color: white; text-decoration: none; border-radius: 6px; font-weight: 600;">📥 Download</a>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    modal.addEventListener('click', (e) => { if (e.target === modal) modal.remove(); });
};

// Show full abstract
window.showFullAbstract = function(teamName, abstract) {
    const modal = document.createElement('div');
    modal.style.cssText = 'position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.9); z-index: 10000; display: flex; align-items: center; justify-content: center; padding: 20px;';
    
    modal.innerHTML = `
        <div style="position: relative; max-width: 800px; width: 100%; background: #1a1a1a; border-radius: 12px; padding: 30px; border: 1px solid #333;">
            <button onclick="this.parentElement.parentElement.remove()" 
                style="position: absolute; top: 15px; right: 15px; background: #ff4444; color: white; border: none; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; font-size: 20px;">×</button>
            <h3 style="margin: 0 0 20px 0; color: #7b61ff; font-size: 24px;">💡 Idea Abstract</h3>
            <h4 style="margin: 0 0 15px 0; color: #fff; font-size: 18px;">${teamName}</h4>
            <div style="max-height: 60vh; overflow-y: auto; padding: 20px; background: #2a2a2a; border-radius: 8px;">
                <p style="color: #ccc; line-height: 1.8; font-size: 15px; white-space: pre-wrap;">${abstract}</p>
            </div>
            <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid #333; color: #999; font-size: 13px;">
                Word Count: ${abstract.split(/\s+/).filter(w => w.length > 0).length} words
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    modal.addEventListener('click', (e) => { if (e.target === modal) modal.remove(); });
};

// Add CSS styles
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(400px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    .status-badge {
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }
    .status-completed { background: #e8f5e9; color: #2e7d32; }
    .status-pending { background: #fff3e0; color: #e65100; }
    .status-warning { background: #fff3cd; color: #856404; }
    .status-failed { background: #ffebee; color: #c62828; }
`;
document.head.appendChild(style);
