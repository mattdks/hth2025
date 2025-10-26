function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const defaultView = {
    lat: 42.33630030658416,
    lon: -71.16838300049551,
    zoom: 15.5
}

// track which location is currently shown in the sidebar (if any)
let currentLocationCode = null;

var map = L.map('map').setView([42.33630030658416, -71.16838300049551], 15.5);

L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(map);

L.Control.Refocus = L.Control.extend({
    onAdd: function(map) {
        const btn = L.DomUtil.create('a', 'refocus-button leaflet-bar leaflet-control');
        btn.innerHTML = '⟳';
        btn.title = 'Refocus Map';
        btn.style.backgroundColor = 'white';
        btn.style.width = '33.2px';
        btn.style.height = '33.2px';
        btn.style.border = '2px solid rgba(0, 0, 0, 0.2)';
        btn.style.borderRadius = '5px';
        btn.style.cursor = 'pointer';
        btn.style.textAlign = 'center';
        btn.style.lineHeight = '33.2px';
        btn.style.fontSize = '20px';
        btn.style.textIndent = '2px';
        btn.style.font = 'bold, Lucida Console';

        btn.onclick = () => map.setView([defaultView.lat, defaultView.lon], defaultView.zoom);
        return btn;
    },
    onRemove: function(map) {}
});

L.control.refocus = function(opts) {
    return new L.Control.Refocus(opts);
};

L.control.refocus({position: 'topleft'}).addTo(map);

var eggIcon = L.icon({
    iconUrl: '/static/images/EggIcon.png',
    shadowUrl: '/static/images/EggShadow.png',

    iconSize: [28, 34],
    shadowSize: [19, 21],
    iconAnchor: [14, 33],
    shadowAnchor: [0, 20],
    popupAnchor: [0, -18]
})

fetch('/api/locations/')
    .then(response => response.json())
    .then(data => {
        data.locations.forEach(loc => {
            const marker = L.marker([loc.lat, loc.lon], {icon: eggIcon})
                .addTo(map)
                .bindPopup(`<strong>${loc.name}</strong>`);
            marker.on('click', () => {
                selectLocation(loc.code);
            });
            const listItem = document.createElement('li');
            listItem.className = 'list-group-item d-flex justify-content-between align-items-center';
            listItem.innerHTML = `
                <span>${loc.name}</span>
                <button class="btn btn-sm btn-outline-primary" onclick="selectLocation('${loc.code}')">View Posts</button>
            `;
            locationList.appendChild(listItem);
        });
    })
    .catch(error => {
        console.error('Error loading locations:', error);
    });

const toggleBtn = document.getElementById('toggleViewBtn');
const mapView = document.getElementById('mapView');
const listView = document.getElementById('listView');

function showListView() {
    mapView.style.display = 'none';
    listView.style.display = 'block';
    toggleBtn.textContent = 'Switch to Map View';
    list = document.getElementById('listView')

}

function showMapView() {
    listView.style.display = 'none';
    mapView.style.display = 'block';
    toggleBtn.textContent = 'Switch to List View';
}

// Default based on screen width
if (window.innerWidth < 768) {
    showListView();
} else {
    showMapView();
}

toggleBtn.addEventListener('click', () => {
    if (mapView.style.display === 'none') {
        showMapView();
    } else {
        showListView();
    }
});

function selectLocation(locationCode) {
    // remember current location so we can refresh if needed
    currentLocationCode = locationCode;
    //console.log("Fetching posts for:", locationCode);
    //shrink main panel, open sidebar
    document.getElementById('sidebar').classList.add('open');
    document.getElementById('sidebar').style.display = 'block';
    //get posts by location, add post cards to sidebar
    // add a cache-busting timestamp to avoid stale cached responses
    fetch(`/api/posts_by_location/?location_code=${locationCode}&_=${Date.now()}`)
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log("Fetched data:", data);

            const postList = document.getElementById('postList');
            const sidebarTitle = document.getElementById('sidebarTitle');

            console.log("Clearing post list");
            sidebarTitle.textContent = `Posts at ${data.location_name}`;
            postList.innerHTML = '';

            if (data.posts.length === 0) {
                postList.innerHTML = '<p>No active posts at this location.</p>';
                return;
            }

            data.posts.forEach(post => {
                const card = document.createElement('div');
                card.className = 'card mb-2';

                // Only show respond button if it's not your own post
                const respondButton = (post.is_own_post)
                    ? ''
                    : `<div class="mt-2">
                        <button class="btn btn-sm btn-outline-success" onclick="respondToPost(${post.id})">Respond</button>
                    </div>`;

                // Only show full details to the post owner. For others show a placeholder.
                const detailsHtml = post.is_own_post
                    ? `<p class="card-text">${post.details || ''}</p>`
                    : `<p class="card-text text-muted">Details are hidden until the poster confirms a match.</p>`;

                card.innerHTML = `
                    <div class="card-body">
                        <h5 class="card-title">${post.student_initials} (${post.class_year}, ${post.major})</h5>
                        ${detailsHtml}
                        <small class="text-muted">Posted at ${post.timestamp}</small>
                        ${respondButton}
                    </div>
                `;
                postList.appendChild(card);
            });
        })
        .catch(error => {
            console.error("Error loading posts:", error);
        });
}

