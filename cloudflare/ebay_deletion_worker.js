// eBay Marketplace Account Deletion endpoint for the wavebreak8 store (owner, 2026-10-02).
// Runs as a Cloudflare Worker named ebay-deletion; the endpoint eBay is given is
// https://ebay-deletion.<account>.workers.dev/ebay-deletion, exactly.
//
// GET ?challenge_code=...  answers eBay's check: SHA-256 of challenge code + verification token
//                          + endpoint, as hex, in {"challengeResponse": ...}.
// POST                     acknowledges a deletion notice with 204. The store keeps no eBay
//                          user names, so a notice needs no further action (docs/ebay-api.md).
//
// The verification token is a Worker secret, VERIFICATION_TOKEN, set in the Cloudflare
// dashboard and typed into eBay's page. It is never in this file or in chat.

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/ebay-deletion") return new Response("Not found", { status: 404 });
    if (request.method === "POST") return new Response(null, { status: 204 });
    if (request.method !== "GET") return new Response("Method not allowed", { status: 405 });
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
  },
};
