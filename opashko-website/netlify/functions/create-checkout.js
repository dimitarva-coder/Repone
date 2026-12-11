// Creates a Stripe Checkout page for one order and returns its URL.
// Card payment only, paid at the moment of ordering. Nothing is charged automatically later.
const catalog = require('../../catalog.json');
const { validate, quote, metadata } = require('../../order.js');

const json = (statusCode, body) => ({
  statusCode,
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify(body)
});

function makeHandler(getStripe) {
  return async (event) => {
    if (event.httpMethod !== 'POST') return json(405, { error: 'Методът не е позволен.' });
    let body;
    try { body = JSON.parse(event.body || '{}'); } catch { return json(400, { error: 'Невалидни данни.' }); }

    const v = validate(catalog, body);
    if (!v.ok) return json(422, { error: 'Провери отбелязаните полета.', errors: v.errors });
    const o = v.order;
    const q = quote(catalog, o);
    const origin = process.env.URL || (event.headers && (event.headers.origin || event.headers.Origin)) || '';
    const meta = metadata(catalog, o, q);

    const lineItems = [{
      quantity: 1,
      price_data: {
        currency: catalog.currency,
        unit_amount: Math.round(q.sub * 100),
        product_data: {
          name: `${catalog.boxes[o.box].name} · ${o.size} · за ${o.petName}`,
          description: `${o.pet === 'dog' ? 'Куче' : 'Котка'}, ${catalog.sizes[o.size].kg}`
        }
      }
    }];
    if (q.ship > 0) {
      lineItems.push({
        quantity: 1,
        price_data: {
          currency: catalog.currency,
          unit_amount: Math.round(q.ship * 100),
          product_data: { name: `Доставка: ${catalog.delivery[o.delivery].label}` }
        }
      });
    }

    try {
      const session = await getStripe().checkout.sessions.create({
        mode: 'payment',
        payment_method_types: ['card'],
        locale: 'bg',
        customer_email: o.email,
        line_items: lineItems,
        metadata: meta,
        payment_intent_data: { description: `Опашко: ${lineItems[0].price_data.product_data.name}`, metadata: meta },
        success_url: `${origin}/uspeh.html?session_id={CHECKOUT_SESSION_ID}`,
        cancel_url: `${origin}/#poruchka`
      });
      return json(200, { url: session.url });
    } catch (err) {
      console.error('Stripe error', err && err.message);
      return json(502, { error: 'Плащането не може да започне в момента. Опитай отново след малко.' });
    }
  };
}

let client;
exports.handler = makeHandler(() => {
  if (!client) client = require('stripe')(process.env.STRIPE_SECRET_KEY);
  return client;
});
exports.makeHandler = makeHandler;