function renderUserPosts(posts) {
    const list = document.getElementById('yourPostsList');
    list.innerHTML = '';

    if (posts.length === 0) {
        list.innerHTML = '<p>You have no active posts.</p>';
        return;
    }

    posts.forEach(post => {
        const card = document.createElement('div');
        card.className = 'card mb-2';
        card.innerHTML = `
            <div class="card-body">
                <h5 class="card-title">${post.student_initials} (${post.class_year}, ${post.major})</h5>
                <p class="card-text">${post.details}</p>
                <div class="mt-2">
                    <button class="btn btn-sm btn-outline-danger" onclick="deletePost(${post.id})">Delete Post</button>
                </div>
            </div>
        `;
        list.appendChild(card);
    });
}

function renderUserResponses(responses) {
    if (!Array.isArray(responses)) {
        console.error("Expected array of responses, got:", responses);
        return;
    }

    const list = document.getElementById('yourResponsesList');
    list.innerHTML = '';

    if (responses.length === 0) {
        list.innerHTML = '<p>You have no active responses.</p>';
        return;
    }

    responses.forEach(resp => {
        const card = document.createElement('div');
        card.className = 'card mb-2';

        const detailsHtml = resp.details_hidden
            ? `<p class="card-text text-muted">Details hidden until poster confirms the match.</p>`
            : `<p class="card-text">${resp.details}</p>`;

        card.innerHTML = `
            <div class="card-body">
                <h5 class="card-title">${resp.student_initials} (${resp.class_year}, ${resp.major})</h5>
                ${detailsHtml}
                <div class="mt-2">
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteResponse(${resp.id})">Delete Response</button>
                </div>
            </div>
        `;
        list.appendChild(card);
    });
}

document.getElementById('closeSidebarBtn').addEventListener('click', () => {
    const sidebar = document.getElementById('sidebar');
    sidebar.classList.remove('open');
    sidebar.style.display = 'none';

    const mainPanel = document.getElementById('mainPanel');
    mainPanel.style.flex = '1 1 auto'; // re-expand naturally
});

function respondToPost(postId) {
    console.log("respondToPost called with:", postId);  //should show a number

    fetch('/api/respond/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ post_id: postId })
    })
    .then(response => {
        if (!response.ok) throw new Error("Failed to respond");
        return response.json();
    })
    .then(data => {
        alert("Response submitted!");
        refreshUserResponses();
    })
    .catch(error => {
        console.error("Error submitting response:", error);
    });
}

document.addEventListener('DOMContentLoaded', () => {
    renderUserPosts(userPosts);
    renderUserResponses(userResponses);
});

function refreshUserPosts() {
    console.log("Refreshing posts...");
    fetch('/api/user_posts/')
        .then(response => response.json())
        .then(data => {
            console.log("Fetched posts:", data.posts);
            renderUserPosts(data.posts);
        });
}

function deletePost(postId) {
    fetch('/delete_post/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ post_id: postId })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert("Post deleted!");
            refreshUserPosts();
        } else {
            alert(data.error);
        }
    })
    .catch(error => {
        console.error("Error deleting post:", error);
    });
}

function deleteResponse(responseId) {
    fetch('/delete_response/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ response_id: responseId })
    })
    .then(response => {
        if (!response.ok) throw new Error('Failed to delete response');
        return response.json();
    })
    .then(data => {
        if (data.success) {
            alert("Response deleted!");
            refreshUserResponses(); // re-fetch and re-render
        } else {
            alert(data.error || 'Could not delete response');
        }
    })
    .catch(error => {
        console.error("Error deleting response:", error);
        alert('Error deleting response');
    });
}

document.addEventListener('DOMContentLoaded', () => {
    refreshUserPosts();
});

function checkForIncomingResponses() {
    fetch('/api/incoming_responses/')
        .then(response => response.json())
        .then(data => {
            if (data.responses.length > 0) {
                showResponseConfirmationView(data.responses[0]); // or show a list
            }
        });
}

