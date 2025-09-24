/**
 * Map Locator JavaScript for Indian Government Schemes Finder
 * Uses Leaflet to display government offices in Chennai, Thiruporur, and Padur
 */

// Initialize variables
let map;
let markers = [];
let currentLocationMarker;
let markerLayer;

// Data for government offices in Chennai, Thiruporur, and Padur
const govOffices = {
    // Chennai offices
    "chennai": [
        { name: "Collectorate, Chennai", address: "District Collector Office, 62 Rajaji Salai, Chennai, Tamil Nadu 600001", contact: "044-25202805", hours: "Mon-Fri: 10:00 AM - 5:45 PM", lat: 13.0827, lng: 80.2707, type: "district", location: "chennai" },
        { name: "Revenue Divisional Office, Chennai", address: "Revenue Divisional Office, Velachery, Chennai", contact: "044-22554080", hours: "Mon-Fri: 10:00 AM - 5:30 PM", lat: 12.9815, lng: 80.2176, type: "district", location: "chennai" },
        { name: "Social Welfare Department, Chennai", address: "Department of Social Welfare, DMS Complex, Teynampet, Chennai", contact: "044-24321199", hours: "Mon-Fri: 10:00 AM - 5:30 PM", lat: 13.0473, lng: 80.2497, type: "social", location: "chennai" },
        { name: "Education Department, Chennai", address: "Directorate of School Education, College Road, Chennai", contact: "044-28278060", hours: "Mon-Fri: 10:00 AM - 5:45 PM", lat: 13.0569, lng: 80.2425, type: "education", location: "chennai" },
        { name: "Agriculture Department, Chennai", address: "Agricultural Office, Guindy, Chennai", contact: "044-22501982", hours: "Mon-Fri: 10:00 AM - 5:30 PM", lat: 13.0067, lng: 80.2206, type: "agriculture", location: "chennai" },
        { name: "Health Department, Chennai", address: "Directorate of Public Health, DMS Campus, Chennai", contact: "044-24335858", hours: "Mon-Fri: 9:00 AM - 5:30 PM", lat: 13.0478, lng: 80.2489, type: "health", location: "chennai" },
        { name: "Government General Hospital", address: "GH Road, Park Town, Chennai, Tamil Nadu 600003", contact: "044-25305000", hours: "24/7", lat: 13.0807, lng: 80.2726, type: "hospital", location: "chennai" },
        { name: "Government Stanley Medical College Hospital", address: "Old Jail Road, Royapuram, Chennai, Tamil Nadu 600001", contact: "044-25281347", hours: "24/7", lat: 13.1106, lng: 80.2919, type: "hospital", location: "chennai" },
        { name: "Government Kilpauk Medical College Hospital", address: "Poonamallee High Road, Kilpauk, Chennai, Tamil Nadu 600010", contact: "044-28364950", hours: "24/7", lat: 13.0800, lng: 80.2355, type: "hospital", location: "chennai" },
        { name: "Chennai Corporation School, Nungambakkam", address: "Tank Bund Road, Nungambakkam, Chennai, Tamil Nadu 600034", contact: "044-28331768", hours: "Mon-Fri: 9:00 AM - 4:30 PM", lat: 13.0637, lng: 80.2431, type: "school", location: "chennai" },
        { name: "Government Higher Secondary School, T. Nagar", address: "Venkatanarayana Road, T. Nagar, Chennai, Tamil Nadu 600017", contact: "044-24341842", hours: "Mon-Fri: 8:30 AM - 4:00 PM", lat: 13.0394, lng: 80.2335, type: "school", location: "chennai" },
        { name: "Chennai Municipal Corporation", address: "Ripon Building, EVK Sampath Road, Chennai, Tamil Nadu 600003", contact: "044-25381330", hours: "Mon-Sat: 10:00 AM - 5:00 PM", lat: 13.0798, lng: 80.2757, type: "municipal", location: "chennai" }
    ],
    // Thiruporur offices
    "thiruporur": [
        { name: "Thiruporur Taluk Office", address: "Thiruporur Taluk Office, Thiruporur, Chengalpattu District, Tamil Nadu", contact: "044-27447156", hours: "Mon-Fri: 10:00 AM - 5:30 PM", lat: 12.7259, lng: 80.1913, type: "tehsil", location: "thiruporur" },
        { name: "Panchayat Union Office, Thiruporur", address: "Panchayat Union Office, Thiruporur, Chengalpattu, Tamil Nadu", contact: "044-27447201", hours: "Mon-Sat: 9:00 AM - 5:00 PM", lat: 12.7289, lng: 80.1903, type: "panchayat", location: "thiruporur" },
        { name: "Government Primary Health Center, Thiruporur", address: "Main Road, Thiruporur, Chengalpattu, Tamil Nadu", contact: "044-27447230", hours: "24/7", lat: 12.7265, lng: 80.1920, type: "hospital", location: "thiruporur" },
        { name: "Government Higher Secondary School, Thiruporur", address: "School Road, Thiruporur, Chengalpattu, Tamil Nadu", contact: "044-27447112", hours: "Mon-Fri: 9:00 AM - 5:00 PM", lat: 12.7276, lng: 80.1933, type: "school", location: "thiruporur" },
        { name: "Agricultural Extension Office, Thiruporur", address: "Agriculture Department, Thiruporur, Tamil Nadu", contact: "044-27447250", hours: "Mon-Fri: 9:00 AM - 5:00 PM", lat: 12.7283, lng: 80.1908, type: "agriculture", location: "thiruporur" },
        { name: "Government ITI, Thiruporur", address: "ITI Campus, Thiruporur, Chengalpattu, Tamil Nadu", contact: "044-27447320", hours: "Mon-Fri: 9:00 AM - 5:00 PM", lat: 12.7243, lng: 80.1925, type: "education", location: "thiruporur" }
    ],
    // Padur offices
    "padur": [
        { name: "Village Administrative Office, Padur", address: "VAO Office, Padur, Kancheepuram, Tamil Nadu", contact: "044-27472100", hours: "Mon-Fri: 9:30 AM - 5:30 PM", lat: 12.8262, lng: 80.2279, type: "panchayat", location: "padur" },
        { name: "Padur Panchayat Office", address: "Panchayat Office, Old Mahabalipuram Road, Padur, Chennai", contact: "044-27472101", hours: "Mon-Fri: 10:00 AM - 5:00 PM", lat: 12.8268, lng: 80.2294, type: "panchayat", location: "padur" },
        { name: "Government Middle School, Padur", address: "School Street, Padur, Kancheepuram, Tamil Nadu", contact: "044-27472150", hours: "Mon-Fri: 9:00 AM - 4:30 PM", lat: 12.8270, lng: 80.2265, type: "school", location: "padur" },
        { name: "Primary Health Sub-Center, Padur", address: "Health Center Road, Padur, Kancheepuram, Tamil Nadu", contact: "044-27472190", hours: "Mon-Sat: 8:00 AM - 1:00 PM, 4:00 PM - 6:00 PM", lat: 12.8255, lng: 80.2287, type: "hospital", location: "padur" },
        { name: "Ration Shop (PDS), Padur", address: "Main Road, Padur, Kancheepuram, Tamil Nadu", contact: "044-27472220", hours: "Mon-Sat: 9:00 AM - 1:00 PM, 3:00 PM - 6:00 PM", lat: 12.8273, lng: 80.2282, type: "social", location: "padur" }
    ]
};

