import http from "node:http";
import ejs from "ejs";

const PORT = Number(process.env.PORT || 10000);
const FLAG = process.env.FLAG || "nanoCTF{development_flag_not_for_production}";
const page = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LetterForge</title><style>
:root{color-scheme:dark;font:15px system-ui;background:#0b0b0f;color:#e8e8ee}body{max-width:780px;margin:7vh auto;padding:0 22px}h1{font-size:2.6rem}textarea{box-sizing:border-box;width:100%;min-height:170px;padding:14px;background:#171720;color:#e8e8ee;border:1px solid #3b3b48;border-radius:8px;font:14px ui-monospace,monospace}button{margin-top:12px;padding:10px 18px;background:#2d5bff;color:white;border:0;border-radius:7px;font:inherit}pre,.output{white-space:pre-wrap;overflow-wrap:anywhere;background:#171720;padding:16px;border-radius:8px;border:1px solid #30303b}.muted{color:#9ca3af}
</style></head><body><p class="muted">NANOCTF / WEB EXPLOITATION</p><h1>LetterForge</h1><p>Preview a personalised letter using our template engine. The preview service accepts a template and renders it with your supplied recipient name.</p><form method="post" action="/preview"><label for="template">Template</label><textarea id="template" name="template"><h2>Hello <%= name %></h2>
<p>Your account summary is ready.</p></textarea><p><label for="name">Recipient name</label><br><input id="name" name="name" value="Analyst" style="padding:10px;background:#171720;color:white;border:1px solid #444;border-radius:7px"></p><button>Render preview</button></form><p class="muted">Supported syntax: EJS template tags.</p><div id="output"></div></body></html>`;

function send(res, status, text, type = "application/json; charset=utf-8") {
  res.writeHead(status, { "content-type": type, "cache-control": "no-store", "x-content-type-options": "nosniff" });
  res.end(type.startsWith("application/json") ? JSON.stringify(text) : text);
}
async function readBody(req) {
  let raw = "";
  for await (const chunk of req) { raw += chunk; if (raw.length > 12000) throw new Error("too large"); }
  return new URLSearchParams(raw);
}
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url || "/", "http://localhost");
  if (req.method === "GET" && url.pathname === "/health") return send(res, 200, { status: "ok" });
  if (req.method === "GET" && (url.pathname === "/" || url.pathname === "/index.html")) return send(res, 200, page, "text/html; charset=utf-8");
  if (req.method === "POST" && url.pathname === "/preview") {
    try {
      const form = await readBody(req);
      const template = form.get("template") || "";
      const name = String(form.get("name") || "Analyst").slice(0, 80);
      if (template.length > 6000) return send(res, 413, "Template too large", "text/plain; charset=utf-8");
      // Intentional challenge flaw: user-controlled template source is compiled and executed.
      const rendered = ejs.render(template, { name, preview: true });
      const safe = rendered.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
      return send(res, 200, `<!doctype html><html><head><meta charset="utf-8"><title>Preview</title><style>body{font:15px system-ui;max-width:780px;margin:8vh auto;padding:0 22px;background:#0b0b0f;color:#e8e8ee}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#171720;padding:16px;border-radius:8px}a{color:#9ab0ff}</style></head><body><h1>Rendered preview</h1><pre>${safe}</pre><p><a href="/">← Back to LetterForge</a></p></body></html>`, "text/html; charset=utf-8");
    } catch (error) {
      return send(res, 400, `<!doctype html><html><body><h1>Template error</h1><pre>${String(error.message).replaceAll("<","&lt;")}</pre><a href="/">Back</a></body></html>`, "text/html; charset=utf-8");
    }
  }
  return send(res, 404, { error: "Not found" });
});
server.listen(PORT, "0.0.0.0", () => console.log(`Template Trouble listening on ${PORT}`));
process.on("SIGTERM", () => server.close(() => process.exit(0)));
