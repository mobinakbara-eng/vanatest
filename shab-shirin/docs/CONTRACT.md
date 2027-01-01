# Shab Shirin shop: shared contract

Small women's boutique in Chalus, Iran. One owner (non-technical, works from a phone) + a few customers. Persian, RTL.
No frameworks, no build step at runtime, no Composer/npm dependencies. PHP 8.1+, PDO (SQLite default, MySQL optional), cheap cPanel host.

## Layout
- `public/`  web root. `index.php` (front controller), `.htaccess`, `assets/`, `uploads/` (photos; PHP execution disabled)
- `app/`     PHP source, `data/` SQLite + logs + setup key. Both outside web root when possible and always denied by .htaccess
- `public/assets/api.js`   defines `window.API` (fetch based). `demo/mock.js` defines the same `window.API` in the browser
- `public/assets/shop.js|shop.css` storefront, `public/assets/admin.js|admin.css` portal, `base.css` tokens + fonts shared by both
- `demo/seed.json`  sample data used by BOTH the server seeder and the mock

## Money, numbers, text
All money is integer TOMAN in DB and API. Convert to rial only inside the gateway adapter if needed.
Server normalises Persian/Arabic digits and ي/ك -> ی/ک on input. Phones stored as `09xxxxxxxxx`.
All times: unix seconds. UI shows Jalali via `Intl.DateTimeFormat('fa-IR')`.
User text is always escaped at output. Error messages are short Persian sentences that say what to do.

## window.API
`API.call(method, path, body?) -> Promise<data>`; rejects with `{status, code, message, fields?}` (`fields`: {name: message}).
`API.upload(path, blob, filename) -> Promise<data>` (multipart field `file`). `API.demo` is true in the mock.
HTTP: JSON in/out. Success = 2xx with the data itself. Error = 4xx/5xx `{error:{code,message,fields?}}`.

## Objects
Category  `{id, slug, name, count}`
Product   `{id, slug, name, cat_id, desc, fabric, care, size_note, price, old_price|null, tone:"#hex", photos:[{id,url,thumb}], colors:[{name,hex}], variants:[{id,color,size,stock}], sold_out:bool, created, active, featured, sort}`
   stock in the PUBLIC api is capped at 5. `active` is only in admin responses. Product with no photo has `photos:[]`; UI draws a fabric-pattern tile from `tone`.
Settings (public) `{shop:{name,tagline,phone,whatsapp,instagram,address,hours,map_url,enamad_html}, shipping:[{id,name,note,price,pay_on_delivery:bool,needs_address:bool}], free_ship_over|null, pay:[{id:"online"|"card"|"cod", name, note}], card:{number,holder,bank}|null, return_days, pages:{about,returns,privacy,sizeguide}}`
   `card` details only appear in the order response for card orders, not in the public settings (public: null).
   `enamad_html` is replaced by `{enamad_id, enamad_code}`; UI builds the badge link itself, never raw HTML.
   `pay_on_delivery:true` on shipping = courier cost is paid by the receiver (price 0 in total).
Order (customer) `{code, status, pay_status, pay_method, created, expires|null, items:[{name,color,size,price,qty,slug,thumb}], subtotal, discount, ship_name, ship_cost, total, name, phone_masked, city, address, postal, tracking, ref_id, card:{...}|null, history:[{at,status}], can_pay:bool}`
status: `new` (waiting for payment/confirmation) `confirmed` `packing` `sent` `delivered` `canceled` `returned`
pay_status: `unpaid` `review` (card transfer reported) `paid` `refunded`

## Public API
GET  /api/boot                      -> {settings, categories, products}  (all active products; shop is small)
POST /api/cart/quote  {items:[{variant_id,qty}], shipping_id?, coupon?} -> {items:[{variant_id,ok,available,price,name}], subtotal, discount, coupon:{code,message,ok}|null, ship_cost, total}
POST /api/orders {items, name, phone, province, city, address, postal, note, shipping_id, pay_method, coupon, idem} -> {order, token, pay_url|null}
   `idem`: client uuid; same idem returns the same order. Prices and totals are ALWAYS computed on the server.
   Creates the order + reserves stock in one transaction. online: expires in 30 min; card: 24 h; cod: no expiry.