// Initialize the map
function initMap() {
    // Create map centered on Chennai
    map = L.map('officeMap').setView([12.9716, 80.2273], 10);
    
    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19
    }).addTo(map);
    
    // Create a layer for markers
    markerLayer = L.layerGroup().addTo(map);
    
    // Add event listeners to form elements
    document.getElementById("officeSearchForm").addEventListener("submit", function(e) {
        e.preventDefault();
        searchOffices();
    });
    
    document.getElementById("locationSelect").addEventListener("change", function() {
        searchOffices();
    });
    
    document.getElementById("officeType").addEventListener("change", function() {
        searchOffices();
    });
    
    document.getElementById("useCurrentLocation").addEventListener("change", function() {
        if (this.checked) {
            getCurrentLocation();
        } else {
            if (currentLocationMarker) {
                map.removeLayer(currentLocationMarker);
                currentLocationMarker = null;
            }
        }
    });
    
    // Initial search
    searchOffices();
}

// Search for government offices based on form inputs
function searchOffices() {
    // Clear existing markers
    clearMarkers();
    
    // Get selected location and office type
    const location = document.getElementById("locationSelect").value;
    const officeType = document.getElementById("officeType").value;
    
    // Filter offices based on selections
    let offices = [];
    
    // Combine all offices first
    offices = [].concat(
        govOffices.chennai,
        govOffices.thiruporur,
        govOffices.padur
    );
    
    // Filter by location if not "all"
    if (location !== "all") {
        offices = offices.filter(office => office.location === location);
    }
    
    // Filter by office type if not "all"
    if (officeType !== "all") {
        offices = offices.filter(office => office.type === officeType);
    }
    
    // If no offices match the criteria
    if (offices.length === 0) {
        document.getElementById("noOfficesMessage").style.display = "block";
        document.getElementById("officesTable").style.display = "none";
        return;
    }
    
    // Display offices on map and in table
    document.getElementById("noOfficesMessage").style.display = "none";
    document.getElementById("officesTable").style.display = "table";
    
    // Add markers and populate table
    addMarkersAndPopulateTable(offices);
    
    // Adjust map view to show all markers
    adjustMapBounds();
}

