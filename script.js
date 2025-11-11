// Campaign Tracker Application
class CampaignTracker {
    constructor() {
        this.campaigns = this.loadCampaigns();
        this.currentFilter = 'all';
        this.init();
    }

    init() {
        this.setupNavigation();
        this.setupMobileMenu();
        this.setupFormHandlers();
        this.setupFilterHandlers();
        this.setupModalHandlers();
        this.renderCampaigns();
        this.updateAnalytics();
    }

    // Local Storage Management
    loadCampaigns() {
        const stored = localStorage.getItem('campaigns');
        return stored ? JSON.parse(stored) : [];
    }

    saveCampaigns() {
        localStorage.setItem('campaigns', JSON.stringify(this.campaigns));
    }

    // Navigation
    setupNavigation() {
        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const page = link.dataset.page;
                this.navigateToPage(page);
            });
        });
    }

    navigateToPage(page) {
        // Update nav links
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            if (link.dataset.page === page) {
                link.classList.add('active');
            }
        });

        // Update pages
        document.querySelectorAll('.page').forEach(p => {
            p.classList.remove('active');
        });
        document.getElementById(`${page}-page`).classList.add('active');

        // Close mobile menu
        document.getElementById('navMenu').classList.remove('active');
        document.getElementById('mobileMenuToggle').classList.remove('active');

        // Update analytics if navigating to analytics page
        if (page === 'analytics') {
            this.updateAnalytics();
        }
    }

    setupMobileMenu() {
        const toggle = document.getElementById('mobileMenuToggle');
        const menu = document.getElementById('navMenu');

        toggle.addEventListener('click', () => {
            toggle.classList.toggle('active');
            menu.classList.toggle('active');
        });
    }

    // Form Handlers
    setupFormHandlers() {
        const form = document.getElementById('campaignForm');
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.addCampaign();
        });
    }

    addCampaign() {
        const campaign = {
            id: Date.now().toString(),
            name: document.getElementById('campaignName').value,
            startDate: document.getElementById('startDate').value,
            endDate: document.getElementById('endDate').value,
            status: document.getElementById('status').value,
            budget: document.getElementById('budget').value || 'Not specified',
            description: document.getElementById('description').value || 'No description',
            precodeValue: document.getElementById('precodeValue').value || 'None',
            customValue: document.getElementById('customValue').value || '',
            createdAt: new Date().toISOString()
        };

        this.campaigns.push(campaign);
        this.saveCampaigns();
        this.renderCampaigns();
        this.updateAnalytics();

        // Show success message
        this.showNotification('Campaign added successfully!');

        // Reset form and navigate to campaigns
        document.getElementById('campaignForm').reset();
        this.navigateToPage('campaigns');
    }

    showNotification(message) {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 80px;
            right: 20px;
            background-color: #10b981;
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 0.5rem;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            z-index: 3000;
            animation: slideInRight 0.3s ease-out;
        `;
        notification.textContent = message;
        document.body.appendChild(notification);

        setTimeout(() => {
            notification.style.animation = 'fadeOut 0.3s ease-out';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }

    // Filter Handlers
    setupFilterHandlers() {
        const filterBtns = document.querySelectorAll('.filter-btn');
        filterBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                filterBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                this.currentFilter = btn.dataset.filter;
                this.renderCampaigns();
            });
        });
    }

    // Campaign Rendering
    renderCampaigns() {
        const grid = document.getElementById('campaignsGrid');
        const emptyState = document.getElementById('emptyState');

        let filtered = this.campaigns;
        if (this.currentFilter !== 'all') {
            filtered = this.campaigns.filter(c => c.status === this.currentFilter);
        }

        if (filtered.length === 0) {
            grid.style.display = 'none';
            emptyState.classList.add('show');
        } else {
            grid.style.display = 'grid';
            emptyState.classList.remove('show');
            grid.innerHTML = filtered.map(campaign => this.createCampaignCard(campaign)).join('');

            // Add click handlers to cards
            grid.querySelectorAll('.campaign-card').forEach(card => {
                card.addEventListener('click', () => {
                    this.showCampaignDetails(card.dataset.id);
                });
            });
        }
    }

    createCampaignCard(campaign) {
        const startDate = new Date(campaign.startDate).toLocaleDateString();
        const endDate = new Date(campaign.endDate).toLocaleDateString();

        return `
            <div class="campaign-card ${campaign.status}" data-id="${campaign.id}">
                <div class="campaign-header">
                    <div>
                        <div class="campaign-name">${campaign.name}</div>
                    </div>
                    <span class="status-badge ${campaign.status}">${campaign.status}</span>
                </div>
                <div class="campaign-info">
                    <div class="info-row">
                        <span class="info-label">Start Date:</span>
                        <span>${startDate}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">End Date:</span>
                        <span>${endDate}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Budget:</span>
                        <span>${campaign.budget}</span>
                    </div>
                    ${campaign.precodeValue !== 'None' ? `
                        <div class="precode-value">
                            Precode: <strong>${campaign.precodeValue}</strong>
                        </div>
                    ` : ''}
                    ${campaign.customValue ? `
                        <div class="precode-value">
                            Custom: <strong>${campaign.customValue}</strong>
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
    }

    // Modal Handlers
    setupModalHandlers() {
        const modal = document.getElementById('campaignModal');
        const closeBtn = modal.querySelector('.close-modal');

        closeBtn.addEventListener('click', () => {
            modal.classList.remove('show');
        });

        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.remove('show');
            }
        });
    }

    showCampaignDetails(campaignId) {
        const campaign = this.campaigns.find(c => c.id === campaignId);
        if (!campaign) return;

        const modal = document.getElementById('campaignModal');
        const modalBody = document.getElementById('modalBody');

        const startDate = new Date(campaign.startDate).toLocaleDateString();
        const endDate = new Date(campaign.endDate).toLocaleDateString();
        const createdDate = new Date(campaign.createdAt).toLocaleString();

        modalBody.innerHTML = `
            <div class="modal-header">
                <h2 class="modal-title">${campaign.name}</h2>
                <span class="status-badge ${campaign.status}">${campaign.status}</span>
            </div>
            <div class="modal-info">
                <div class="modal-info-row">
                    <span class="modal-info-label">Status:</span>
                    <span class="modal-info-value">${campaign.status}</span>
                </div>
                <div class="modal-info-row">
                    <span class="modal-info-label">Start Date:</span>
                    <span class="modal-info-value">${startDate}</span>
                </div>
                <div class="modal-info-row">
                    <span class="modal-info-label">End Date:</span>
                    <span class="modal-info-value">${endDate}</span>
                </div>
                <div class="modal-info-row">
                    <span class="modal-info-label">Budget:</span>
                    <span class="modal-info-value">${campaign.budget}</span>
                </div>
                <div class="modal-info-row">
                    <span class="modal-info-label">Precode Value:</span>
                    <span class="modal-info-value">${campaign.precodeValue}</span>
                </div>
                ${campaign.customValue ? `
                    <div class="modal-info-row">
                        <span class="modal-info-label">Custom Value:</span>
                        <span class="modal-info-value">${campaign.customValue}</span>
                    </div>
                ` : ''}
                <div class="modal-info-row">
                    <span class="modal-info-label">Description:</span>
                    <span class="modal-info-value">${campaign.description}</span>
                </div>
                <div class="modal-info-row">
                    <span class="modal-info-label">Created At:</span>
                    <span class="modal-info-value">${createdDate}</span>
                </div>
            </div>
            <div class="modal-actions">
                <button class="btn btn-secondary" onclick="tracker.changeStatus('${campaign.id}')">Change Status</button>
                <button class="btn btn-primary" onclick="tracker.deleteCampaign('${campaign.id}')" style="background-color: #ef4444;">Delete Campaign</button>
            </div>
        `;

        modal.classList.add('show');
    }

    changeStatus(campaignId) {
        const campaign = this.campaigns.find(c => c.id === campaignId);
        if (!campaign) return;

        const statuses = ['active', 'paused', 'stopped'];
        const currentIndex = statuses.indexOf(campaign.status);
        const nextIndex = (currentIndex + 1) % statuses.length;
        campaign.status = statuses[nextIndex];

        this.saveCampaigns();
        this.renderCampaigns();
        this.updateAnalytics();
        this.showCampaignDetails(campaignId);
        this.showNotification(`Campaign status changed to ${campaign.status}`);
    }

    deleteCampaign(campaignId) {
        if (confirm('Are you sure you want to delete this campaign?')) {
            this.campaigns = this.campaigns.filter(c => c.id !== campaignId);
            this.saveCampaigns();
            this.renderCampaigns();
            this.updateAnalytics();
            document.getElementById('campaignModal').classList.remove('show');
            this.showNotification('Campaign deleted successfully');
        }
    }

    // Analytics
    updateAnalytics() {
        const stats = this.calculateStats();

        document.getElementById('activeCount').textContent = stats.active;
        document.getElementById('pausedCount').textContent = stats.paused;
        document.getElementById('stoppedCount').textContent = stats.stopped;
        document.getElementById('totalCount').textContent = stats.total;

        this.renderChart(stats);
        this.renderTimeline();
    }

    calculateStats() {
        return {
            active: this.campaigns.filter(c => c.status === 'active').length,
            paused: this.campaigns.filter(c => c.status === 'paused').length,
            stopped: this.campaigns.filter(c => c.status === 'stopped').length,
            total: this.campaigns.length
        };
    }

    renderChart(stats) {
        const canvas = document.getElementById('analyticsChart');
        const ctx = canvas.getContext('2d');

        // Clear canvas
        canvas.width = canvas.offsetWidth;
        canvas.height = 400;

        if (stats.total === 0) {
            ctx.fillStyle = '#6b7280';
            ctx.font = '16px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('No campaigns to display', canvas.width / 2, canvas.height / 2);
            return;
        }

        const data = [
            { label: 'Active', value: stats.active, color: '#10b981' },
            { label: 'Paused', value: stats.paused, color: '#f59e0b' },
            { label: 'Stopped', value: stats.stopped, color: '#ef4444' }
        ];

        const total = stats.total;
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;
        const radius = Math.min(centerX, centerY) - 40;

        let currentAngle = -Math.PI / 2;

        // Draw pie chart
        data.forEach(item => {
            if (item.value > 0) {
                const sliceAngle = (item.value / total) * 2 * Math.PI;

                ctx.beginPath();
                ctx.fillStyle = item.color;
                ctx.moveTo(centerX, centerY);
                ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
                ctx.closePath();
                ctx.fill();

                // Draw label
                const labelAngle = currentAngle + sliceAngle / 2;
                const labelX = centerX + Math.cos(labelAngle) * (radius * 0.7);
                const labelY = centerY + Math.sin(labelAngle) * (radius * 0.7);

                ctx.fillStyle = 'white';
                ctx.font = 'bold 16px sans-serif';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText(item.value, labelX, labelY);

                currentAngle += sliceAngle;
            }
        });

        // Draw legend
        let legendY = 20;
        data.forEach(item => {
            ctx.fillStyle = item.color;
            ctx.fillRect(20, legendY, 15, 15);

            ctx.fillStyle = '#111827';
            ctx.font = '14px sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText(`${item.label}: ${item.value}`, 45, legendY + 12);

            legendY += 25;
        });
    }

    renderTimeline() {
        const timeline = document.getElementById('timelineChart');

        if (this.campaigns.length === 0) {
            timeline.innerHTML = '<p style="color: #6b7280; text-align: center; padding: 2rem;">No campaigns to display</p>';
            return;
        }

        const sorted = [...this.campaigns].sort((a, b) =>
            new Date(a.startDate) - new Date(b.startDate)
        );

        timeline.innerHTML = sorted.map(campaign => {
            const startDate = new Date(campaign.startDate).toLocaleDateString();
            const endDate = new Date(campaign.endDate).toLocaleDateString();

            return `
                <div class="timeline-item ${campaign.status}">
                    <div class="timeline-name">${campaign.name}</div>
                    <div class="timeline-dates">${startDate} - ${endDate}</div>
                    <span class="status-badge ${campaign.status}">${campaign.status}</span>
                </div>
            `;
        }).join('');
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes fadeOut {
        from {
            opacity: 1;
        }
        to {
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Initialize the application
let tracker;
document.addEventListener('DOMContentLoaded', () => {
    tracker = new CampaignTracker();
});
