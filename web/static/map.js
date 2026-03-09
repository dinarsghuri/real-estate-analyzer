document.addEventListener('DOMContentLoaded', () => {
    // Initialize Map
    const map = L.map('map').setView([31.6295, -8.0083], 13); // Default Marrakesh

    L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
    }).addTo(map);

    const markers = L.layerGroup().addTo(map);

    async function loadListings() {
        try {
            const res = await fetch('/api/listings');
            const data = await res.json();

            markers.clearLayers();

            if (data.length > 0) {
                const bounds = [];
                data.forEach(item => {
                    const marker = L.marker([item.lat, item.lon], {
                        icon: L.divIcon({
                            className: 'custom-div-icon',
                            html: `<div class='price-marker'>${item.price}</div>`,
                            iconSize: null, // Auto-size
                            iconAnchor: [0, 0]
                        })
                    });

                    const popupContent = `
                        <div class="popup-card">
                            <img src="${item.image || 'https://via.placeholder.com/200x120?text=No+Photo'}" alt="Property">
                            <h4>${item.title}</h4>
                            <p class="p-price">${item.price}</p>
                            <p>${item.location}</p>
                            <a href="${item.url}" target="_blank" style="color:#6366f1; font-weight:600; text-decoration:none; display:block; margin-top:10px;">View Listing</a>
                        </div>
                    `;

                    marker.bindPopup(popupContent);
                    marker.addTo(markers);
                    bounds.push([item.lat, item.lon]);
                });

                if (bounds.length > 0) {
                    map.fitBounds(bounds);
                }
            }
        } catch (err) {
            console.error("Error loading listings:", err);
        }
    }

    // Refresh Button logic
    const scrapeBtn = document.getElementById('scrapeBtn');
    scrapeBtn.addEventListener('click', async () => {
        scrapeBtn.disabled = true;
        scrapeBtn.innerHTML = 'Scraping...';

        try {
            const res = await fetch('/api/scrape', { method: 'POST' });
            const result = await res.json();
            alert(`Scrape complete! New: ${result.data.new}, Updated: ${result.data.updated}`);
            window.location.reload();
        } catch (err) {
            alert("Error triggering scrape.");
        } finally {
            scrapeBtn.innerHTML = 'Refresh Data';
            scrapeBtn.disabled = false;
        }
    });

    loadListings();
});
