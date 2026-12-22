// Vercel serverless function: sends the contact form to info@sinver.es through Resend.
//
// Environment variables (Vercel → Settings → Environment Variables):
//   RESEND_API_KEY   required
//   CONTACT_TO       optional, default info@sinver.es (comma separated for several)
//   CONTACT_FROM     optional, default "Sinver <onboarding@resend.dev>" (verify sinver.es in Resend to use web@sinver.es)
//   SITE_URL         optional, default https://sinver.es

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

export default async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ ok: false, error: "method_not_allowed" });
  }
  const b = typeof req.body === "string" ? JSON.parse(req.body || "{}") : req.body || {};

  // honeypot: bots fill the hidden field
  if (b.website) return res.status(200).json({ ok: true });

  const nombre = String(b.nombre || "").trim();
  const telefono = String(b.telefono || "").trim();
  const email = String(b.email || "").trim();
  const asunto = String(b.asunto || "").trim();
  const mensaje = String(b.mensaje || "").trim();
  const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email);
  if (nombre.length < 3 || telefono.length < 6 || !emailOk || asunto.length < 2 || mensaje.length < 3 || !b.acepto) {
    return res.status(400).json({ ok: false, error: "invalid" });
  }

  const key = process.env.RESEND_API_KEY;
  if (!key) return res.status(500).json({ ok: false, error: "not_configured" });

  const to = (process.env.CONTACT_TO || "info@sinver.es").split(",").map((s) => s.trim()).filter(Boolean);
  const from = process.env.CONTACT_FROM || "Sinver <onboarding@resend.dev>";
  const site = process.env.SITE_URL || "https://sinver.es";
  const ip = String(req.headers["x-forwarded-for"] || req.headers["x-real-ip"] || "").split(",")[0].trim();
  const lang = ["es", "en", "it"].includes(b.lang) ? b.lang : "es";

  const row = (label, value) =>
    `<tr><td style="padding:10px 0;width:130px;color:#5b7075;font-size:13px;vertical-align:top;">${label}</td><td style="padding:10px 0;color:#00282d;font-size:15px;">${value}</td></tr>`;
  const html = `<!doctype html><html><body style="margin:0;background:#f6f7f4;font-family:Inter,Arial,sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:28px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;background:#fff;border-radius:14px;overflow:hidden;border:1px solid #dfe5e3;">
<tr><td style="background:#00282d;padding:26px 32px;"><span style="font:700 26px Georgia,serif;color:#fff;">Sinver</span><span style="display:block;color:#4be8c4;font-size:12px;letter-spacing:.14em;margin-top:6px;">NUEVO MENSAJE DESDE LA WEB</span></td></tr>
<tr><td style="padding:26px 32px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
${row("Nombre", esc(nombre))}
${row("Teléfono", `<a href="tel:${esc(telefono)}" style="color:#00282d;">${esc(telefono)}</a>`)}
${row("Email", `<a href="mailto:${esc(email)}" style="color:#00282d;">${esc(email)}</a>`)}
${row("Asunto", esc(asunto))}
${row("Mensaje", esc(mensaje).replace(/\n/g, "<br>"))}
${row("Consentimiento", "Acepta la incorporación de sus datos al fichero CLIENTES Y PROVEEDORES")}
</table>
<p style="margin:22px 0 0;"><a href="mailto:${esc(email)}?subject=${encodeURIComponent("Re: " + asunto)}" style="display:inline-block;background:#f5622c;color:#fff;text-decoration:none;font-weight:600;font-size:14px;padding:13px 24px;border-radius:9px;">Responder a ${esc(nombre)}</a></p>
<p style="margin:22px 0 0;color:#8aa0a4;font-size:12px;">Idioma: ${lang.toUpperCase()} · IP: ${esc(ip || "n/d")} · ${esc(site)}</p>
</td></tr></table></td></tr></table></body></html>`;
  const text = `Nuevo mensaje desde la web\n\nNombre: ${nombre}\nTeléfono: ${telefono}\nEmail: ${email}\nAsunto: ${asunto}\n\n${mensaje}\n\nIdioma: ${lang} · IP: ${ip || "n/d"}`;

  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from, to, reply_to: email, subject: `[Web Sinver] ${asunto}`, html, text }),
    });
    if (!r.ok) {
      console.error("Resend error", r.status, await r.text());
      return res.status(502).json({ ok: false, error: "send_failed" });
    }
    return res.status(200).json({ ok: true });
  } catch (e) {
    console.error("contact error", e);
    return res.status(502).json({ ok: false, error: "send_failed" });
  }
}
