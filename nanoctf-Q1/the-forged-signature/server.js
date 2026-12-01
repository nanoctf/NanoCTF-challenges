
import http from "node:http";
import { createHash, timingSafeEqual } from "node:crypto";

const PORT = Number(process.env.PORT || 10000);
const SECRET_HEX = process.env.SECRET_KEY || "";

const DECOY_FLAG =
  "nanoCTF{your_actual_forged_signature_flag}";

const REAL_FLAG =
  process.env.FLAG ||
  "nanoCTF{length_extension_is_not_a_signature}";

const secret = Buffer.from(SECRET_HEX, "hex");

if (
  secret.length < 16 ||
  secret.length > 32 ||
  secret.toString("hex") !== SECRET_HEX.toLowerCase()
) {
  throw new Error(
    "SECRET_KEY must be 32-64 hex characters (16-32 secret bytes)."
  );
}

const originalMessage = Buffer.from(
  "user=guest&role=user",
  "utf8"
);

const originalSignature = createHash("sha256")
  .update(Buffer.concat([secret, originalMessage]))
  .digest("hex");

const suffix = Buffer.from("&role=admin", "utf8");

function send(
  res,
  status,
  data,
  type = "application/json; charset=utf-8"
) {
  res.writeHead(status, {
    "content-type": type,
    "cache-control": "no-store",
    "x-content-type-options": "nosniff"
  });

  res.end(
    type.startsWith("application/json")
      ? JSON.stringify(data)
      : data
  );
}

async function readJson(req) {
  const chunks = [];
  let size = 0;

  for await (const chunk of req) {
    size += chunk.length;

    if (size > 8192) {
      throw new Error("Request body too large");
    }

    chunks.push(chunk);
  }

  return JSON.parse(
    Buffer.concat(chunks).toString("utf8")
  );
}

// Shared vulnerable signature verification
function verifyForgery(body) {
  if (
    typeof body.forged_message_b64 !== "string" ||
    typeof body.signature !== "string"
  ) {
    return false;
  }

  if (!/^[0-9a-f]{64}$/i.test(body.signature)) {
    return false;
  }

  const forged = Buffer.from(
    body.forged_message_b64,
    "base64"
  );

  if (
    forged.length > 4096 ||
    forged.toString("base64").replace(/=+$/, "") !==
      body.forged_message_b64.replace(/=+$/, "")
  ) {
    return false;
  }

  // Vulnerable MAC construction:
  // SHA256(secret || message)
  const expected = createHash("sha256")
    .update(Buffer.concat([secret, forged]))
    .digest();

  const supplied = Buffer.from(body.signature, "hex");

  if (!timingSafeEqual(expected, supplied)) {
    return false;
  }

  const hasOriginal = forged
    .subarray(0, originalMessage.length)
    .equals(originalMessage);

  const endsWithAdmin =
    forged.length >= suffix.length &&
    forged.subarray(-suffix.length).equals(suffix);

  return (
    hasOriginal &&
    endsWithAdmin &&
    forged.length >
      originalMessage.length + suffix.length
  );
}

const server = http.createServer(async (req, res) => {
  const url = new URL(
    req.url || "/",
    "http://localhost"
  );

  // Health endpoint
  if (
    req.method === "GET" &&
    url.pathname === "/health"
  ) {
    return send(res, 200, {
      status: "ok"
    });
  }

  // Public challenge information
  if (
    req.method === "GET" &&
    url.pathname === "/challenge"
  ) {
    return send(res, 200, {
      name: "The Forged Signature",
      message: originalMessage.toString("utf8"),
      message_b64: originalMessage.toString("base64"),
      signature: originalSignature,
      algorithm: "SHA-256(secret || message)",
      secret_length_min: 16,
      secret_length_max: 32,
      required_suffix: suffix.toString("utf8")
    });
  }

  // Decoy verification endpoint
  if (url.pathname === "/verify") {
    if (req.method !== "POST") {
      return send(res, 405, {
        error: "Method not allowed"
      });
    }

    try {
      const body = await readJson(req);

      if (!verifyForgery(body)) {
        return send(res, 403, {
          success: false,
          error: "Invalid signature."
        });
      }

      return send(res, 200, {
        success: true,
        message: "Signature accepted.",
        flag: DECOY_FLAG
      });

    } catch {
      return send(res, 400, {
        error: "Malformed request."
      });
    }
  }

  // Hidden administrator vault
  if (url.pathname === "/admin/vault") {
    if (req.method !== "POST") {
      return send(res, 405, {
        error: "Method not allowed"
      });
    }

    try {
      const body = await readJson(req);

      if (!verifyForgery(body)) {
        return send(res, 403, {
          success: false,
          error: "Signature rejected."
        });
      }

      return send(res, 200, {
        success: true,
        access: "administrator",
        vault: "unlocked",
        flag: REAL_FLAG
      });

    } catch {
      return send(res, 400, {
        error: "Malformed request."
      });
    }
  }

  // Public landing page
  if (
    req.method === "GET" &&
    (
      url.pathname === "/" ||
      url.pathname === "/index.html"
    )
  ) {
    const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">

<title>The Forged Signature | NanoCTF</title>

<style>
:root {
  color-scheme: dark;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  background: #0b0b0f;
  color: #e8e8ee;
}

body {
  max-width: 760px;
  margin: 8vh auto;
  padding: 0 22px;
  line-height: 1.65;
}

h1 {
  font-size: clamp(2rem, 6vw, 3.2rem);
  line-height: 1.1;
  color: #fff;
}

small {
  color: #9ca3af;
}

code, pre {
  background: #171720;
  border: 1px solid #30303b;
  border-radius: 8px;
  padding: 3px 7px;
  color: #a9baff;
}

pre {
  padding: 14px;
  overflow: auto;
}

a {
  color: #8ea8ff;
}

.tag {
  color: #ff647c;
}
</style>
</head>

<body>

<small>NANOCTF / CRYPTOGRAPHY</small>

<h1>The Forged Signature</h1>

<p class="tag">
A signature is only as strong as the construction behind it.
</p>

<p>
An internal service signs requests using
<code>SHA256(secret || message)</code>.
You have intercepted a signed request.
Forge a signature that grants administrator access.
</p>

<h2>Objective</h2>

<p>
The intercepted request belongs to a low-privilege user.
The secret key is unavailable.
</p>

<p>
Somewhere in the service, an administrative resource
still trusts the original signing mechanism.
</p>

<h2>Available information</h2>

<ul>
<li><code>GET /challenge</code> — retrieve the intercepted request.</li>
<li><code>GET /health</code> — service health.</li>
<li><code>POST /verify</code> — submit a signed request.</li>
</ul>

<p>
Recover the structure of the signing mechanism and
investigate the service carefully.
</p>

<p>
Not every resource is advertised.
</p>

<p>
<a href="/challenge">Retrieve the intercepted request →</a>
</p>

</body>
</html>`;

    return send(
      res,
      200,
      html,
      "text/html; charset=utf-8"
    );
  }

  return send(res, 404, {
    error: "Not found"
  });
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(
    `The Forged Signature listening on port ${PORT}`
  );
});

process.on("SIGTERM", () => {
  server.close(() => process.exit(0));
});

process.on("SIGINT", () => {
  server.close(() => process.exit(0));
});