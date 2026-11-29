// Volgende stappen per status, voor de knoppen van de medewerker (zelfde als TRANSITIONS in rules.py)
const NEXT = {
  nieuw: ['in_behandeling', 'afgewezen'],
  in_behandeling: ['afgehandeld'],
  afgehandeld: ['heropend'],
  heropend: ['in_behandeling'],
  afgewezen: [],
};

const COLORS = {
  nieuw: '#ec0000',
  in_behandeling: '#ff9100',
  afgehandeld: '#00a03c',
  heropend: '#a00078',
  afgewezen: '#767676',
};

const map = L.map('map').setView([52.3676, 4.9041], 12);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap',
}).addTo(map);

let chosenPlace = null;
let chosenMarker = null;
const markers = L.layerGroup().addTo(map);
let categories = {};

map.on('click', event => {
  chosenPlace = event.latlng;
  if (chosenMarker) {
    chosenMarker.setLatLng(chosenPlace);
  } else {
    chosenMarker = L.marker(chosenPlace).addTo(map);
  }
  document.getElementById('placeHint').textContent = 'Plek gekozen. Je kunt nog ergens anders klikken.';
});

async function loadCategories() {
  categories = await (await fetch('/api/categories')).json();
  const select = document.getElementById('category');
  for (const [key, label] of Object.entries(categories)) {
    select.add(new Option(label, key));
  }
}

async function loadMeldingen() {
  const status = document.getElementById('filter').value;
  const url = status ? `/api/meldingen?status=${status}` : '/api/meldingen';
  const meldingen = await (await fetch(url)).json();

  const list = document.getElementById('list');
  list.innerHTML = '';
  markers.clearLayers();

  meldingen.forEach(m => {
    L.circleMarker([m.lat, m.lng], { radius: 8, color: COLORS[m.status], fillOpacity: 0.8 })
      .bindPopup(`${categories[m.category]}<br>${m.status.replace('_', ' ')}`)
      .addTo(markers);

    const li = document.createElement('li');
    li.style.borderLeftColor = COLORS[m.status];
    li.innerHTML = `<strong>${categories[m.category]}</strong>
      <span class="status">${m.status.replace('_', ' ')}</span>
      <p></p><div class="buttons"></div>`;
    li.querySelector('p').textContent = m.description;

    NEXT[m.status].forEach(next => {
      const button = document.createElement('button');
      button.textContent = '→ ' + next.replace('_', ' ');
      button.addEventListener('click', () => changeStatus(m.id, next));
      li.querySelector('.buttons').appendChild(button);
    });

    list.appendChild(li);
  });
}

async function changeStatus(id, status) {
  await fetch(`/api/meldingen/${id}/status`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status }),
  });
  loadMeldingen();
}

document.getElementById('meldForm').addEventListener('submit', async event => {
  event.preventDefault();
  const message = document.getElementById('formMessage');

  if (!chosenPlace) {
    message.textContent = 'Klik eerst op de kaart.';
    return;
  }

  const res = await fetch('/api/meldingen', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      category: document.getElementById('category').value,
      description: document.getElementById('description').value,
      lat: chosenPlace.lat,
      lng: chosenPlace.lng,
    }),
  });

  if (!res.ok) {
    const data = await res.json();
    message.textContent = Array.isArray(data.detail) ? data.detail.join('. ') : 'Er ging iets mis.';
    return;
  }

  message.textContent = 'Bedankt! Je melding is ontvangen.';
  document.getElementById('description').value = '';
  map.removeLayer(chosenMarker);
  chosenMarker = null;
  chosenPlace = null;
  loadMeldingen();
});

document.getElementById('filter').addEventListener('change', loadMeldingen);

loadCategories().then(loadMeldingen);
