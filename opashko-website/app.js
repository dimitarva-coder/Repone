{
  const O = window.OpashkoOrder;
  const form = document.getElementById('order');
  const $ = (id) => document.getElementById(id);
  const eur = (n) => '€' + (Number.isInteger(n) ? n : n.toFixed(2)).toString().replace('.', ',');
  let cat = null;

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function radio(name) {
    const el = form.querySelector(`input[name="${name}"]:checked`);
    return el ? el.value : '';
  }

  const quick = () => radio('mode') !== 'full';

  function read() {
    const v = (id) => $(id).value;
    const o = {
      box: radio('box'), size: radio('size'), pet: radio('pet'), petName: v('petName'), petAge: v('petAge'),
      foodType: radio('foodType'), dryBrand: v('dryBrand'), wetBrand: v('wetBrand'), foodBrand: v('foodBrand'), flavour: v('flavour'), allergies: v('allergies'),
      surprises: [...form.querySelectorAll('input[name="surprises"]:checked')].map((i) => i.value),
      giftFrom: v('giftFrom'), giftMessage: v('giftMessage'),
      name: v('name'), phone: v('phone'), email: v('email'), courier: radio('courier'), delivery: radio('delivery'),
      city: v('city'), place: v('place'), note: v('note'),
      invoice: $('invoice').checked, company: v('company'), eik: v('eik'), vat: v('vat'), mol: v('mol'), companyAddress: v('companyAddress'),
      terms: $('terms').checked
    };
    // Quick order: we pick the brand and surprises, so hidden choices never change the price.
    if (quick()) Object.assign(o, { dryBrand: 'choose', wetBrand: 'choose', foodBrand: '', flavour: '', surprises: [], note: '' });
    return o;
  }

  function buildCatalogParts() {
    const sizes = Object.entries(cat.sizes);
    $('size-chips').innerHTML = sizes.map(([k, s], i) =>
      `<label><input type="radio" name="size" id="size-${esc(k)}" value="${esc(k)}"${i === 1 ? ' checked' : ''}><span>${esc(s.label)} <small>${esc(s.kg)} · ${esc(eur(s.price))}</small></span></label>`).join('');
    $('sizes').innerHTML = sizes.map(([, s]) =>
      `<div><b>${esc(s.label)}</b><span>${esc(s.kg)} храна</span><span>от ${esc(eur(s.price))}</span></div>`).join('');
    $('delivery-chips').innerHTML = Object.entries(cat.delivery).map(([k, d], i) =>
      `<label><input type="radio" name="delivery" id="del-${esc(k)}" value="${esc(k)}"${i === 0 ? ' checked' : ''}><span>${esc(d.label)} <small>${d.price === 0 ? 'безплатно' : '+' + esc(eur(d.price))}</small></span></label>`).join('');
    const fmt = (n) => String(n).replace('.', ',');
    const top = (cat.brands || []).filter((b) => b.facts).sort((a, b) => a.facts.top - b.facts.top);
    $('top5').innerHTML = top.map((b) => {
      const f = b.facts;
      return `<article class="fcard"><span class="rank">топ ${f.top}</span><h3>${esc(b.name)}</h3>
        <p class="ex">${b.origin ? esc(b.origin) + ' · ' : ''}${esc(f.example)}</p>
        <div class="figs"><div><b>${esc(fmt(f.protein))}%</b><span>протеин</span></div><div><b>${esc(fmt(f.fat))}%</b><span>мазнини</span></div></div>
        ${f.wet ? '<span class="wet">мокра храна</span>' : f.semi ? '<span class="wet">полувлажна храна</span>' : ''}
        <ul>${f.points.map((p) => `<li>${esc(p)}</li>`).join('')}</ul></article>`;
    }).join('');
    const others = (cat.brands || []).filter((b) => !b.facts).map((b) => b.name);
    $('other-brands').textContent = others.length > 1 ? others.slice(0, -1).join(', ') + ' и ' + others[others.length - 1] : others.join('');
    const min = Math.min(...sizes.map(([, s]) => s.price));
    document.querySelectorAll('[data-price]').forEach((el) => {
      const key = el.dataset.price;
      el.textContent = eur(key === 'min' ? min : min + cat.boxes[key].add);
    });
  }

  // Brand menus depend on dog/cat; keep the current choice when it still fits.
  let brandsFor = '';
  function fillBrands(pet) {
    if (brandsFor === pet) return;
    brandsFor = pet;
    for (const type of ['dry', 'wet']) {
      const sel = $(type + 'Brand'), keep = sel.value;
      const list = (cat.brands || []).filter((b) => b.pets.includes(pet) && b.types.includes(type));
      const opt = (b) => {
        const add = cat.tiers[b.tier].add;
        return `<option value="${esc(b.id)}">${esc(b.name)}${add.M ? ' (премиум)' : ''}</option>`;
      };
      sel.innerHTML = `<option value="choose">Изберете вие (подбираме ние)</option>` + list.map(opt).join('') + `<option value="other">Друга марка…</option>`;
      if ([...sel.options].some((op) => op.value === keep)) sel.value = keep;
    }
  }

  let agesFor = '';
  function fillAges(pet) {
    if (agesFor === pet) return;
    agesFor = pet;
    const sel = $('petAge'), keep = sel.value || 'adult';
    sel.innerHTML = O.LABEL.ages[pet].map(([v, l]) => `<option value="${v}">${esc(l)}</option>`).join('');
    sel.value = O.LABEL.ages[pet].some(([v]) => v === keep) ? keep : 'adult';
  }

  function update() {
    fillAges(radio('pet'));
    fillBrands(radio('pet'));
    form.className = quick() ? 'mode-quick' : 'mode-full';
    const o = read();
    const q = O.quote(cat, o);
    const box = cat.boxes[o.box], size = cat.sizes[o.size];
    $('sum-pet').textContent = o.petName.trim() ? `${o.petName.trim()} (${O.LABEL.pet[o.pet]})` : (o.pet === 'cat' ? 'твоята котка' : 'твоето куче');
    $('sum-box').textContent = box ? box.name : '—';
    $('sum-size').textContent = size ? `${size.label}, ${size.kg}` : '—';
    const ft = o.foodType, showDry = ft !== 'wet', showWet = ft !== 'dry';
    $('dry-wrap').hidden = !showDry; $('wet-wrap').hidden = !showWet;
    $('other-wrap').hidden = !((showDry && o.dryBrand === 'other') || (showWet && o.wetBrand === 'other'));
    const names = [showDry && O.brandName(cat, o.dryBrand, o.foodBrand.trim() || '…'), showWet && O.brandName(cat, o.wetBrand, o.foodBrand.trim() || '…')].filter(Boolean);
    $('sum-food').textContent = `${O.LABEL.foodType[ft]}: ${[...new Set(names)].join(' + ')}` + (q && q.food ? ` (+${eur(q.food)})` : '');
    const chosen = [showDry && o.dryBrand, showWet && o.wetBrand].filter(Boolean).map((id) => (cat.brands || []).find((b) => b.id === id)).filter((b) => b && b.facts);
    const p = cat.tiers.premium.add;
    $('brand-hint').textContent = chosen.map((b) => `${b.name}: ${String(b.facts.protein).replace('.', ',')}% протеин, ${b.facts.points[0]}.`).join(' ') + ` Премиум марките добавят ${eur(p.S)} / ${eur(p.M)} / ${eur(p.L)} за размер S / M / L. „Друга марка“ се смята като премиум.`;
    if (q) {
      $('sum-ship').textContent = q.ship === 0 ? 'безплатна' : `до вратата +${eur(q.ship)}`;
      $('sum-total').textContent = eur(q.total);
      $('bar-total').textContent = eur(q.total);
      $('pay').textContent = `Плати ${eur(q.total)} с карта`;
    }
    $('gift-fields').hidden = o.box !== 'gift';
    $('invoice-fields').hidden = !o.invoice;
    $('place-label').textContent = o.delivery === 'address' ? 'Адрес (улица, номер, етаж)' : `Офис или автомат на ${O.LABEL.courier[o.courier]}`;
  }

  function showErrors(errors) {
    form.querySelectorAll('.invalid').forEach((el) => el.classList.remove('invalid'));
    document.querySelectorAll('.err').forEach((el) => { el.textContent = ''; });
    Object.entries(errors).forEach(([k, msg]) => {
      const slot = document.querySelector(`.err[data-for="${k}"]`);
      if (slot) slot.textContent = msg;
      const input = $(k);
      if (input && input.tagName !== 'DIV') input.classList.add('invalid');
    });
    const first = Object.keys(errors)[0];
    const target = $(first) || document.querySelector(`.err[data-for="${first}"]`);
    if (target) { target.scrollIntoView({ block: 'center' }); if (target.focus) target.focus({ preventScroll: true }); }
  }

  function message(text, bad) {
    const m = $('form-msg');
    m.textContent = text; m.hidden = !text; m.classList.toggle('bad', !!bad);
  }

  async function submit(ev) {
    ev.preventDefault();
    message('');
    const data = read();
    const v = O.validate(cat, data);
    showErrors(v.errors);
    if (!v.ok) return;
    const btn = $('pay');
    btn.disabled = true; btn.textContent = 'Отваряме плащането…';
    try {
      const res = await fetch('/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
      const type = res.headers.get('content-type') || '';
      if (!type.includes('application/json')) throw new Error('preview');
      const out = await res.json();
      if (res.ok && out.url) { window.location.href = out.url; return; }
      if (out.errors) showErrors(out.errors);
      message(out.error || 'Нещо се обърка. Опитай отново.', true);
    } catch (e) {
      message(e.message === 'preview'
        ? 'Това е преглед на сайта. Плащането с карта ще работи, когато сайтът е публикуван със Stripe ключ.'
        : 'Няма връзка. Провери интернета и опитай отново.', e.message !== 'preview');
    }
    btn.disabled = false; update();
  }

  document.querySelectorAll('[data-pick]').forEach((b) => b.addEventListener('click', () => {
    $('box-' + b.dataset.pick).checked = true; update();
    document.getElementById('poruchka').scrollIntoView();
  }));
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  $('terms').addEventListener('change', () => { const s = document.querySelector('.err[data-for="terms"]'); if (s) s.textContent = ''; });
  form.addEventListener('submit', submit);

  // Box views: tabs with arrow-key support.
  const tabs = [...document.querySelectorAll('.boxtabs [role=tab]')];
  const showTab = (t) => {
    tabs.forEach((b) => {
      const on = b === t;
      b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
      $(b.getAttribute('aria-controls')).hidden = !on;
    });
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => showTab(t));
    t.addEventListener('keydown', (e) => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      const n = tabs[(i + d + tabs.length) % tabs.length]; showTab(n); n.focus();
    });
  });
  $('to-full').addEventListener('click', (e) => { e.preventDefault(); $('mode-full').checked = true; update(); $('dryBrand').focus(); });

  // Phone: show the total bar while filling the form, hide it once the label with the pay button is on screen.
  const bar = document.querySelector('.paybar');
  const seen = { form: false, label: false };
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { seen[e.target === form ? 'form' : 'label'] = e.isIntersecting; });
    bar.classList.toggle('show', seen.form && !seen.label);
  });
  io.observe(form);
  io.observe(document.querySelector('.ship-label'));

  fetch('catalog.json')
    .then((r) => r.json())
    .then((c) => { cat = c; buildCatalogParts(); update(); })
    .catch(() => message('Цените не можаха да се заредят. Презареди страницата.', true));
}