GET  /api/orders/{code}?token=...   -> {order}
POST /api/orders/track {code, phone} -> {order, token}         (rate limited)
POST /api/orders/{code}/pay {token}  -> {pay_url}               (retry online payment)
POST /api/orders/{code}/card {token, ref, last4} -> {order}     (report card-to-card transfer -> pay_status=review)
POST /api/orders/{code}/cancel {token} -> {order}               (only status new & not paid)
GET  /pay/callback (gateway return) -> verifies on server, redirects to /order/{code}?token=...&paid=1|0
In the mock `pay_url` is `#bank-{code}-{token}`; the storefront renders a clearly labelled pretend bank page for it, which calls `API.call('POST','/api/demo/pay',{code,token,ok:bool})`.

Error codes: `validation` 422, `stock` 409 (with fields: {variant_id: message}), `not_found` 404, `auth` 401, `csrf` 403, `rate` 429, `closed` 403, `gateway` 502.

## Admin API (session cookie HttpOnly SameSite=Lax; header `X-CSRF` from login/me on every non-GET)
POST /api/admin/login {user,pass} -> {csrf, user}    GET /api/admin/me -> {csrf,user}|401    POST /api/admin/logout
POST /api/admin/password {old,new}
GET  /api/admin/summary -> {today:{orders,total}, month:{orders,total}, to_confirm, to_pack, low_stock:[{product_id,name,color,size,stock}], days:[{date,total,orders}] (last 14)}
GET  /api/admin/products -> {products} (full stock, inactive too)
POST /api/admin/products {product fields, colors, variants:[{id?,color,size,stock}]} -> {product}
PUT  /api/admin/products/{id} (same, partial allowed) -> {product}     DELETE -> {ok} (soft delete; old orders stay intact)
POST /api/admin/products/{id}/restore -> {product}
POST /api/admin/products/{id}/photos (upload) -> {photo}   PUT /api/admin/products/{id}/photos {order:[ids]}   DELETE /api/admin/photos/{id}
PUT  /api/admin/products/order {ids:[...]}
GET/POST /api/admin/categories, PUT/DELETE /api/admin/categories/{id}, PUT /api/admin/categories/order {ids}   (DELETE refused when it has products)
GET  /api/admin/orders?status=&q=&page= -> {orders:[OrderAdmin], counts:{status:n}, pages}
GET  /api/admin/orders/{id} -> {order}   OrderAdmin = Order + {id, phone, province, note, coupon, admin_note, card_ref, card_last4, attention|null}
PUT  /api/admin/orders/{id} {status?, pay_status?, tracking?, admin_note?} -> {order}   (cancel/return puts stock back once)
GET/POST /api/admin/coupons, PUT/DELETE /api/admin/coupons/{id}   {id,code,type:"percent"|"fixed",value,min,max_uses,uses,expires|null,active}
GET/PUT /api/admin/settings  -> full settings incl. {gateway:{driver:"zarinpal"|"zibal", sandbox:bool, merchant_set:bool, merchant? (write only)}, sms:{enabled, key_set, key? (write only), sender}, card}

## Routes (UI)
Server mode uses real paths, demo mode uses plain hashes (letters, digits, hyphen only):
| view | path | hash |
|---|---|---|
| home | / | #home |
| list | /c/{slug}, /all | #c-{slug}, #all |
| product | /p/{slug} | #p-{slug} |
| cart | /cart | #cart |
| checkout | /checkout | #checkout |
| order | /order/{code}?token= | #order-{code}-{token} |
| track | /track | #track |
| page | /about /returns /sizeguide /privacy | #about ... |
| portal | /admin | #admin |
Slugs are ascii `[a-z0-9-]`, codes are like `SH7K2QX` (no 0/O/1/I), tokens 32 hex.

## Design (light only)
Never dark or black surfaces. No invented garment photos anywhere: product tiles without a photo show a CSS/SVG textile pattern in the product's own colour.
Use the tokens in `public/assets/base.css`. Display font Messiri, text Estedad. Min 44px targets, 16px inputs, visible focus, no horizontal scroll at 360px, motion off under prefers-reduced-motion.
Words: say «پرتال», «سبد خرید», «سفارش». Short, warm, formal «شما». No emoji.
