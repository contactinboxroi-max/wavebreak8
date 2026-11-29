// The brand's own address, oldmanwinterco.pages.dev (owner, 2026-11-23: "maybe change website adress to
// oldmanwinterco. free only for now", then "walk me through 3"). The same site is published to two Pages projects,
// wavebreak8 and oldmanwinterco. On the brand address:
//   - while its project has no PayPal secret, every visit is sent on to the mask page on wavebreak8.pages.dev, so
//     nobody meets a shop whose checkout is the lesser one;
//   - once the secret is there, "/" opens the mask page on the brand address itself.
// The visitor's tag (?src=...) is kept either way. _routes.json keeps this off every other path's static files.
const BRAND = "oldmanwinterco.pages.dev";

export async function onRequest({ request, env, next }) {
  const u = new URL(request.url);
  if (u.hostname !== BRAND) return next();
  // Threads' permission page comes back here with a one-time code (the app's redirect address, 2026-11-29). It is kept
  // for one hour in the shop's private store, read once by `brand_post.py threads-token` and deleted, and never put
  // into the page's address.
  if (u.pathname === "/" && u.searchParams.get("code") && env.COUNTS) {
    await env.COUNTS.put("oauth|threads|code|", u.searchParams.get("code"), { expirationTtl: 3600 });
    return Response.redirect(u.origin + "/masks/", 302);
  }
  if (!env.PAYPAL_CLIENT_ID || !env.PAYPAL_CLIENT_SECRET) {
    if (u.pathname === "/" || u.pathname.startsWith("/masks")) return Response.redirect("https://wavebreak8.pages.dev/masks/" + u.search, 302);
    return next();
  }
  if (u.pathname === "/") return Response.redirect(u.origin + "/masks/" + u.search, 302);
  return next();
}
