/**
 * Controlador principal do SOS TI (frontend integrado ao backend Flask).
 * Mantem exatamente o layout e recursos publicados no Google Sites,
 * agora com deteccao real dos prints via Python no servidor.
 */
(() => {
  const bootstrapEl = document.getElementById('sosti-bootstrap');
  if (!bootstrapEl) return;

  const BOOTSTRAP = JSON.parse(bootstrapEl.textContent);
  const { config: CONFIG, categories: CATEGORIES, safetyRules: SAFETY_RULES } = BOOTSTRAP;
  let GUIDES = BOOTSTRAP.guides || [];
  let PRINTS_SUMMARY = BOOTSTRAP.printsSummary || { counts: {}, items: [] };
  const Testers = window.SOSTI.Testers;

  // Persistencia segura (evita erro dentro de iframe restrito no Google Sites)
  const Storage = {
    get(key, fallback) {
      try {
        const val = localStorage.getItem(key);
        return val !== null ? val : fallback;
      } catch {
        return fallback;
      }
    },
    set(key, value) {
      try {
        localStorage.setItem(key, value);
      } catch {
        // Silencioso em iframe restrito
      }
    }
  };

  const state = {
    osFilter: Storage.get('sosti_os', CONFIG.defaultOsFilter || 'all'),
    category: 'all',
    search: '',
    activeGuideId: null,
    fontScale: Number(Storage.get('sosti_font', '1')) || 1,
    highContrast: Storage.get('sosti_contrast', '0') === '1',
    checkedSteps: {}, // { guideId: Set([0,1]) }
    previewOverrides: {}, // { 'win10/14_limpar_fila_win10': blobUrl }
    mapTab: 'all'
  };

  const els = {
    osButtons: document.querySelectorAll('[data-os-btn]'),
    categoryBar: document.getElementById('categoryBar'),
    searchInput: document.getElementById('searchInput'),
    clearSearchBtn: document.getElementById('clearSearchBtn'),
    resultsMeta: document.getElementById('resultsMeta'),
    cardsGrid: document.getElementById('cardsGrid'),
    emptyState: document.getElementById('emptyState'),
    btnFontDec: document.getElementById('btnFontDec'),
    btnFontInc: document.getElementById('btnFontInc'),
    btnContrast: document.getElementById('btnContrast'),
    btnOpenMap: document.getElementById('btnOpenMap'),
    btnOpenSafety: document.getElementById('btnOpenSafety'),
    btnFooterSafety: document.getElementById('btnFooterSafety'),
    btnOpenTicket: document.getElementById('btnOpenTicket'),
    mapCountBadge: document.getElementById('mapCountBadge'),
    guideModal: document.getElementById('guideModal'),
    guideModalBody: document.getElementById('guideModalBody'),
    closeGuideModal: document.getElementById('closeGuideModal'),
    lightbox: document.getElementById('lightbox'),
    lightboxImg: document.getElementById('lightboxImg'),
    lightboxCaption: document.getElementById('lightboxCaption'),
    closeLightbox: document.getElementById('closeLightbox'),
    mapModal: document.getElementById('mapModal'),
    mapModalBody: document.getElementById('mapModalBody'),
    closeMapModal: document.getElementById('closeMapModal'),
    safetyModal: document.getElementById('safetyModal'),
    safetyList: document.getElementById('safetyList'),
    closeSafetyModal: document.getElementById('closeSafetyModal'),
    ticketModal: document.getElementById('ticketModal'),
    closeTicketModal: document.getElementById('closeTicketModal'),
    ticketProblemSelect: document.getElementById('ticketProblemSelect'),
    ticketOsSelect: document.getElementById('ticketOsSelect'),
    ticketUserInput: document.getElementById('ticketUserInput'),
    ticketSectorInput: document.getElementById('ticketSectorInput'),
    ticketAssetInput: document.getElementById('ticketAssetInput'),
    ticketExtraInput: document.getElementById('ticketExtraInput'),
    ticketPreview: document.getElementById('ticketPreview'),
    btnCopyTicket: document.getElementById('btnCopyTicket'),
    btnRefreshTicketRef: document.getElementById('btnRefreshTicketRef'),
    copyFeedback: document.getElementById('copyFeedback'),
    localPrintInput: document.getElementById('localPrintInput')
  };

  let pendingTestPrintKey = null;

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text == null ? '' : String(text);
    return div.innerHTML;
  }

  function getPrintKey(printObj) {
    return printObj.key || `${printObj.scope}/${printObj.file}`;
  }

  function getResolvedPrintSrc(printObj) {
    const key = getPrintKey(printObj);
    if (state.previewOverrides[key]) {
      return state.previewOverrides[key];
    }
    return printObj.exists && printObj.url ? printObj.url : null;
  }

  function getVisiblePrints(guide) {
    if (state.osFilter === 'all') return guide.prints;
    const filtered = guide.prints.filter(
      (p) => p.scope === 'geral' || p.scope === state.osFilter
    );
    return filtered.length ? filtered : guide.prints;
  }

  function getCategoryInfo(catId) {
    return CATEGORIES.find((c) => c.id === catId) || CATEGORIES[0];
  }

  function applyAccessibility() {
    document.documentElement.style.setProperty('--font-scale', state.fontScale);
    document.body.classList.toggle('high-contrast', state.highContrast);
    els.btnContrast.setAttribute('aria-pressed', String(state.highContrast));
  }

  function updateOsButtons() {
    els.osButtons.forEach((btn) => {
      const active = btn.dataset.osBtn === state.osFilter;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
  }

  function renderCategories() {
    els.categoryBar.innerHTML = CATEGORIES.map((cat) => {
      const count = cat.id === 'all'
        ? GUIDES.length
        : GUIDES.filter((g) => g.category === cat.id).length;
      const active = cat.id === state.category ? 'active' : '';
      return `
        <button type="button" class="cat-chip ${active}" data-cat="${escapeHtml(cat.id)}">
          <span aria-hidden="true">${cat.icon}</span>
          <span>${escapeHtml(cat.name)}</span>
          <span class="cat-count">${count}</span>
        </button>
      `;
    }).join('');

    els.categoryBar.querySelectorAll('.cat-chip').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.category = btn.dataset.cat;
        renderCategories();
        renderCards();
      });
    });
  }

  function normalizeText(str) {
    return (str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function getFilteredGuides() {
    const q = normalizeText(state.search.trim());
    return GUIDES.filter((g) => {
      if (state.category !== 'all' && g.category !== state.category) return false;
      if (!q) return true;
      const hay = normalizeText([
        g.title,
        g.summary,
        g.validation,
        ...g.steps,
        ...(g.shortcuts || []),
        ...g.prints.map((p) => `${p.file} ${p.label} ${p.captureGuide}`)
      ].join(' '));
      return hay.includes(q);
    });
  }

  function renderScopePill(scope) {
    if (scope === 'win10') return '<span class="scope-pill scope-win10">Win 10 Pro</span>';
    if (scope === 'win11') return '<span class="scope-pill scope-win11">Win 11 Pro</span>';
    return '<span class="scope-pill scope-geral">Geral</span>';
  }

  function renderCards() {
    const guides = getFilteredGuides();
    const osLabel =
      state.osFilter === 'win10'
        ? 'Windows 10 Pro'
        : state.osFilter === 'win11'
          ? 'Windows 11 Pro'
          : 'Windows 10 Pro + Windows 11 Pro';

    const loadedTotal = PRINTS_SUMMARY.counts?.all?.loaded ?? 0;
    const allTotal = PRINTS_SUMMARY.counts?.all?.total ?? 0;
    els.resultsMeta.textContent =
      `Mostrando ${guides.length} de ${GUIDES.length} guias • Exibição: ${osLabel} • Prints carregados no servidor: ${loadedTotal}/${allTotal}`;

    if (!guides.length) {
      els.cardsGrid.innerHTML = '';
      els.emptyState.classList.remove('hidden');
      return;
    }

    els.emptyState.classList.add('hidden');
    els.cardsGrid.innerHTML = guides.map((guide) => {
      const cat = getCategoryInfo(guide.category);
      const visiblePrints = getVisiblePrints(guide);
      const primaryPrint = visiblePrints[0];
      const primaryKey = getPrintKey(primaryPrint);
      const imgSrc = getResolvedPrintSrc(primaryPrint);
      const extraBadges = visiblePrints.map((p) => renderScopePill(p.scope)).join('');
      const shortcutsHtml = (guide.shortcuts || [])
        .map((s) => `<kbd class="kbd-tag">${escapeHtml(s)}</kbd>`)
        .join('');

      const thumbContent = imgSrc
        ? `<img class="card-thumb-img" src="${escapeHtml(imgSrc)}" alt="Print de ${escapeHtml(guide.title)}">`
        : `
          <div class="card-thumb-placeholder">
            <span class="ph-icon">${cat.icon}</span>
            <span class="ph-file">static/prints/${escapeHtml(primaryKey)}.png</span>
            <span class="ph-hint">Clique para ver os passos e instruções do print</span>
          </div>
        `;

      return `
        <article class="guide-card" data-guide-id="${guide.id}">
          <div class="card-thumb" data-open-guide="${guide.id}">
            ${thumbContent}
            <span class="card-number">#${String(guide.id).padStart(2, '0')}</span>
            ${guide.tester ? '<span class="card-tester-tag">⚡ Com teste ao vivo</span>' : ''}
          </div>
          <div class="card-body">
            <div class="card-top-meta">
              <span class="card-cat">${cat.icon} ${escapeHtml(cat.name)}</span>
              <div class="scope-row">${extraBadges}</div>
            </div>
            <h2 class="card-title">${escapeHtml(guide.title)}</h2>
            <p class="card-summary">${escapeHtml(guide.summary)}</p>
            ${shortcutsHtml ? `<div class="card-shortcuts">${shortcutsHtml}</div>` : ''}
            <div class="card-footer">
              <button type="button" class="btn btn-primary btn-full" data-open-guide="${guide.id}">
                Ver Print e Resolver Passo a Passo
              </button>
            </div>
          </div>
        </article>
      `;
    }).join('');

    els.cardsGrid.querySelectorAll('[data-open-guide]').forEach((trigger) => {
      trigger.addEventListener('click', () => {
        openGuideModal(Number(trigger.dataset.openGuide));
      });
    });
  }

  function openGuideModal(guideId) {
    const guide = GUIDES.find((g) => g.id === guideId);
    if (!guide) return;
    state.activeGuideId = guideId;

    const cat = getCategoryInfo(guide.category);
    const visiblePrints = getVisiblePrints(guide);
    if (!state.checkedSteps[guideId]) state.checkedSteps[guideId] = new Set();

    const shortcutsHtml = (guide.shortcuts || []).length
      ? `<div class="modal-shortcuts"><span>Atalho útil:</span> ${guide.shortcuts.map((s) => `<kbd class="kbd-tag kbd-lg">${escapeHtml(s)}</kbd>`).join(' ')}</div>`
      : '';

    const printsHtml = visiblePrints.map((p) => {
      const key = getPrintKey(p);
      const src = getResolvedPrintSrc(p);
      const expectedPath = p.expectedPath || `static/prints/${key}.png`;

      const stageInner = src
        ? `<img class="print-real-img" src="${escapeHtml(src)}" alt="${escapeHtml(guide.title)} - ${escapeHtml(p.label)}" data-zoom-img="${escapeHtml(key)}">`
        : `
          <div class="print-placeholder">
            <div class="print-ph-badge">Aguardando imagem na pasta do projeto</div>
            <p class="print-ph-path">Salve em: <code>${escapeHtml(expectedPath)}</code> (ou <code>.jpg</code>/<code>.webp</code>)</p>
            <p class="print-ph-guide"><strong>O que capturar neste print:</strong> ${escapeHtml(p.captureGuide)}</p>
          </div>
        `;

      return `
        <div class="print-panel" data-print-panel="${escapeHtml(key)}">
          <div class="print-panel-head">
            <div class="print-panel-title">
              ${renderScopePill(p.scope)}
              <strong>${escapeHtml(p.label)}</strong>
            </div>
            <button type="button" class="btn btn-outline btn-xs" data-test-print="${escapeHtml(key)}">
              📂 Testar Print Agora
            </button>
          </div>
          <div class="print-stage">
            ${stageInner}
          </div>
          <div class="print-panel-foot">
            <span class="print-caption-guide"><strong>Guia do print:</strong> ${escapeHtml(p.captureGuide)}</span>
            ${src ? `<button type="button" class="btn btn-secondary btn-xs" data-zoom-print="${escapeHtml(key)}">🔍 Ampliar</button>` : ''}
          </div>
        </div>
      `;
    }).join('');

    const stepsHtml = guide.steps.map((step, index) => {
      const checked = state.checkedSteps[guideId].has(index) ? 'checked' : '';
      return `
        <label class="step-item ${checked ? 'done' : ''}">
          <input type="checkbox" data-step-idx="${index}" ${checked}>
          <span class="step-num">${index + 1}</span>
          <span class="step-text">${escapeHtml(step)}</span>
        </label>
      `;
    }).join('');

    const testerHtml = guide.tester ? Testers.renderTesterHTML(guide.tester) : '';

    els.guideModalBody.innerHTML = `
      <div class="guide-modal-header">
        <span class="modal-cat-badge">${cat.icon} ${escapeHtml(cat.name)} • Guia #${String(guide.id).padStart(2, '0')}</span>
        <h2 id="guideModalTitle">${escapeHtml(guide.title)}</h2>
        <p class="modal-summary">${escapeHtml(guide.summary)}</p>
        ${shortcutsHtml}
      </div>

      <div class="guide-split">
        <div class="guide-col-prints">
          <h3 class="section-subtitle">🖼️ Print de Referência</h3>
          ${printsHtml}
        </div>

        <div class="guide-col-steps">
          <h3 class="section-subtitle">✅ Faça Passo a Passo</h3>
          <div class="steps-list">
            ${stepsHtml}
          </div>

          <div class="validation-box">
            <strong>🎯 Como saber se deu certo:</strong>
            <p>${escapeHtml(guide.validation)}</p>
          </div>

          ${testerHtml}

          <div class="guide-help-bar">
            <button type="button" class="btn btn-danger-soft" id="btnGuideToTicket">
              🆘 Não resolveu? Gerar texto para Chamado
            </button>
            <button type="button" class="btn btn-outline" id="btnGuideSafety">
              ⚠️ Ver Limite de Segurança
            </button>
          </div>
        </div>
      </div>
    `;

    visiblePrints.forEach((p) => {
      const key = getPrintKey(p);
      const src = getResolvedPrintSrc(p);
      const panel = els.guideModalBody.querySelector(`[data-print-panel="${key}"]`);

      if (src) {
        const img = panel.querySelector(`[data-zoom-img="${key}"]`);
        const zoomBtn = panel.querySelector(`[data-zoom-print="${key}"]`);
        if (img) img.addEventListener('click', () => openLightbox(src, `${guide.title} (${p.label})`));
        if (zoomBtn) zoomBtn.addEventListener('click', () => openLightbox(src, `${guide.title} (${p.label})`));
      }

      panel.querySelector(`[data-test-print="${key}"]`).addEventListener('click', () => {
        pendingTestPrintKey = key;
        els.localPrintInput.value = '';
        els.localPrintInput.click();
      });
    });

    els.guideModalBody.querySelectorAll('input[data-step-idx]').forEach((cb) => {
      cb.addEventListener('change', (e) => {
        const idx = Number(e.target.dataset.stepIdx);
        if (e.target.checked) state.checkedSteps[guideId].add(idx);
        else state.checkedSteps[guideId].delete(idx);
        e.target.closest('.step-item').classList.toggle('done', e.target.checked);
      });
    });

    if (guide.tester) {
      Testers.bindEvents(els.guideModalBody);
    }

    els.guideModalBody.querySelector('#btnGuideToTicket').addEventListener('click', () => {
      closeModal(els.guideModal);
      openTicketModal(guide.id);
    });
    els.guideModalBody.querySelector('#btnGuideSafety').addEventListener('click', () => {
      openModal(els.safetyModal);
    });

    openModal(els.guideModal);
  }

  function openLightbox(src, caption) {
    els.lightboxImg.src = src;
    els.lightboxCaption.textContent = caption;
    openModal(els.lightbox);
  }

  async function refreshPrintsStatusFromServer() {
    try {
      const [statusRes, guidesRes] = await Promise.all([
        fetch('/api/prints/status', { cache: 'no-store' }),
        fetch('/api/guides', { cache: 'no-store' })
      ]);
      if (statusRes.ok) {
        PRINTS_SUMMARY = await statusRes.json();
        els.mapCountBadge.textContent = String(PRINTS_SUMMARY.counts?.all?.total ?? 34);
      }
      if (guidesRes.ok) {
        const data = await guidesRes.json();
        GUIDES = data.guides || GUIDES;
      }
      renderCards();
    } catch {
      // Mantem estado em memoria se a requisicao falhar
    }
  }

  function renderMapModal() {
    const counts = PRINTS_SUMMARY.counts || {
      all: { total: 0 },
      win10: { total: 0 },
      win11: { total: 0 },
      geral: { total: 0 }
    };
    const items = PRINTS_SUMMARY.items || [];

    const filtered = state.mapTab === 'all'
      ? items
      : items.filter((p) => p.scope === state.mapTab);

    const tabsHtml = `
      <div class="map-tabs">
        <button type="button" class="cat-chip ${state.mapTab === 'all' ? 'active' : ''}" data-map-tab="all">Todos (${counts.all.total})</button>
        <button type="button" class="cat-chip ${state.mapTab === 'win10' ? 'active' : ''}" data-map-tab="win10">Windows 10 Pro (${counts.win10.total})</button>
        <button type="button" class="cat-chip ${state.mapTab === 'win11' ? 'active' : ''}" data-map-tab="win11">Windows 11 Pro (${counts.win11.total})</button>
        <button type="button" class="cat-chip ${state.mapTab === 'geral' ? 'active' : ''}" data-map-tab="geral">Geral (${counts.geral.total})</button>
      </div>
    `;

    const rowsHtml = filtered.map((item) => {
      const isPreviewLoaded = Boolean(state.previewOverrides[item.key]);
      const loaded = item.exists || isPreviewLoaded;
      const statusBadge = loaded
        ? `<span class="status-dot status-ok">${isPreviewLoaded && !item.exists ? 'Teste local' : 'Carregado'}</span>`
        : '<span class="status-dot status-wait">Pendente</span>';

      return `
        <tr>
          <td>#${String(item.guideId).padStart(2, '0')}</td>
          <td>${renderScopePill(item.scope)}</td>
          <td><code>${escapeHtml(item.expectedPath || `static/prints/${item.key}.png`)}</code></td>
          <td>
            <strong>${escapeHtml(item.guideTitle)}</strong>
            <div class="map-guide-tip">${escapeHtml(item.captureGuide)}</div>
          </td>
          <td>${statusBadge}</td>
        </tr>
      `;
    }).join('');

    els.mapModalBody.innerHTML = `
      <div class="map-intro">
        <p>Coloque os arquivos dentro de <code>static/prints/</code> mantendo os nomes exatos abaixo (aceita <code>.png</code>, <code>.jpg</code>, <code>.jpeg</code> ou <code>.webp</code>). O servidor Python detecta automaticamente quais prints existem no disco.</p>
        <div class="map-actions">
          <button type="button" class="btn btn-outline btn-sm" id="btnRefreshMap">🔄 Revalidar Pasta</button>
          <button type="button" class="btn btn-secondary btn-sm" id="btnCopyPrintsList">📋 Copiar Lista</button>
        </div>
      </div>
      ${tabsHtml}
      <div class="table-wrap">
        <table class="map-table">
          <thead>
            <tr>
              <th>Guia</th>
              <th>Pasta</th>
              <th>Caminho Exato</th>
              <th>Problema e O que Destacar no Print</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            ${rowsHtml}
          </tbody>
        </table>
      </div>
    `;

    els.mapModalBody.querySelectorAll('[data-map-tab]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.mapTab = btn.dataset.mapTab;
        renderMapModal();
      });
    });

    els.mapModalBody.querySelector('#btnRefreshMap').addEventListener('click', async (e) => {
      e.target.disabled = true;
      e.target.textContent = 'Verificando...';
      await refreshPrintsStatusFromServer();
      renderMapModal();
    });

    els.mapModalBody.querySelector('#btnCopyPrintsList').addEventListener('click', async (e) => {
      const text = filtered
        .map((p) => `${p.expectedPath || `static/prints/${p.key}.png`}  ->  [#${p.guideId}] ${p.guideTitle}`)
        .join('\n');
      try {
        await navigator.clipboard.writeText(text);
        e.target.textContent = '✅ Lista copiada!';
        setTimeout(() => (e.target.textContent = '📋 Copiar Lista'), 2000);
      } catch {
        alert(text);
      }
    });
  }

  function initSafetyModal() {
    els.safetyList.innerHTML = SAFETY_RULES.map((rule) => `<li>${escapeHtml(rule)}</li>`).join('');
  }

  function getTicketPayload() {
    const guideId = Number(els.ticketProblemSelect.value);
    const doneSet = state.checkedSteps[guideId] || new Set();
    return {
      guideId,
      os: els.ticketOsSelect.value,
      user: els.ticketUserInput.value.trim(),
      sector: els.ticketSectorInput.value.trim(),
      asset: els.ticketAssetInput.value.trim(),
      extra: els.ticketExtraInput.value.trim(),
      checkedSteps: Array.from(doneSet)
    };
  }

  function updateTicketPreviewLocal() {
    const p = getTicketPayload();
    const guide = GUIDES.find((g) => g.id === p.guideId) || GUIDES[0];
    const doneSet = new Set(p.checkedSteps);
    const stepsChecked = guide.steps
      .map((s, idx) => `${doneSet.has(idx) ? '[x]' : '[ ]'} ${s}`)
      .join('\n');

    els.ticketPreview.value = [
      `CHAMADO DE SUPORTE - ${CONFIG.appName}`,
      `Problema: #${String(guide.id).padStart(2, '0')} - ${guide.title}`,
      `Sistema: ${p.os}`,
      `Solicitante: ${p.user || '(não informado)'}`,
      `Setor / Ramal: ${p.sector || '(não informado)'}`,
      `Patrimônio / Nome do PC: ${p.asset || '(não informado)'}`,
      '',
      'Verificações já tentadas pelo usuário:',
      stepsChecked,
      '',
      `Observações adicionais: ${p.extra || 'Nenhum detalhe adicional.'}`
    ].join('\n');
  }

  async function requestServerTicketProtocol() {
    try {
      const res = await fetch('/api/tickets/preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(getTicketPayload())
      });
      if (!res.ok) return;
      const data = await res.json();
      if (data.text) {
        els.ticketPreview.value = data.text;
        els.copyFeedback.textContent = `Protocolo ${data.protocol} gerado pelo servidor.`;
        els.copyFeedback.classList.remove('hidden');
        setTimeout(() => els.copyFeedback.classList.add('hidden'), 3500);
      }
    } catch {
      updateTicketPreviewLocal();
    }
  }

  function initTicketModal() {
    els.ticketProblemSelect.innerHTML = GUIDES.map(
      (g) => `<option value="${g.id}">#${String(g.id).padStart(2, '0')} - ${escapeHtml(g.title)}</option>`
    ).join('');

    const fields = [
      els.ticketProblemSelect,
      els.ticketOsSelect,
      els.ticketUserInput,
      els.ticketSectorInput,
      els.ticketAssetInput,
      els.ticketExtraInput
    ];
    fields.forEach((f) => f.addEventListener('input', updateTicketPreviewLocal));
    fields.forEach((f) => f.addEventListener('change', updateTicketPreviewLocal));

    els.btnRefreshTicketRef.addEventListener('click', requestServerTicketProtocol);

    els.btnCopyTicket.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(els.ticketPreview.value);
        els.copyFeedback.textContent = 'Texto copiado! Cole no portal de chamados ou no chat do suporte.';
        els.copyFeedback.classList.remove('hidden');
        setTimeout(() => els.copyFeedback.classList.add('hidden'), 3500);
      } catch {
        els.ticketPreview.select();
        document.execCommand('copy');
        els.copyFeedback.textContent = 'Texto selecionado e copiado!';
        els.copyFeedback.classList.remove('hidden');
      }
    });
  }

  function openTicketModal(preselectGuideId) {
    if (preselectGuideId) {
      els.ticketProblemSelect.value = String(preselectGuideId);
    }
    if (state.osFilter === 'win10') els.ticketOsSelect.value = 'Windows 10 Pro';
    if (state.osFilter === 'win11') els.ticketOsSelect.value = 'Windows 11 Pro';
    updateTicketPreviewLocal();
    openModal(els.ticketModal);
  }

  function openModal(modalEl) {
    modalEl.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  }

  function closeModal(modalEl) {
    modalEl.classList.add('hidden');
    if (modalEl === els.guideModal) {
      Testers.stopAll();
    }
    const anyOpen = document.querySelectorAll('.modal-backdrop:not(.hidden)').length > 0;
    if (!anyOpen) document.body.style.overflow = '';
  }

  function bindGlobalEvents() {
    els.osButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        state.osFilter = btn.dataset.osBtn;
        Storage.set('sosti_os', state.osFilter);
        updateOsButtons();
        renderCards();
      });
    });

    els.searchInput.addEventListener('input', (e) => {
      state.search = e.target.value;
      els.clearSearchBtn.classList.toggle('hidden', !state.search);
      renderCards();
    });

    els.clearSearchBtn.addEventListener('click', () => {
      state.search = '';
      els.searchInput.value = '';
      els.clearSearchBtn.classList.add('hidden');
      renderCards();
      els.searchInput.focus();
    });

    els.btnFontInc.addEventListener('click', () => {
      state.fontScale = Math.min(1.3, Number((state.fontScale + 0.1).toFixed(2)));
      Storage.set('sosti_font', String(state.fontScale));
      applyAccessibility();
    });
    els.btnFontDec.addEventListener('click', () => {
      state.fontScale = Math.max(0.9, Number((state.fontScale - 0.1).toFixed(2)));
      Storage.set('sosti_font', String(state.fontScale));
      applyAccessibility();
    });
    els.btnContrast.addEventListener('click', () => {
      state.highContrast = !state.highContrast;
      Storage.set('sosti_contrast', state.highContrast ? '1' : '0');
      applyAccessibility();
    });

    els.btnOpenMap.addEventListener('click', async () => {
      renderMapModal();
      openModal(els.mapModal);
      await refreshPrintsStatusFromServer();
      renderMapModal();
    });
    els.btnOpenSafety.addEventListener('click', () => openModal(els.safetyModal));
    els.btnFooterSafety.addEventListener('click', () => openModal(els.safetyModal));
    els.btnOpenTicket.addEventListener('click', () => openTicketModal());

    els.closeGuideModal.addEventListener('click', () => closeModal(els.guideModal));
    els.closeLightbox.addEventListener('click', () => closeModal(els.lightbox));
    els.closeMapModal.addEventListener('click', () => closeModal(els.mapModal));
    els.closeSafetyModal.addEventListener('click', () => closeModal(els.safetyModal));
    els.closeTicketModal.addEventListener('click', () => closeModal(els.ticketModal));

    [els.guideModal, els.lightbox, els.mapModal, els.safetyModal, els.ticketModal].forEach((m) => {
      m.addEventListener('click', (e) => {
        if (e.target === m) closeModal(m);
      });
    });

    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      if (!els.lightbox.classList.contains('hidden')) return closeModal(els.lightbox);
      if (!els.safetyModal.classList.contains('hidden')) return closeModal(els.safetyModal);
      if (!els.ticketModal.classList.contains('hidden')) return closeModal(els.ticketModal);
      if (!els.mapModal.classList.contains('hidden')) return closeModal(els.mapModal);
      if (!els.guideModal.classList.contains('hidden')) return closeModal(els.guideModal);
    });

    els.localPrintInput.addEventListener('change', (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file || !pendingTestPrintKey) return;
      const blobUrl = URL.createObjectURL(file);
      state.previewOverrides[pendingTestPrintKey] = blobUrl;
      renderCards();
      if (state.activeGuideId) openGuideModal(state.activeGuideId);
    });
  }

  function init() {
    els.mapCountBadge.textContent = String(PRINTS_SUMMARY.counts?.all?.total ?? 34);
    applyAccessibility();
    updateOsButtons();
    renderCategories();
    renderCards();
    initSafetyModal();
    initTicketModal();
    bindGlobalEvents();
  }

  init();
})();
