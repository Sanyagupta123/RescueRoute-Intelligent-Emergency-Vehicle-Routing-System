const API = 'http://127.0.0.1:8000';
const map = L.map('map', {zoomControl:true}).setView([40.744, -73.987], 13);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'© OpenStreetMap contributors'}).addTo(map);
let locations = [], roads = [], routeLayer = null, markers = [], selectedRoute = null;
const $ = id => document.getElementById(id);
const source = $('source'), destination = $('destination');

async function loadNetwork() {
  try {
    const response = await fetch(`${API}/locations`);
    if (!response.ok) throw new Error('API unavailable');
    ({locations, roads} = await response.json());
    for (const select of [source, destination]) {
      select.innerHTML = locations.map(loc => `<option value="${loc.name}">${loc.name}</option>`).join('');
    }
    source.value = 'Central Hospital'; destination.value = 'Accident Site';
    $('road').innerHTML = roads.map(road => `<option value="${road.id}">${road.from} ↔ ${road.to}</option>`).join('');
    drawNetwork();
  } catch (error) { $('route-status').textContent = 'API OFFLINE'; $('reason').textContent = 'Start the backend, then reload this page.'; }
}

function drawNetwork() {
  for (const road of roads) {
    const a = locations.find(x => x.name === road.from), b = locations.find(x => x.name === road.to);
    const color = {Low:'#a9c8b8', Medium:'#e5b65b', High:'#e67b75'}[road.traffic];
    L.polyline([[a.lat,a.lon],[b.lat,b.lon]], {color,weight:3,opacity:.72,dashArray:'5 5'}).bindTooltip(`${road.from} ↔ ${road.to} · ${road.traffic} traffic`).addTo(map);
  }
  for (const loc of locations) L.circleMarker([loc.lat,loc.lon], {radius:4,color:'#8e9aa7',weight:1,fillColor:'#fff',fillOpacity:1}).bindTooltip(loc.name).addTo(map);
}

function clearResultLayers() {
  if (routeLayer) map.removeLayer(routeLayer);
  markers.forEach(marker => map.removeLayer(marker)); markers = [];
}

function renderRoute(result, changed=false) {
  clearResultLayers(); selectedRoute = result;
  const path = result.nodes.map(name => { const loc = locations.find(item => item.name === name); return [loc.lat,loc.lon]; });
  routeLayer = L.polyline(path, {color:'#e95852',weight:6,opacity:.92,lineCap:'round'}).addTo(map);
  const start=path[0], end=path[path.length-1];
  markers.push(L.marker(start,{icon:L.divIcon({className:'custom-marker start-marker',iconSize:[18,18],iconAnchor:[9,9]})}).bindPopup(`Dispatch: ${result.nodes[0]}`).addTo(map));
  markers.push(L.marker(end,{icon:L.divIcon({className:'custom-marker dest-marker',iconSize:[18,18],iconAnchor:[9,9]})}).bindPopup(`Emergency: ${result.nodes.at(-1)}`).addTo(map));
  map.fitBounds(routeLayer.getBounds(), {padding:[45,45]});
  $('route-title').textContent = `${result.nodes[0]} → ${result.nodes.at(-1)}`;
  $('route-status').textContent = changed ? 'REROUTED' : 'READY FOR DISPATCH';
  $('route-status').parentElement.style.color = changed ? '#438866' : '#536578';
  $('route-status').parentElement.querySelector('i').style.background = changed ? '#49a879' : '#2ba57b';
  $('distance').innerHTML = `${result.distance_km}<small> km</small>`;
  $('time').innerHTML = `${result.travel_time_min}<small> min</small>`;
  $('explored').textContent = result.nodes_explored;
  $('algorithm-result').textContent = result.algorithm;
  $('traffic-summary').innerHTML = Object.entries(result.traffic_summary).filter(([,n])=>n).map(([level,n])=>`<span class="pill ${level.toLowerCase()}">${n} ${level}</span>`).join('') || '<span class="muted">No roads on route</span>';
  $('reason').textContent = changed ? `Traffic changed. Route recomputed using ${result.algorithm}.` : result.explanation;
  $('map-subtitle').textContent = `${result.nodes.length} junctions · ${result.nodes.slice(0,3).join(' → ')}${result.nodes.length>3?' → …':''}`;
}

async function getRoute(algo, recalc=false) {
  const response=await fetch(`${API}${recalc?'/route/recalculate':`/route/${algo}`}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({source:source.value,destination:destination.value,algorithm:algo})});
  const data=await response.json(); if(!response.ok) throw new Error(data.detail || 'Unable to calculate route'); return data;
}

async function calculate() {
  $('calculate').disabled=true; $('calculate').textContent='Calculating…';
  try {
    const algorithm=$('algorithm').value;
    const [best, other]=await Promise.all([getRoute(algorithm),getRoute(algorithm==='astar'?'dijkstra':'astar')]);
    renderRoute(best);
    $('reason').textContent=`${best.algorithm} selected · ${best.travel_time_min} min. ${other.algorithm}: ${other.travel_time_min} min, ${other.distance_km} km.`;
  } catch(error) { $('reason').textContent=error.message; $('route-status').textContent='ROUTE ERROR'; }
  finally { $('calculate').disabled=false; $('calculate').innerHTML='⌁ &nbsp; Calculate best route'; }
}

$('calculate').addEventListener('click',calculate);
document.querySelectorAll('.scenario').forEach(button=>button.addEventListener('click',()=>{source.value=button.dataset.from;destination.value=button.dataset.to;calculate()}));
$('update-traffic').addEventListener('click',async()=>{
  try {
    await fetch(`${API}/traffic/update`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({edge_id:$('road').value,level:$('traffic').value})}).then(async r=>{if(!r.ok)throw new Error((await r.json()).detail)});
    roads=(await fetch(`${API}/locations`).then(r=>r.json())).roads;
    map.eachLayer(layer=>{if(layer instanceof L.Polyline && layer!==routeLayer)map.removeLayer(layer)}); drawNetwork();
    const result=await getRoute($('algorithm').value,true);renderRoute(result,true);
  } catch(error){$('reason').textContent=error.message}
});
setInterval(()=>{$('clock').textContent=new Intl.DateTimeFormat(undefined,{hour:'2-digit',minute:'2-digit',second:'2-digit'}).format(new Date())},1000);
loadNetwork();
