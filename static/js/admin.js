// Admin Dashboard JavaScript

// Toggle form visibility
function toggleForm(formId) {
    const form = document.getElementById(formId);
    if (form.style.display === 'none') {
        form.style.display = 'block';
    } else {
        form.style.display = 'none';
    }
}

// Helper function to get cookie value
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return '';
}

// Handle student form submission
document.addEventListener('DOMContentLoaded', function() {
    const studentForm = document.getElementById('studentForm');
    const instructorForm = document.getElementById('instructorForm');

    if (studentForm) {
        studentForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const formData = new FormData(studentForm);
            const data = {
                username: formData.get('username'),
                email: formData.get('email'),
                full_name: formData.get('full_name'),
                password: formData.get('password'),
                skill_level: formData.get('skill_level'),
                preferred_location: formData.get('preferred_location')
            };

            try {
                const token = getCookie('access_token').replace('Bearer ', '');
                const response = await fetch('/api/admin/students', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (response.ok) {
                    alert('Student created successfully!');
                    window.location.reload();
                } else {
                    alert('Error: ' + (result.detail || 'Failed to create student'));
                }
            } catch (error) {
                console.error('Error:', error);
                alert('Error: Failed to connect to server');
            }
        });
    }

    if (instructorForm) {
        instructorForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const formData = new FormData(instructorForm);
            const data = {
                username: formData.get('username'),
                email: formData.get('email'),
                full_name: formData.get('full_name'),
                password: formData.get('password'),
                specialty: formData.get('specialty'),
                location_preference: formData.get('location_preference')
            };

            try {
                const token = getCookie('access_token').replace('Bearer ', '');
                const response = await fetch('/api/admin/instructors', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (response.ok) {
                    alert('Instructor created successfully!');
                    window.location.reload();
                } else {
                    alert('Error: ' + (result.detail || 'Failed to create instructor'));
                }
            } catch (error) {
                console.error('Error:', error);
                alert('Error: Failed to connect to server');
            }
        });
    }
});