function confirmResponse(responseId) {
    fetch('/api/confirm_response/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ response_id: responseId })
    })
    .then(res => {
        if (!res.ok) throw new Error("Failed to confirm match");
        return res.json();
    })
    .then(data => {
        // Use flat keys returned by the backend: responder_name and post_details
        document.getElementById('responseModalBody').innerHTML = `
            <p class="text-success">You confirmed the match! ${data.responder_name || 'Responder'} has been notified.</p>
            <p><strong>Your post:</strong> ${data.post_details || 'Details unavailable'}</p>
        `;
        document.getElementById('responseModalFooter').innerHTML = '';

        // Optional: auto-close modal after 3 seconds
        setTimeout(() => {
            const modalInstance = bootstrap.Modal.getInstance(document.getElementById('responseModal'));
            if (modalInstance) modalInstance.hide();
        }, 3000);

        // Optional: refresh dashboard or responses
        refreshUserPosts();
        refreshUserResponses();

        // Close the location sidebar and clear its contents so the old post disappears
        const sidebar = document.getElementById('sidebar');
        const postList = document.getElementById('postList');
        const sidebarTitle = document.getElementById('sidebarTitle');
        // If the sidebar is open and showing the location we last fetched, re-fetch posts for that location
        if (currentLocationCode && sidebar && sidebar.classList.contains('open')) {
            // show a quick loading state then re-fetch with cache-buster to ensure server state
            if (postList) postList.innerHTML = '<p class="text-muted">Refreshing posts...</p>';
            setTimeout(() => selectLocation(currentLocationCode), 150);
        } else {
            if (sidebar) {
                sidebar.classList.remove('open');
                sidebar.style.display = 'none';
            }
            if (postList) postList.innerHTML = '';
            if (sidebarTitle) sidebarTitle.textContent = '';
        }
    })
    .catch(err => {
        console.error("Confirm error:", err);
        alert("Something went wrong confirming the match.");
    });
}

function cancelResponse(responseId) {
    fetch('/api/cancel_response/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ response_id: responseId })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('responseModalBody').innerHTML = `
            <p class="text-success">You cancelled the match. Your post will remain active until it times out or until you confirm a match. ${data.responder_name} has been notified.</p>
        `;
        document.getElementById('responseModalFooter').innerHTML = '';
    });
}

function refreshUserResponses() {
    fetch('/api/get_user_responses/')
        .then(response => response.json())
        .then(data => {
            renderUserResponses(data.responses);
        })
        .catch(error => {
            console.error("Error refreshing responses:", error);
        });
}

function showResponseModal(resp) {
    const body = document.getElementById('responseModalBody');
    const footer = document.getElementById('responseModalFooter');

    body.innerHTML = `
        <p><strong>${resp.responder_initials}</strong> would like to meet:</p>
        <div class="card mb-2">
            <div class="card-body">
                <p class="card-text">${resp.post_details}</p>
            </div>
        </div>
        <p class="text-muted">Confirming will send your full name and post details to the other party.</p>
    `;

    footer.innerHTML = `
        <button class="btn btn-success" onclick="confirmResponse(${resp.response_id})">Confirm</button>
        <button class="btn btn-danger" onclick="cancelResponse(${resp.response_id})">Cancel</button>
    `;

    const modal = new bootstrap.Modal(document.getElementById('responseModal'));
    modal.show();
}

function checkIncomingResponse() {
    console.log("Polling for incoming response...");
    fetch('/api/get_incoming_response/')
        .then(res => res.json())
        .then(data => {
            console.log("Incoming response data:", data);
            if (data.response) {
                showResponseModal(data.response);
            }
        });
}
setInterval(checkIncomingResponse, 10000);

function checkMatchConfirmation() {
  fetch('/api/get_match_confirmation/')
    .then(res => res.json())
    .then(data => {
      console.log("Match confirmation data:", data);
      if (data.match) {
        const modal = new bootstrap.Modal(document.getElementById('responseModal'));
        document.getElementById('responseModalBody').innerHTML = `
          <p class="text-success">Your match was confirmed by <strong>${data.match.poster_name}</strong>!</p>
          <p><strong>Post details:</strong> ${data.match.post_details}</p>
        `;
        document.getElementById('responseModalFooter').innerHTML = '';
        modal.show();

        // Immediately refresh responder UI so post/response disappear without manual reload
        refreshUserResponses();
        refreshUserPosts();
      }
    })
    .catch(err => console.error("Match confirmation error:", err));
}
setInterval(checkMatchConfirmation, 10000);
setInterval(refreshUserResponses, 10000);
setInterval(refreshUserPosts, 10000);

