const defaultView = {
    lat: 42.33630030658416,
    lon: -71.16838300049551,
    zoom: 15.5
}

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

fetch('/api/locations/')
    .then(response => response.json())
    .then(data => {
        data.locations.forEach(loc => {
            const marker = L.marker([loc.lat, loc.lon])
                .addTo(map)
                .bindPopup(`<strong>${loc.name}</strong>`);
        });
    })
    .catch(error => {
        console.error('Error loading locations:', error);
    });