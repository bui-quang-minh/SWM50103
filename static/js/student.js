// Student Dashboard JavaScript

// Global variables to store match data
let currentMatch = null;
let currentBookingData = null;

document.addEventListener('DOMContentLoaded', function() {
    const bookingForm = document.getElementById('bookingForm');
    const matchPreview = document.getElementById('matchPreview');
    const matchDetails = document.getElementById('matchDetails');
    const bookingResult = document.getElementById('bookingResult');
    const resultContent = document.getElementById('resultContent');
    const acceptBtn = document.getElementById('acceptBtn');
    const declineBtn = document.getElementById('declineBtn');

    // Set minimum date to today
    const lessonDateInput = document.getElementById('lessonDate');
    const today = new Date().toISOString().split('T')[0];
    lessonDateInput.setAttribute('min', today);

    // Step 1: Find best match
    bookingForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        // Get form values
        const lessonDate = document.getElementById('lessonDate').value;
        const lessonTime = document.getElementById('lessonTime').value;
        const location = document.getElementById('location').value;
        const duration = document.getElementById('duration').value;

        // Combine date and time into ISO format
        const startTimeISO = `${lessonDate}T${lessonTime}:00`;

        // Get student ID and skill level
        const studentId = parseInt(document.querySelector('[data-student-id]')?.getAttribute('data-student-id') || '1');
        const skillLevel = document.querySelector('.info-card p:nth-child(3)')?.textContent.split(': ')[1] || 'CoBan';

        // Store booking data for later
        currentBookingData = {
            student_id: studentId,
            start_time_iso: startTimeISO,
            location: location,
            duration_minutes: parseInt(duration),
            skill_level: skillLevel
        };

        try {
            // Disable submit button
            const submitBtn = bookingForm.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.textContent = 'Finding best match...';

            // Hide previous results
            matchPreview.style.display = 'none';
            bookingResult.style.display = 'none';

            // Call the allotment API to find best match
            const response = await fetch(`/api/allotment/find-pair?start_time_iso=${encodeURIComponent(startTimeISO)}&location=${encodeURIComponent(location)}&student_level=${encodeURIComponent(skillLevel)}`);

            const data = await response.json();

            if (response.ok) {
                // Store match data
                currentMatch = data.best_match;

                // Show match preview
                matchDetails.innerHTML = `
                    <div class="match-info">
                        <p><strong>📅 Date & Time:</strong> ${lessonDate} at ${lessonTime}</p>
                        <p><strong>📍 Location:</strong> ${location}</p>
                        <p><strong>⏱️ Duration:</strong> ${duration} minutes</p>
                        <hr style="margin: 15px 0; border: none; border-top: 1px solid #e2e8f0;">
                        <p><strong>👨‍🏫 Assigned Instructor ID:</strong> ${currentMatch.instructor_id}</p>
                        <p><strong>🚗 Assigned Vehicle ID:</strong> ${currentMatch.vehicle_id}</p>
                        <p><strong>⭐ Match Score:</strong> ${currentMatch.score} / 35</p>
                        <div style="margin-top: 15px; padding: 10px; background-color: #e0f2fe; border-radius: 6px;">
                            <p style="margin: 0; font-size: 14px;">
                                ${getScoreExplanation(currentMatch.score)}
                            </p>
                        </div>
                    </div>
                `;
                matchPreview.style.display = 'block';

                // Scroll to preview
                matchPreview.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            } else {
                // Show error
                bookingResult.style.display = 'block';
                resultContent.innerHTML = `
                    <div class="alert alert-error">
                        <p><strong>No match found:</strong> ${data.detail || 'No available instructors or vehicles for this time slot.'}</p>
                    </div>
                `;
            }

            // Re-enable submit button
            submitBtn.disabled = false;
            submitBtn.textContent = 'Find Best Match';

        } catch (error) {
            console.error('Error:', error);
            bookingResult.style.display = 'block';
            resultContent.innerHTML = `
                <div class="alert alert-error">
                    <p><strong>Error:</strong> Failed to connect to server. Please try again.</p>
                </div>
            `;

            // Re-enable submit button
            const submitBtn = bookingForm.querySelector('button[type="submit"]');
            submitBtn.disabled = false;
            submitBtn.textContent = 'Find Best Match';
        }
    });

    // Step 2: Accept booking
    acceptBtn.addEventListener('click', async function() {
        if (!currentMatch || !currentBookingData) {
            alert('No match data available');
            return;
        }

        try {
            // Disable buttons
            acceptBtn.disabled = true;
            declineBtn.disabled = true;
            acceptBtn.textContent = 'Booking...';

            // Get access token from cookie
            const token = getCookie('access_token').replace('Bearer ', '');

            // Book the session
            const response = await fetch('/api/sessions/book', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(currentBookingData)
            });

            const data = await response.json();

            if (response.ok) {
                // Hide match preview
                matchPreview.style.display = 'none';

                // Show success message
                bookingResult.style.display = 'block';
                resultContent.innerHTML = `
                    <div class="alert alert-success">
                        <p><strong>✅ Lesson booked successfully!</strong></p>
                        <p><strong>Session ID:</strong> ${data.session_id}</p>
                        <p><strong>Instructor ID:</strong> ${data.allotment.instructor_id}</p>
                        <p><strong>Vehicle ID:</strong> ${data.allotment.vehicle_id}</p>
                        <p><strong>Match Score:</strong> ${data.allotment.score} / 35</p>
                        <p style="margin-top: 15px;">Refreshing page to show your new lesson...</p>
                    </div>
                `;

                // Reset form
                bookingForm.reset();

                // Refresh page after 2 seconds
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            } else {
                // Show error
                bookingResult.style.display = 'block';
                resultContent.innerHTML = `
                    <div class="alert alert-error">
                        <p><strong>Booking failed:</strong> ${data.detail || 'An error occurred'}</p>
                    </div>
                `;

                // Re-enable buttons
                acceptBtn.disabled = false;
                declineBtn.disabled = false;
                acceptBtn.textContent = 'Accept & Book';
            }

        } catch (error) {
            console.error('Error:', error);
            bookingResult.style.display = 'block';
            resultContent.innerHTML = `
                <div class="alert alert-error">
                    <p><strong>Error:</strong> Failed to book session. Please try again.</p>
                </div>
            `;

            // Re-enable buttons
            acceptBtn.disabled = false;
            declineBtn.disabled = false;
            acceptBtn.textContent = 'Accept & Book';
        }
    });

    // Step 3: Decline booking
    declineBtn.addEventListener('click', function() {
        // Hide match preview
        matchPreview.style.display = 'none';

        // Clear stored data
        currentMatch = null;
        currentBookingData = null;

        // Show decline message
        bookingResult.style.display = 'block';
        resultContent.innerHTML = `
            <div class="alert" style="background-color: #f1f5f9; color: #475569; border: 1px solid #cbd5e1;">
                <p><strong>Booking declined.</strong> You can search for another time slot above.</p>
            </div>
        `;

        // Hide message after 3 seconds
        setTimeout(() => {
            bookingResult.style.display = 'none';
        }, 3000);
    });

    // Step 4: Handle session cancellation
    document.querySelectorAll('.cancel-session').forEach(button => {
        button.addEventListener('click', async function() {
            const sessionId = this.getAttribute('data-session-id');

            if (!confirm('Are you sure you want to cancel this lesson?')) {
                return;
            }

            try {
                // Disable button
                this.disabled = true;
                this.textContent = 'Cancelling...';

                // Get access token from cookie
                const token = getCookie('access_token').replace('Bearer ', '');

                // Cancel the session
                const response = await fetch(`/api/sessions/${sessionId}`, {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });

                const data = await response.json();

                if (response.ok) {
                    // Show success message
                    alert('Lesson cancelled successfully!');

                    // Refresh page to show updated status
                    window.location.reload();
                } else {
                    alert(`Failed to cancel lesson: ${data.detail || 'An error occurred'}`);

                    // Re-enable button
                    this.disabled = false;
                    this.textContent = 'Cancel';
                }
            } catch (error) {
                console.error('Error:', error);
                alert('Failed to cancel lesson. Please try again.');

                // Re-enable button
                this.disabled = false;
                this.textContent = 'Cancel';
            }
        });
    });
});

// Helper function to get cookie value
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return '';
}

// Helper function to explain score
function getScoreExplanation(score) {
    let explanation = [];

    if (score >= 20) {
        explanation.push('✓ Instructor specialty matches your skill level (+20)');
    }

    if (score >= 30) {
        explanation.push('✓ Instructor prefers this location (+10)');
    }

    if (score >= 35) {
        explanation.push('✓ Vehicle type is ideal for your level (+5)');
    }

    if (score === 35) {
        return '<strong>Perfect Match!</strong> ' + explanation.join(' | ');
    } else if (score >= 20) {
        return '<strong>Great Match!</strong> ' + explanation.join(' | ');
    } else {
        return '<strong>Good Match!</strong> Available instructor and vehicle found.';
    }
}
