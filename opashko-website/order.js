/* Shared order rules for the page (browser) and the payment function (Node).
   The price is always recalculated on the server from catalog.json,
   so a changed price in the browser cannot change what the card is charged. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.OpashkoOrder = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  var round2 = function (n) { return Math.round(n * 100) / 100; };

  function findBrand(cat, id) {
    var list = cat.brands || [];
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }
  // 'choose' = we pick (classic price), 'other' = customer names a brand (premium price, to be safe)
  function brandOk(cat, id, pet, type) {
    if (id === 'choose' || id === 'other') return true;
    var b = findBrand(cat, id);
    return !!b && b.pets.indexOf(pet) >= 0 && b.types.indexOf(type) >= 0;
  }
  function brandTier(cat, id) {
    if (id === 'other') return 'premium';
    var b = findBrand(cat, id);
    return b ? b.tier : 'classic';
  }
  function chosenBrands(o) {
    var ids = [];
    if (o.foodType === 'dry' || o.foodType === 'mix') ids.push(o.dryBrand);
    if (o.foodType === 'wet' || o.foodType === 'mix') ids.push(o.wetBrand);
    return ids;
  }
  // Premium food surcharge for the size: the highest tier among the chosen brands.
  function foodAdd(cat, o) {
    if (!cat.tiers) return 0;
    var add = 0;
    chosenBrands(o).forEach(function (id) {
      var t = cat.tiers[brandTier(cat, id)];
      if (t && t.add[o.size] > add) add = t.add[o.size];
    });
    return add;
  }
  function brandName(cat, id, other) {
    if (id === 'choose') return 'по избор на Опашко';
    if (id === 'other') return 'друга: ' + other;
    var b = findBrand(cat, id);
    return b ? b.name : '';
  }

  function quote(cat, o) {
    var size = cat.sizes[o.size], box = cat.boxes[o.box], del = cat.delivery[o.delivery];
    if (!size || !box || !del) return null;
    var food = foodAdd(cat, o);
    var sub = round2(size.price + box.add + food);
    var ship = (cat.freeDeliveryFrom != null && sub >= cat.freeDeliveryFrom) ? 0 : del.price;
    return { sub: sub, food: food, ship: round2(ship), total: round2(sub + ship) };
  }

  var str = function (v) { return typeof v === 'string' ? v.trim() : ''; };
  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var PHONE = /^\+?[0-9 ()\-]{8,20}$/;

  function validate(cat, b) {
    b = b || {};
    var e = {}, o = {};
    function pick(key, list, msg) { o[key] = str(b[key]); if (list.indexOf(o[key]) < 0) e[key] = msg; }
    function text(key, min, max, msg) {
      o[key] = str(b[key]);
      if (o[key].length < min || o[key].length > max) e[key] = msg;
    }
    pick('box', Object.keys(cat.boxes), 'Избери кутия.');
    pick('size', Object.keys(cat.sizes), 'Избери размер.');
    pick('pet', ['dog', 'cat'], 'Куче или котка?');
    text('petName', 1, 40, 'Напиши името на любимеца.');
    pick('petAge', o.pet === 'dog' ? ['baby', 'teen', 'adult', 'senior'] : ['baby', 'adult', 'senior'], 'Избери възраст.');
    pick('foodType', ['dry', 'wet', 'mix'], 'Избери вид храна.');
    var needDry = o.foodType === 'dry' || o.foodType === 'mix', needWet = o.foodType === 'wet' || o.foodType === 'mix';
    o.dryBrand = needDry ? str(b.dryBrand) : '';
    o.wetBrand = needWet ? str(b.wetBrand) : '';
    if (needDry && !brandOk(cat, o.dryBrand, o.pet, 'dry')) e.dryBrand = 'Избери марка суха храна.';
    if (needWet && !brandOk(cat, o.wetBrand, o.pet, 'wet')) e.wetBrand = 'Избери марка мокра храна.';
    if (o.dryBrand === 'other' || o.wetBrand === 'other') text('foodBrand', 2, 80, 'Напиши коя марка.');
    else text('foodBrand', 0, 80, 'Твърде дълго.');
    text('flavour', 0, 80, 'Твърде дълго.');
    text('allergies', 0, 200, 'До 200 знака.');
    var allowed = ['treats', 'toys', 'care'];
    o.surprises = Array.isArray(b.surprises) ? b.surprises.filter(function (s) { return allowed.indexOf(s) >= 0; }) : [];
    text('giftFrom', 0, 60, 'До 60 знака.');
    text('giftMessage', 0, 240, 'До 240 знака.');
    if (o.box === 'gift' && !o.giftFrom) e.giftFrom = 'От кого е подаръкът?';

    text('name', 2, 80, 'Напиши име и фамилия.');
    o.email = str(b.email); if (!EMAIL.test(o.email) || o.email.length > 120) e.email = 'Провери имейла.';
    o.phone = str(b.phone); if (!PHONE.test(o.phone)) e.phone = 'Провери телефона.';
    pick('courier', ['econt', 'speedy'], 'Избери куриер.');
    pick('delivery', Object.keys(cat.delivery), 'Избери къде да доставим.');
    text('city', 2, 60, 'Напиши населено място.');
    text('place', 3, 160, o.delivery === 'address' ? 'Напиши адреса.' : 'Напиши офиса или автомата.');
    text('note', 0, 200, 'До 200 знака.');

    o.invoice = b.invoice === true;
    if (o.invoice) {
      text('company', 2, 120, 'Напиши името на фирмата.');
      o.eik = str(b.eik); if (!/^\d{9}(\d{4})?$/.test(o.eik)) e.eik = 'ЕИК е 9 или 13 цифри.';
      o.vat = str(b.vat).toUpperCase(); if (o.vat && !/^BG\d{9,10}$/.test(o.vat)) e.vat = 'Формат: BG и 9–10 цифри.';
      text('mol', 2, 80, 'Напиши МОЛ.');
      text('companyAddress', 5, 160, 'Напиши адреса на фирмата.');
    }
    if (b.terms !== true) e.terms = 'Трябва да приемеш условията.';
    return { ok: Object.keys(e).length === 0, errors: e, order: o };
  }

  var LABEL = {
    pet: { dog: 'куче', cat: 'котка' },
    petAge: { baby: 'до 1 г.', teen: 'тийнейджър (1–3 г.)', adult: 'пораснало', senior: 'сеньор (7+ г.)' },
    ages: {
      dog: [['baby', 'Кученце (до 1 г.)'], ['teen', 'Тийнейджър (1–3 г.)'], ['adult', 'Пораснало (3–7 г.)'], ['senior', 'Сеньор (7+ г.)']],
      cat: [['baby', 'Коте (до 1 г.)'], ['adult', 'Пораснало (1–7 г.)'], ['senior', 'Сеньор (7+ г.)']]
    },
    foodType: { dry: 'суха', wet: 'мокра', mix: 'суха + мокра' },
    surprises: { treats: 'лакомства', toys: 'играчки', care: 'грижа и козметика' },
    courier: { econt: 'Еконт', speedy: 'Спиди' }
  };

  // Flat key/value pairs for Stripe (max 50 keys, 500 characters each).
  function metadata(cat, o, q) {
    var m = {
      box: cat.boxes[o.box].name, size: o.size + ' (' + cat.sizes[o.size].kg + ')',
      pet: LABEL.pet[o.pet], pet_name: o.petName, pet_age: LABEL.petAge[o.petAge],
      food: LABEL.foodType[o.foodType], dry_brand: brandName(cat, o.dryBrand, o.foodBrand), wet_brand: brandName(cat, o.wetBrand, o.foodBrand), premium_food: q.food ? q.food.toFixed(2) : '', flavour: o.flavour, allergies: o.allergies,
      surprises: o.surprises.map(function (s) { return LABEL.surprises[s]; }).join(', '),
      gift_from: o.giftFrom, gift_message: o.giftMessage,
      customer: o.name, phone: o.phone,
      courier: LABEL.courier[o.courier], delivery: cat.delivery[o.delivery].label,
      city: o.city, place: o.place, note: o.note,
      subtotal: q.sub.toFixed(2), shipping: q.ship.toFixed(2), total: q.total.toFixed(2)
    };
    if (o.invoice) {
      m.invoice = 'да'; m.company = o.company; m.eik = o.eik; m.vat = o.vat; m.mol = o.mol; m.company_address = o.companyAddress;
    }
    Object.keys(m).forEach(function (k) { if (!m[k]) delete m[k]; else m[k] = String(m[k]).slice(0, 500); });
    return m;
  }

  return { quote: quote, validate: validate, metadata: metadata, brandName: brandName, brandOk: brandOk, LABEL: LABEL };
});
