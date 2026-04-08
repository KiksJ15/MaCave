document.addEventListener('DOMContentLoaded', () => {
    let selectedWineId = null;
    let activePopover = null;

    // --- Wine selection from sidebar ---
    document.querySelectorAll('.rack-unplaced-item').forEach(item => {
        item.addEventListener('click', () => {
            const id = parseInt(item.dataset.wineId);
            if (selectedWineId === id) {
                selectedWineId = null;
                document.querySelectorAll('.rack-unplaced-item').forEach(i => i.classList.remove('selected'));
            } else {
                selectedWineId = id;
                document.querySelectorAll('.rack-unplaced-item').forEach(i => i.classList.remove('selected'));
                document.querySelectorAll(`.rack-unplaced-item[data-wine-id="${id}"]`).forEach(i => i.classList.add('selected'));
            }
        });
    });

    // --- Click on rack cells ---
    document.querySelectorAll('.rack-cell').forEach(cell => {
        cell.addEventListener('click', (e) => {
            const zoneId = parseInt(cell.dataset.zoneId);
            const row = parseInt(cell.dataset.row);
            const col = parseInt(cell.dataset.col);

            if (cell.dataset.filled === '1') {
                showPopover(cell, zoneId, row, col);
            } else {
                if (!selectedWineId) {
                    const sidebar = document.querySelector('.col-md-3 .card');
                    if (sidebar) {
                        sidebar.style.boxShadow = '0 0 0 3px var(--wine-burgundy)';
                        setTimeout(() => sidebar.style.boxShadow = '', 800);
                    }
                    return;
                }
                placeWine(selectedWineId, zoneId, row, col);
            }
        });
    });

    // --- Popover for filled cells ---
    function showPopover(cell, zoneId, row, col) {
        if (activePopover) {
            activePopover.dispose();
            activePopover = null;
        }

        const name = cell.dataset.name;
        const vintage = cell.dataset.vintage;
        const producer = cell.dataset.producer;
        const rating = cell.dataset.rating;
        const wineId = cell.dataset.wineId;

        let meta = '';
        if (producer) meta += producer;
        if (vintage) meta += (meta ? ' · ' : '') + vintage;
        if (rating) meta += (meta ? ' · ' : '') + '★ ' + rating;

        const content = document.createElement('div');
        content.innerHTML = `
            <div class="fw-bold mb-1">${name}</div>
            <div class="small text-muted mb-2">${meta}</div>
            <div class="d-flex gap-1">
                <a href="/wine/${wineId}" class="btn btn-sm btn-wine flex-fill">Voir</a>
                <button class="btn btn-sm btn-outline-danger flex-fill">Retirer</button>
            </div>
        `;
        content.querySelector('button').addEventListener('click', () => removeFromRack(zoneId, row, col));

        activePopover = new bootstrap.Popover(cell, {
            html: true,
            content: content,
            trigger: 'manual',
            placement: 'top',
            container: 'body',
            sanitize: false,
        });
        activePopover.show();

        setTimeout(() => {
            function closePopover(e) {
                const popoverEl = document.querySelector('.popover');
                if (!cell.contains(e.target) && (!popoverEl || !popoverEl.contains(e.target))) {
                    if (activePopover) {
                        activePopover.dispose();
                        activePopover = null;
                    }
                    document.removeEventListener('click', closePopover);
                }
            }
            document.addEventListener('click', closePopover);
        }, 50);
    }

    // --- Place wine ---
    async function placeWine(wineId, zoneId, row, col) {
        try {
            const resp = await fetch('/api/rack/place', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({wine_id: wineId, zone_id: zoneId, row, col})
            });
            if (resp.ok) {
                location.reload();
            } else {
                const err = await resp.json();
                alert(err.error || 'Erreur lors du placement');
            }
        } catch (e) {
            alert('Erreur reseau');
        }
    }

    // --- Remove from rack ---
    window.removeFromRack = async function(zoneId, row, col) {
        try {
            const resp = await fetch('/api/rack/remove', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({zone_id: zoneId, row, col})
            });
            if (resp.ok) {
                location.reload();
            }
        } catch (e) {
            alert('Erreur reseau');
        }
    };

    // --- Drag and Drop (scoped to same zone) ---
    let dragSource = null;

    document.querySelectorAll('.rack-cell-filled').forEach(cell => {
        cell.addEventListener('dragstart', (e) => {
            dragSource = {
                zoneId: parseInt(cell.dataset.zoneId),
                row: parseInt(cell.dataset.row),
                col: parseInt(cell.dataset.col)
            };
            cell.style.opacity = '0.4';
            e.dataTransfer.effectAllowed = 'move';
        });

        cell.addEventListener('dragend', () => {
            cell.style.opacity = '1';
            dragSource = null;
            document.querySelectorAll('.rack-cell').forEach(c => c.classList.remove('drag-over'));
        });
    });

    document.querySelectorAll('.rack-cell').forEach(cell => {
        cell.addEventListener('dragover', (e) => {
            e.preventDefault();
            if (!dragSource) return;
            const zoneId = parseInt(cell.dataset.zoneId);
            if (zoneId !== dragSource.zoneId) return; // Block cross-zone drag
            const row = parseInt(cell.dataset.row);
            const col = parseInt(cell.dataset.col);
            if (row === dragSource.row && col === dragSource.col) return;
            e.dataTransfer.dropEffect = cell.dataset.filled === '0' ? 'move' : 'none';
            if (cell.dataset.filled === '0') {
                cell.classList.add('drag-over');
            }
        });

        cell.addEventListener('dragleave', () => {
            cell.classList.remove('drag-over');
        });

        cell.addEventListener('drop', async (e) => {
            e.preventDefault();
            cell.classList.remove('drag-over');
            if (!dragSource) return;
            const zoneId = parseInt(cell.dataset.zoneId);
            if (zoneId !== dragSource.zoneId) return;
            if (cell.dataset.filled === '1') return;

            const toRow = parseInt(cell.dataset.row);
            const toCol = parseInt(cell.dataset.col);

            try {
                const resp = await fetch('/api/rack/move', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        zone_id: zoneId,
                        from_row: dragSource.row, from_col: dragSource.col,
                        to_row: toRow, to_col: toCol
                    })
                });
                if (resp.ok) {
                    location.reload();
                } else {
                    const err = await resp.json();
                    alert(err.error || 'Erreur');
                }
            } catch (e) {
                alert('Erreur reseau');
            }
        });
    });
});

