const API_URL = window.location.origin;
let currentPage = 1;
let perPage = 10;
let totalPages = 1;
let searchQuery = '';
let searchTimeout;

if (!localStorage.getItem('token')) {
    window.location.href = '/';
}

document.getElementById('userEmail').textContent = localStorage.getItem('email');

async function fetchLeads() {
    try {
        const response = await fetch(`${API_URL}/api/leads?page=${currentPage}&per_page=${perPage}&search=${searchQuery}`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.status === 401) {
            logout();
            return;
        }
        
        const data = await response.json();
        
        if (response.ok) {
            displayLeads(data.leads);
            updatePagination(data.total, data.page, data.total_pages);
        }
    } catch (error) {
        console.error('Error fetching leads:', error);
        alert('Error loading leads. Please try again.');
    }
}

function displayLeads(leads) {
    const tbody = document.getElementById('leadsTableBody');
    
    if (leads.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="px-6 py-8 text-center text-gray-500">
                    <i class="fas fa-inbox text-4xl mb-2"></i>
                    <p>No leads found</p>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = leads.map(lead => `
        <tr class="hover:bg-gray-50 transition">
            <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex items-center">
                    <div class="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center mr-3">
                        <i class="fas fa-user text-purple-600"></i>
                    </div>
                    <div class="font-medium text-gray-900">${escapeHtml(lead.name)}</div>
                </div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-gray-600">
                <i class="fas fa-envelope text-gray-400 mr-2"></i>${escapeHtml(lead.email)}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-gray-600">
                <i class="fas fa-phone text-gray-400 mr-2"></i>${escapeHtml(lead.phone || 'N/A')}
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
                <span class="status-badge status-${lead.status.toLowerCase().replace(' ', '-')}">
                    ${lead.status}
                </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm">
                <button onclick="openEditModal(${lead.id})" class="text-blue-600 hover:text-blue-800 mr-3">
                    <i class="fas fa-edit"></i> Edit
                </button>
                <button onclick="deleteLead(${lead.id})" class="text-red-600 hover:text-red-800">
                    <i class="fas fa-trash"></i> Delete
                </button>
            </td>
        </tr>
    `).join('');
}

function updatePagination(total, page, pages) {
    totalPages = pages;
    const start = (page - 1) * perPage + 1;
    const end = Math.min(page * perPage, total);
    
    document.getElementById('paginationInfo').textContent = 
        `Showing ${start}-${end} of ${total} leads`;
    
    const buttonsHtml = [];
    
    buttonsHtml.push(`
        <button 
            onclick="changePage(${page - 1})" 
            ${page === 1 ? 'disabled' : ''}
            class="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
            <i class="fas fa-chevron-left"></i>
        </button>
    `);
    
    for (let i = 1; i <= pages; i++) {
        if (i === 1 || i === pages || (i >= page - 1 && i <= page + 1)) {
            buttonsHtml.push(`
                <button 
                    onclick="changePage(${i})" 
                    class="px-4 py-2 ${i === page ? 'bg-purple-500 text-white' : 'bg-white text-gray-700'} border border-gray-300 rounded-lg hover:bg-purple-100"
                >
                    ${i}
                </button>
            `);
        } else if (i === page - 2 || i === page + 2) {
            buttonsHtml.push(`<span class="px-2">...</span>`);
        }
    }
    
    buttonsHtml.push(`
        <button 
            onclick="changePage(${page + 1})" 
            ${page === pages ? 'disabled' : ''}
            class="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
            <i class="fas fa-chevron-right"></i>
        </button>
    `);
    
    document.getElementById('paginationButtons').innerHTML = buttonsHtml.join('');
}

function changePage(page) {
    if (page >= 1 && page <= totalPages) {
        currentPage = page;
        fetchLeads();
    }
}

document.getElementById('searchInput').addEventListener('input', (e) => {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        searchQuery = e.target.value;
        currentPage = 1;
        fetchLeads();
    }, 500);
});

function openAddModal() {
    document.getElementById('addModal').classList.add('active');
    document.getElementById('addLeadForm').reset();
}

function closeAddModal() {
    document.getElementById('addModal').classList.remove('active');
}

function openEditModal(leadId) {
    const token = localStorage.getItem('token');
    
    fetch(`${API_URL}/api/leads`, {
        headers: {
            'Authorization': `Bearer ${token}`
        }
    })
    .then(response => response.json())
    .then(data => {
        const lead = data.leads.find(l => l.id === leadId);
        if (lead) {
            document.getElementById('editLeadId').value = lead.id;
            document.getElementById('editName').value = lead.name;
            document.getElementById('editEmail').value = lead.email;
            document.getElementById('editPhone').value = lead.phone || '';
            document.getElementById('editStatus').value = lead.status;
            document.getElementById('editModal').classList.add('active');
        }
    });
}

function closeEditModal() {
    document.getElementById('editModal').classList.remove('active');
}

document.getElementById('addLeadForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const leadData = {
        name: document.getElementById('addName').value,
        email: document.getElementById('addEmail').value,
        phone: document.getElementById('addPhone').value,
        status: document.getElementById('addStatus').value
    };
    
    try {
        const response = await fetch(`${API_URL}/api/leads`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(leadData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            closeAddModal();
            fetchLeads();
            alert('Lead added successfully!');
        } else {
            alert(data.message || 'Error adding lead');
        }
    } catch (error) {
        console.error('Error adding lead:', error);
        alert('Error adding lead. Please try again.');
    }
});

document.getElementById('editLeadForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const leadId = document.getElementById('editLeadId').value;
    const leadData = {
        name: document.getElementById('editName').value,
        email: document.getElementById('editEmail').value,
        phone: document.getElementById('editPhone').value,
        status: document.getElementById('editStatus').value
    };
    
    try {
        const response = await fetch(`${API_URL}/api/leads/${leadId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(leadData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            closeEditModal();
            fetchLeads();
            alert('Lead updated successfully!');
        } else {
            alert(data.message || 'Error updating lead');
        }
    } catch (error) {
        console.error('Error updating lead:', error);
        alert('Error updating lead. Please try again.');
    }
});

async function deleteLead(leadId) {
    if (!confirm('Are you sure you want to delete this lead?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/leads/${leadId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            fetchLeads();
            alert('Lead deleted successfully!');
        } else {
            alert(data.message || 'Error deleting lead');
        }
    } catch (error) {
        console.error('Error deleting lead:', error);
        alert('Error deleting lead. Please try again.');
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('email');
    window.location.href = '/';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

fetchLeads();
