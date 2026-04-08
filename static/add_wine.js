// Camera management
let stream = null;
let facingMode = 'environment';
const video = document.getElementById('cameraVideo');
const canvas = document.getElementById('captureCanvas');
const cameraSection = document.getElementById('cameraSection');
const photoPreview = document.getElementById('photoPreview');
const previewImg = document.getElementById('previewImg');
let capturedData = null;

// Toggle camera
document.getElementById('btnToggleCamera').addEventListener('click', () => {
    if (cameraSection.style.display === 'none') {
        startCamera();
        cameraSection.style.display = 'block';
    } else {
        stopCamera();
        cameraSection.style.display = 'none';
    }
});

async function startCamera() {
    stopCamera();
    const constraints = [
        { video: { facingMode, width: { ideal: 1920 }, height: { ideal: 1080 } } },
        { video: { facingMode } },
        { video: true }
    ];
    for (const c of constraints) {
        try {
            stream = await navigator.mediaDevices.getUserMedia(c);
            video.srcObject = stream;
            return;
        } catch (e) { continue; }
    }
    alert('Impossible d\'acceder a la camera');
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(t => t.stop());
        stream = null;
    }
}

// Flip camera
document.getElementById('btnFlip').addEventListener('click', () => {
    facingMode = facingMode === 'environment' ? 'user' : 'environment';
    startCamera();
});

// Capture
document.getElementById('btnCapture').addEventListener('click', () => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    capturedData = canvas.toDataURL('image/jpeg', 0.92);

    previewImg.src = capturedData;
    photoPreview.style.display = 'block';
    cameraSection.style.display = 'none';
    stopCamera();

    document.getElementById('labelPhotoData').value = capturedData;
    document.getElementById('photoData').value = capturedData;
});

// Retake
document.getElementById('btnRetake').addEventListener('click', () => {
    photoPreview.style.display = 'none';
    capturedData = null;
    document.getElementById('labelPhotoData').value = '';
    document.getElementById('photoData').value = '';
    cameraSection.style.display = 'block';
    startCamera();
});

// Run OCR
document.getElementById('btnRunOCR').addEventListener('click', async () => {
    if (!capturedData) return;
    const ocrResult = document.getElementById('ocrResult');
    const ocrText = document.getElementById('ocrText');
    ocrResult.style.display = 'block';
    ocrText.textContent = 'Analyse en cours...';

    try {
        const resp = await fetch('/api/ocr', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({image: capturedData})
        });
        const data = await resp.json();
        if (data.error) {
            ocrText.textContent = 'Erreur: ' + data.error;
            return;
        }
        ocrText.textContent = data.raw_text || 'Aucun texte detecte';

        // Auto-fill from OCR info
        if (data.info) {
            if (data.info.name) document.getElementById('wineName').value = data.info.name;
            if (data.info.vintage) document.getElementById('wineVintage').value = data.info.vintage;
            if (data.info.appellation) document.getElementById('wineAppellation').value = data.info.appellation;
        }

        // Auto-search Vivino with extracted name
        const searchText = data.info?.name || data.raw_text?.split('\n')[0] || '';
        if (searchText.length > 2) {
            document.getElementById('vivinoSearch').value = searchText;
            searchVivino(searchText);
        }
    } catch (e) {
        ocrText.textContent = 'Erreur: ' + e.message;
    }
});

// Vivino Search
document.getElementById('btnVivinoSearch').addEventListener('click', () => {
    const q = document.getElementById('vivinoSearch').value.trim();
    if (q.length >= 2) searchVivino(q);
});
document.getElementById('vivinoSearch').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        const q = e.target.value.trim();
        if (q.length >= 2) searchVivino(q);
    }
});