// --- Zone CRUD (global scope) ---

function openZoneModal(id, name, type, rows, cols) {
    document.getElementById('zoneId').value = id || '';
    document.getElementById('zoneName').value = name || '';
    document.getElementById('zoneType').value = type || 'casier';
    document.getElementById('zoneRows').value = rows || 6;
    document.getElementById('zoneCols').value = cols || 10;
    document.getElementById('zoneModalTitle').textContent = id ? 'Modifier la zone' : 'Nouvelle zone';
    new bootstrap.Modal(document.getElementById('zoneModal')).show();
}

async function saveZone() {
    const id = document.getElementById('zoneId').value;
    const data = {
        name: document.getElementById('zoneName').value.trim(),
        zone_type: document.getElementById('zoneType').value,
        rows: parseInt(document.getElementById('zoneRows').value) || 6,
        cols: parseInt(document.getElementById('zoneCols').value) || 10,
    };
    if (!data.name) {
        alert('Veuillez entrer un nom');
        return;
    }
    try {
        const url = id ? `/api/zones/${id}` : '/api/zones';
        const method = id ? 'PUT' : 'POST';
        const resp = await fetch(url, {
            method,
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        if (resp.ok) {
            location.reload();
        } else {
            const err = await resp.json();
            alert(err.error || 'Erreur');
        }
    } catch (e) {
        alert('Erreur reseau');
    }
}

async function deleteZone(zoneId, name) {
    if (!confirm(`Supprimer la zone "${name}" et toutes ses positions ?`)) return;
    try {
        const resp = await fetch(`/api/zones/${zoneId}`, {method: 'DELETE'});
        if (resp.ok) {
            location.reload();
        } else {
            const err = await resp.json();
            alert(err.error || 'Erreur');
        }
    } catch (e) {
        alert('Erreur reseau');
    }
}
