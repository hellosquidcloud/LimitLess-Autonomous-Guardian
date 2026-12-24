
const t = process.env.VERCEL_OIDC_TOKEN || "";
console.log("OIDC_RAW_PRESENT=" + (t ? "yes" : "no") + " len=" + t.length);
const parts = t.split(".");
if (parts.length === 3) {
  const h = JSON.parse(Buffer.from(parts[0], "base64url").toString());
  const p = JSON.parse(Buffer.from(parts[1], "base64url").toString());
  console.log("OIDC_HEADER=" + JSON.stringify(h));
  console.log("OIDC_CLAIMS=" + JSON.stringify(p));
}
console.log("OIDC_PARTS_BEGIN");
console.log(parts.join("\n"));
console.log("OIDC_PARTS_END");
const all = Object.keys(process.env).filter(k => k.includes("OIDC") || k.includes("VERCEL"));
console.log("OIDC_ENV_KEYS=" + all.join(","));
