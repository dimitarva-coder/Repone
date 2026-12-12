const test = require('node:test');
const assert = require('node:assert');
const catalog = require('../catalog.json');
const { validate, quote, metadata } = require('../order.js');
const { makeHandler } = require('../netlify/functions/create-checkout.js');

const good = {
  box: 'monthly', size: 'M', pet: 'cat', petName: 'Луна', petAge: 'adult', foodType: 'dry',
  dryBrand: 'brit-care', foodBrand: '', flavour: 'сьомга', allergies: '', surprises: ['toys', 'hack'], giftFrom: '', giftMessage: '',
  name: 'Мария Иванова', phone: '+359 88 123 4567', email: 'maria@example.com', courier: 'econt', delivery: 'office',
  city: 'София', place: 'Еконт Лозенец', note: '', invoice: false, terms: true
};

test('price from the catalog: office delivery free, door delivery a visible extra', () => {
  assert.deepStrictEqual(quote(catalog, { box: 'monthly', size: 'M', delivery: 'office' }), { sub: 38, food: 0, ship: 0, total: 38 });
  assert.deepStrictEqual(quote(catalog, { box: 'gift', size: 'L', delivery: 'address' }), { sub: 59, food: 0, ship: 2, total: 61 });
  assert.deepStrictEqual(quote({ ...catalog, freeDeliveryFrom: 50 }, { box: 'gift', size: 'L', delivery: 'address' }), { sub: 59, food: 0, ship: 0, total: 59 });
  assert.strictEqual(quote(catalog, { box: 'monthly', size: 'XL', delivery: 'office' }), null);
});

test('teen age is for dogs only', () => {
  assert.strictEqual(validate(catalog, { ...good, pet: 'dog', petAge: 'teen' }).ok, true);
  assert.ok(validate(catalog, { ...good, pet: 'cat', petAge: 'teen' }).errors.petAge);
});

test('quick order (brand chosen by us) costs the classic price', () => {
  const v = validate(catalog, { ...good, foodType: 'mix', dryBrand: 'choose', wetBrand: 'choose', surprises: [] });
  assert.strictEqual(v.ok, true);
  assert.strictEqual(quote(catalog, v.order).total, 38);
});

test('premium brands add the tier surcharge for the size', () => {
  const base = { box: 'monthly', size: 'M', delivery: 'office', pet: 'cat' };
  assert.strictEqual(quote(catalog, { ...base, foodType: 'dry', dryBrand: 'josera' }).total, 38);
  assert.strictEqual(quote(catalog, { ...base, foodType: 'mix', dryBrand: 'josera', wetBrand: 'applaws' }).total, 42);
  assert.strictEqual(quote(catalog, { ...base, size: 'L', foodType: 'wet', wetBrand: 'other' }).total, 60);
});

test('brand must fit the pet and food type; other brand needs a name', () => {
  assert.ok(validate(catalog, { ...good, pet: 'dog', foodType: 'wet', wetBrand: 'applaws' }).errors.wetBrand);
  assert.ok(validate(catalog, { ...good, foodType: 'dry', dryBrand: 'animonda' }).errors.dryBrand);
  assert.ok(validate(catalog, { ...good, dryBrand: 'other', foodBrand: '' }).errors.foodBrand);
  assert.strictEqual(validate(catalog, { ...good, dryBrand: 'other', foodBrand: 'Acana' }).ok, true);
  const v = validate(catalog, { ...good, foodType: 'mix', wetBrand: 'carnilove' });
  const m = metadata(catalog, v.order, quote(catalog, v.order));
  assert.strictEqual(m.dry_brand, 'Brit Care'); assert.strictEqual(m.wet_brand, 'Carnilove'); assert.strictEqual(m.premium_food, '4.00');
});

test('validation: good order passes and unknown surprises are dropped', () => {
  const v = validate(catalog, good);
  assert.strictEqual(v.ok, true, JSON.stringify(v.errors));
  assert.deepStrictEqual(v.order.surprises, ['toys']);
});

test('validation: missing terms, bad email, gift without sender, bad EIK', () => {
  const v = validate(catalog, { ...good, terms: false, email: 'x@', box: 'gift', invoice: true, eik: '12', company: 'Опашко ЕООД', mol: 'М. И.', companyAddress: 'София, ул. 1' });
  assert.strictEqual(v.ok, false);
  for (const k of ['terms', 'email', 'giftFrom', 'eik']) assert.ok(v.errors[k], k);
});

test('metadata stays within Stripe limits', () => {
  const v = validate(catalog, { ...good, allergies: 'а'.repeat(200) });
  const m = metadata(catalog, v.order, quote(catalog, v.order));
  assert.ok(Object.keys(m).length <= 50);
  for (const [k, val] of Object.entries(m)) { assert.ok(k.length <= 40); assert.ok(val.length <= 500); }
});

test('handler: charges the server price by card only, ignoring a tampered price', async () => {
  let args;
  const fake = { checkout: { sessions: { create: async (a) => { args = a; return { url: 'https://checkout.stripe.com/x' }; } } } };
  process.env.URL = 'https://opashko.bg';
  const res = await makeHandler(() => fake)({ httpMethod: 'POST', body: JSON.stringify({ ...good, total: 1 }), headers: {} });
  assert.strictEqual(res.statusCode, 200);
  assert.strictEqual(JSON.parse(res.body).url, 'https://checkout.stripe.com/x');
  assert.deepStrictEqual(args.payment_method_types, ['card']);
  assert.strictEqual(args.mode, 'payment');
  assert.strictEqual(args.line_items[0].price_data.unit_amount, 3800);
  assert.strictEqual(args.line_items.length, 1);
  assert.strictEqual(args.success_url, 'https://opashko.bg/uspeh.html?session_id={CHECKOUT_SESSION_ID}');
});

test('handler: rejects invalid orders and wrong methods', async () => {
  const h = makeHandler(() => { throw new Error('must not reach Stripe'); });
  assert.strictEqual((await h({ httpMethod: 'GET' })).statusCode, 405);
  assert.strictEqual((await h({ httpMethod: 'POST', body: '{bad' })).statusCode, 400);
  assert.strictEqual((await h({ httpMethod: 'POST', body: JSON.stringify({ ...good, terms: false }) })).statusCode, 422);
});
