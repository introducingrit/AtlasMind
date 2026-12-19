"""Render Leaflet directly in a Streamlit iframe; no Folium wrapper required."""
import json


DAY_COLORS = ["#B68D40", "#287D6F", "#B0525E", "#475DB5", "#994C9F", "#7B621A", "#1E708B"]


def build_itinerary_map(center, locations, show_connections=True):
    payload = json.dumps({
        "center": center, "locations": locations,
        "showConnections": show_connections, "colors": DAY_COLORS
    }, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<style>
html,body {margin:0; height:100%; background:#141B17; color:#E7DED0; font:14px system-ui,sans-serif}
#map {height:100%; border-radius:12px; background:#202B25}
#status {position:absolute; top:12px; left:52px; right:12px; z-index:1000;
 background:#15221C; color:#F3DEB7; padding:10px; border-radius:8px; display:none}
.leaflet-popup-content strong {font-size:15px}
.leaflet-control-layers {color:#17201B}
</style>
</head>
<body>
<div id="map" aria-label="Interactive destination map"></div>
<div id="status" role="status"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>
const data = """ + payload + """;
const status = document.getElementById('status');
function warn(message) {status.textContent = message; status.style.display = 'block';}
try {
  if (typeof L === 'undefined') throw new Error('Leaflet unavailable');
  const center = [data.center.latitude, data.center.longitude];
  const map = L.map('map', {scrollWheelZoom: false}).setView(center,
    data.center.precision === 'country' ? 5 : 12);
  const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom:19,
    attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);
  let errors = 0;
  tiles.on('tileerror', () => {if (++errors === 3) warn('Some map tiles could not load. Try the OpenStreetMap link below.');});
  L.control.scale().addTo(map);
  function popup(lines) {
    const node = document.createElement('div');
    lines.forEach((line, i) => {
      const el = document.createElement(i === 0 ? 'strong' : 'div');
      el.textContent = String(line);
      node.appendChild(el);
    });
    return node;
  }
  L.circleMarker(center, {radius:9, color:'#FFF2D4', fillColor:'#8A6424', fillOpacity:1, weight:2})
    .addTo(map).bindPopup(popup([data.center.label || 'Destination', data.center.source || 'Destination center']));
  const groups = new Map();
  for (const location of data.locations) {
    const day = location.day;
    if (!groups.has(day)) groups.set(day, []);
    groups.get(day).push(location);
  }
  const overlays = {};
  const bounds = [];
  for (const [day, activities] of groups) {
    const color = data.colors[(day-1) % data.colors.length];
    const layer = L.layerGroup().addTo(map);
    overlays['Day ' + day] = layer;
    const points = [];
    for (const activity of activities) {
      const point = [activity.latitude, activity.longitude];
      points.push(point); bounds.push(point);
      L.circleMarker(point, {radius:8, color:'#FFFFFF', weight:1.5, fillColor:color, fillOpacity:.95})
        .addTo(layer).bindPopup(popup([activity.name, 'Day ' + day + ' · ' + activity.time,
          activity.location, 'Estimated INR ' + Number(activity.cost).toLocaleString('en-IN')]));
    }
    if (data.showConnections && points.length > 1)
      L.polyline(points, {color, weight:3, dashArray:'7 7'}).addTo(layer);
  }
  if (bounds.length > 1) map.fitBounds(bounds, {padding:[28,28], maxZoom:15});
  else if (bounds.length === 1) map.setView(bounds[0], 14);
  if (Object.keys(overlays).length) L.control.layers(null, overlays).addTo(map);
  new ResizeObserver(() => map.invalidateSize()).observe(document.getElementById('map'));
} catch (error) {
  warn('The interactive map could not load. Use the OpenStreetMap link below.');
}
</script>
</body></html>"""
