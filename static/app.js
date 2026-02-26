'use strict';

// --- DOM refs ---
const promptEl     = document.getElementById('prompt');
const charCountEl  = document.getElementById('charCount');
const lengthSlider = document.getElementById('length');
const lengthValue  = document.getElementById('lengthValue');
const samplesGroup = document.getElementById('samplesGroup');
const generateBtn  = document.getElementById('generateBtn');
const btnText      = generateBtn.querySelector('.btn-generate__text');
const btnIcon      = generateBtn.querySelector('.btn-generate__icon');
const btnLoader    = generateBtn.querySelector('.btn-generate__loader');
const resultsEl    = document.getElementById('results');
const resultsListEl= document.getElementById('resultsList');
const copyAllBtn   = document.getElementById('copyAllBtn');
const errorBanner  = document.getElementById('errorBanner');
const errorMsg     = document.getElementById('errorMessage');

// --- State ---
let selectedSamples = 1;

// --- Char counter ---
promptEl.addEventListener('input', () => {
  charCountEl.textContent = promptEl.value.length;
});

// --- Slider ---
lengthSlider.addEventListener('input', () => {
  lengthValue.textContent = `${lengthSlider.value} tokens`;
});

// --- Pill / samples selector ---
samplesGroup.addEventListener('click', (e) => {
  const pill = e.target.closest('.pill');
  if (!pill) return;
  samplesGroup.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
  pill.classList.add('active');
  selectedSamples = parseInt(pill.dataset.value, 10);
});

// --- Generate ---
generateBtn.addEventListener('click', generate);
promptEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) generate();
});

async function generate() {
  const prompt = promptEl.value.trim();
  if (!prompt) {
    promptEl.focus();
    shake(promptEl);
    return;
  }

  setLoading(true);
  hideError();
  hideResults();

  const params = new URLSearchParams({
    prompt,
    length:   lengthSlider.value,
    nsamples: selectedSamples,
  });

  try {
    const res = await fetch(`/generate?${params}`);
    if (!res.ok) {
      let detail = `Server error (${res.status})`;
      try { const j = await res.json(); detail = j.detail || detail; } catch {}
      throw new Error(detail);
    }
    const data = await res.json();
    renderResults(data.text);
  } catch (err) {
    showError(err.message);
  } finally {
    setLoading(false);
  }
}

// --- Render results ---
function renderResults(texts) {
  resultsListEl.innerHTML = '';

  texts.forEach((text, i) => {
    const item = document.createElement('article');
    item.className = 'result-item';
    item.style.animationDelay = `${i * 80}ms`;

    item.innerHTML = `
      <div class="result-item__header">
        <span class="result-item__label">
          <span class="result-item__label-dot"></span>
          Variation ${i + 1}
        </span>
        <button class="result-item__copy" title="Copy to clipboard" data-index="${i}">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
          </svg>
        </button>
      </div>
      <div class="result-item__body" data-text="${escapeAttr(text)}"></div>
    `;

    resultsListEl.appendChild(item);
    typeText(item.querySelector('.result-item__body'), text, i * 60);
  });

  resultsEl.hidden = false;

  // Copy individual
  resultsListEl.querySelectorAll('.result-item__copy').forEach(btn => {
    btn.addEventListener('click', () => {
      const body = btn.closest('.result-item').querySelector('.result-item__body');
      copyToClipboard(body.dataset.text, btn);
    });
  });
}

// --- Typewriter effect ---
function typeText(el, text, delay = 0) {
  el.classList.add('typing');
  el.textContent = '';
  let i = 0;
  const chunkSize = 4; // chars per frame for smooth but fast effect

  setTimeout(() => {
    function tick() {
      if (i < text.length) {
        el.textContent += text.slice(i, i + chunkSize);
        i += chunkSize;
        requestAnimationFrame(tick);
      } else {
        el.textContent = text; // ensure complete
        el.classList.remove('typing');
      }
    }
    requestAnimationFrame(tick);
  }, delay);
}

// --- Copy all ---
copyAllBtn.addEventListener('click', () => {
  const all = [...resultsListEl.querySelectorAll('.result-item__body')]
    .map((el, i) => `[Variation ${i + 1}]\n${el.dataset.text}`)
    .join('\n\n---\n\n');
  copyToClipboard(all, copyAllBtn);
});

// --- Helpers ---
function setLoading(on) {
  generateBtn.disabled = on;
  btnText.textContent = on ? 'Generating…' : 'Generate';
  btnIcon.hidden = on;
  btnLoader.hidden = !on;
}

function showError(msg) {
  errorMsg.textContent = msg;
  errorBanner.hidden = false;
}

function hideError() {
  errorBanner.hidden = true;
}

function hideResults() {
  resultsEl.hidden = true;
  resultsListEl.innerHTML = '';
}

async function copyToClipboard(text, btn) {
  try {
    await navigator.clipboard.writeText(text);
    const orig = btn.innerHTML;
    btn.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`;
    setTimeout(() => { btn.innerHTML = orig; }, 1800);
  } catch {
    /* clipboard not available */
  }
}

function escapeAttr(str) {
  return str.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

function shake(el) {
  el.style.animation = 'none';
  el.getBoundingClientRect(); // reflow
  el.style.animation = 'shake .4s ease';
  el.addEventListener('animationend', () => { el.style.animation = ''; }, { once: true });
}

// Inject shake keyframes once
const styleEl = document.createElement('style');
styleEl.textContent = `
  @keyframes shake {
    0%,100% { transform: translateX(0); }
    20%,60%  { transform: translateX(-6px); }
    40%,80%  { transform: translateX(6px); }
  }
`;
document.head.appendChild(styleEl);