async function searchVivino(query) {
    const results = document.getElementById('vivinoResults');
    const loading = document.getElementById('vivinoLoading');
    results.innerHTML = '';
    loading.style.display = 'block';

    try {
        const resp = await fetch(`/api/vivino/search?q=${encodeURIComponent(query)}`);
        const data = await resp.json();
        loading.style.display = 'none';

        if (data.error) {
            results.innerHTML = `<div class="text-muted small">Erreur: ${data.error}</div>`;
            return;
        }
        if (!data.results || data.results.length === 0) {
            results.innerHTML = '<div class="text-muted small">Aucun resultat. Vous pouvez remplir le formulaire manuellement.</div>';
            return;
        }

        data.results.forEach(wine => {
            const card = document.createElement('div');
            card.className = 'vivino-result';
            card.innerHTML = `
                <div class="d-flex justify-content-between">
                    <div>
                        <strong>${wine.name || ''}</strong>
                        <div class="small text-muted">${wine.winery || ''} ${wine.vintage ? '&middot; ' + wine.vintage : ''}</div>
                        <div class="small text-muted">${wine.region || ''} ${wine.country ? '&middot; ' + wine.country : ''}</div>
                    </div>
                    <div class="text-end">
                        ${wine.rating ? `<div class="rating">${wine.rating}/5</div>` : ''}
                        ${wine.price ? `<div class="small text-muted">${wine.price}&euro;</div>` : ''}
                    </div>
                </div>
            `;
            card.addEventListener('click', () => selectVivinoWine(wine));
            results.appendChild(card);
        });
    } catch (e) {
        loading.style.display = 'none';
        results.innerHTML = `<div class="text-muted small">Erreur de connexion: ${e.message}</div>`;
    }
}

function selectVivinoWine(wine) {
    if (wine.name) document.getElementById('wineName').value = wine.name;
    if (wine.winery) document.getElementById('wineProducer').value = wine.winery;
    if (wine.vintage) document.getElementById('wineVintage').value = wine.vintage;
    if (wine.rating) document.getElementById('wineVivinoRating').value = wine.rating;
    if (wine.ratings_count) document.getElementById('wineVivinoCount').value = wine.ratings_count;
    if (wine.region) document.getElementById('wineRegion').value = wine.region;
    if (wine.country) document.getElementById('wineCountry').value = wine.country;
    if (wine.url) document.getElementById('wineVivinoUrl').value = wine.url;
    if (wine.id) document.getElementById('vivinoId').value = wine.id;
    if (wine.drink_from) document.getElementById('wineDrinkFrom').value = wine.drink_from;
    if (wine.drink_until) document.getElementById('wineDrinkUntil').value = wine.drink_until;

    // Store full Vivino data
    document.getElementById('vivinoData').value = JSON.stringify(wine);

    // Highlight selected
    document.querySelectorAll('.vivino-result').forEach(r => r.style.borderColor = '#ddd');
    event.currentTarget.style.borderColor = '#722F37';
    event.currentTarget.style.background = '#FDF5E6';

    // Scroll to form
    document.getElementById('wineName').scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// Dynamic grape/pairing inputs
document.addEventListener('click', (e) => {
    if (e.target.closest('.btn-add-grape')) {
        const container = document.getElementById('grapesContainer');
        const div = document.createElement('div');
        div.className = 'input-group mb-2';
        div.innerHTML = `
            <input type="text" class="form-control" name="grapes" placeholder="Cepage...">
            <button type="button" class="btn btn-outline-danger btn-remove-input"><i class="bi bi-x"></i></button>
        `;
        container.appendChild(div);
    }
    if (e.target.closest('.btn-add-pairing')) {
        const container = document.getElementById('pairingsContainer');
        const div = document.createElement('div');
        div.className = 'input-group mb-2';
        div.innerHTML = `
            <input type="text" class="form-control" name="pairings" placeholder="Accord...">
            <button type="button" class="btn btn-outline-danger btn-remove-input"><i class="bi bi-x"></i></button>
        `;
        container.appendChild(div);
    }
    if (e.target.closest('.btn-remove-input')) {
        e.target.closest('.input-group').remove();
    }
});
