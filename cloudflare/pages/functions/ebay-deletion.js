// eBay Marketplace Account Deletion endpoint for the wavebreak8 store (owner, 2026-10-02), a Pages
// Function on the wavebreak8 Pages project. eBay is given https://wavebreak8.pages.dev/ebay-deletion.
//
// GET ?challenge_code=...  answers eBay's check: SHA-256 of challenge code + verification token
//                          + endpoint, as hex, in {"challengeResponse": ...}.
// POST                     acknowledges a deletion notice with 204 (docs/ebay-api.md).
//
// VERIFICATION_TOKEN is a variable on the Pages project (production), typed into eBay's page by
// the owner from the Cloudflare dashboard. It is never in this file or in chat.

export async function onRequestPost() {
  return new Response(null, { status: 204 });
}

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const code = url.searchParams.get("challenge_code");
  if (!code) return new Response("Missing challenge_code", { status: 400 });
  if (!env.VERIFICATION_TOKEN) return new Response("VERIFICATION_TOKEN is not set", { status: 500 });
  const data = new TextEncoder().encode(code + env.VERIFICATION_TOKEN + url.origin + url.pathname);
  const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", data));
  const hex = Array.from(hash, (b) => b.toString(16).padStart(2, "0")).join("");
  return new Response(JSON.stringify({ challengeResponse: hex }), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}