// Add markers to map and populate the table
function addMarkersAndPopulateTable(offices) {
    // Clear the table
    const tableBody = document.querySelector("#officesTable tbody");
    tableBody.innerHTML = "";
    
    // Define marker icon colors based on office type
    const iconColors = {
        district: "#dc3545",     // Red
        tehsil: "#fd7e14",       // Orange
        municipal: "#6610f2",    // Purple
        panchayat: "#ffc107",    // Yellow
        agriculture: "#28a745",  // Green
        education: "#17a2b8",    // Teal
        school: "#20c997",       // Cyan
        health: "#6f42c1",       // Indigo
        hospital: "#e83e8c",     // Pink
        social: "#007bff"        // Blue
    };
    
    // Function to create a custom marker icon
    function createMarkerIcon(type) {
        const color = iconColors[type] || "#6c757d"; // Default color is gray
        return L.divIcon({
            className: 'custom-marker',
            html: `<div style="background-color: ${color}; width: 24px; height: 24px; border-radius: 50%; border: 2px solid white;"></div>`,
            iconSize: [24, 24],
            iconAnchor: [12, 12],
            popupAnchor: [0, -12]
        });
    }
    
    // Add each office to map and table
    offices.forEach((office, index) => {
        // Create marker with custom icon
        const marker = L.marker([office.lat, office.lng], {
            icon: createMarkerIcon(office.type),
            title: office.name
        }).addTo(markerLayer);
        
        // Create popup content
        const popupContent = `
            <div class="popup-content">
                <h5>${office.name}</h5>
                <p><strong>Address:</strong> ${office.address}</p>
                <p><strong>Contact:</strong> ${office.contact}</p>
                <p><strong>Hours:</strong> ${office.hours}</p>
                <a href="https://www.openstreetmap.org/directions?from=&to=${office.lat}%2C${office.lng}" 
                   target="_blank" class="btn btn-sm btn-primary">
                    <i class="fas fa-directions me-1"></i> Get Directions
                </a>
            </div>
        `;
        
        // Add popup to marker
        marker.bindPopup(popupContent);
        
        // Add marker to array
        markers.push(marker);
        
        // Add row to table
        const row = tableBody.insertRow();
        
        // Office name cell
        const nameCell = row.insertCell(0);
        nameCell.innerHTML = office.name;
        
        // Address cell
        const addressCell = row.insertCell(1);
        addressCell.innerHTML = office.address;
        
        // Contact cell
        const contactCell = row.insertCell(2);
        contactCell.innerHTML = office.contact;
        
        // Hours cell
        const hoursCell = row.insertCell(3);
        hoursCell.innerHTML = office.hours;
        
        // Actions cell
        const actionsCell = row.insertCell(4);
        actionsCell.innerHTML = `
            <div class="btn-group btn-group-sm" role="group">
                <button type="button" class="btn btn-primary view-on-map" data-index="${index}">
                    <i class="fas fa-map-marker-alt me-1"></i> View on Map
                </button>
                <a href="https://www.openstreetmap.org/directions?from=&to=${office.lat}%2C${office.lng}" 
                   target="_blank" class="btn btn-success">
                    <i class="fas fa-directions me-1"></i> Directions
                </a>
            </div>
        `;
    });
    
    // Add click event listeners to "View on Map" buttons
    document.querySelectorAll(".view-on-map").forEach(button => {
        button.addEventListener("click", function() {
            const index = parseInt(this.getAttribute("data-index"));
            const marker = markers[index];
            
            // Center map on marker and open popup
            map.setView(marker.getLatLng(), 15);
            marker.openPopup();
        });
    });
}

// Clear all markers from the map
function clearMarkers() {
    markerLayer.clearLayers();
    markers = [];
}

// Adjust map bounds to show all markers
function adjustMapBounds() {
    if (markers.length > 0) {
        const bounds = L.latLngBounds(markers.map(marker => marker.getLatLng()));
        
        // Include current location marker if it exists
        if (currentLocationMarker) {
            bounds.extend(currentLocationMarker.getLatLng());
        }
        
        map.fitBounds(bounds, { padding: [50, 50] });
    }
}

// Get user's current location
function getCurrentLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                
                // Remove existing current location marker if any
                if (currentLocationMarker) {
                    map.removeLayer(currentLocationMarker);
                }
                
                // Add marker at current location
                currentLocationMarker = L.circleMarker([lat, lng], {
                    radius: 8,
                    fillColor: "#4285F4",
                    color: "#FFFFFF",
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 1
                }).addTo(map);
                
                // Add a popup to the marker
                currentLocationMarker.bindPopup("<b>Your Location</b>").openPopup();
                
                // Adjust map bounds to include current location
                adjustMapBounds();
            },
            () => {
                // Handle geolocation error
                alert("Error: The Geolocation service failed. Please enable location services in your browser.");
                document.getElementById("useCurrentLocation").checked = false;
            }
        );
    } else {
        // Browser doesn't support geolocation
        alert("Error: Your browser does not support geolocation.");
        document.getElementById("useCurrentLocation").checked = false;
    }
}

// Initialize the map when the page loads
document.addEventListener("DOMContentLoaded", initMap);
