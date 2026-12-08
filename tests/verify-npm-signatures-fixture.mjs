// Exercise the real npm registry-signature verifier using synthetic, offline metadata.
import assert from "node:assert/strict";
import { createHash, generateKeyPairSync, sign } from "node:crypto";
import { mkdtemp, mkdir, rm, rmdir, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

const originalDirectory = process.cwd();
const originalFetch = globalThis.fetch;
const fixture = await mkdtemp(join(tmpdir(), "cis-npm-registry-"));
const { privateKey, publicKey } = generateKeyPairSync("ec", { namedCurve: "prime256v1" });
const der = publicKey.export({ type: "spki", format: "der" });
const fingerprint = "SHA256:" + createHash("sha256").update(der).digest("base64").replace(/=+$/, "");
const payload = Buffer.from("synthetic npm tarball payload");
const integrity = "sha512-" + createHash("sha512").update(payload).digest("base64");
const resolved = "https://registry.npmjs.org/fixture/-/fixture-1.0.0.tgz";
const signature = sign("sha256", Buffer.from("fixture@1.0.0:" + integrity), privateKey).toString("base64");
const key = { key: der.toString("base64"), keyid: "fixture", expires: null };
const dist = { integrity, tarball: resolved, signatures: [{ keyid: key.keyid, sig: signature }] };
const verifier = new URL("../scripts/verify-npm-signatures.mjs", import.meta.url);

try {
  process.chdir(fixture);
  await mkdir(".github");
  await writeFile("package-lock.json", JSON.stringify({ packages: { "node_modules/fixture": { version: "1.0.0", integrity, resolved } } }));
  await writeFile(".github/dependency-policy.json", JSON.stringify({ npm_registry_keys: { fixture: fingerprint } }));

  const cases = [
    ["valid", {}, key, null],
    ["wrong origin", { tarball: "https://example.invalid/fixture.tgz" }, key, /metadata differs/],
    ["wrong hash", { integrity: "sha512-incorrect" }, key, /metadata differs/],
    ["wrong signature", { signatures: [{ keyid: key.keyid, sig: "AAAA" }] }, key, /No valid npm registry signature/],
    ["wrong key", {}, { ...key, key: Buffer.from("incorrect").toString("base64") }, /No valid npm registry signature/],
  ];
  for (const [name, overrides, candidate, error] of cases) {
    globalThis.fetch = async (url, options) => {
      assert.equal(options.redirect, "error");
      if (url === "https://registry.npmjs.org/-/npm/v1/keys") {
        return Response.json({ keys: [candidate] });
      }
      assert.equal(url, "https://registry.npmjs.org/fixture");
      return Response.json({ versions: { "1.0.0": { name: "fixture", version: "1.0.0", dist: { ...dist, ...overrides } } },
        time: { "1.0.0": "2025-01-01T00:00:00Z" } });
    };
    verifier.searchParams.set("fixture", name);
    if (error) {
      await assert.rejects(import(verifier.href), error);
    } else {
      await import(verifier.href);
    }
    console.log(`PASS: ${name}`);
  }
} finally {
  globalThis.fetch = originalFetch;
  process.chdir(originalDirectory);
  await rm(join(fixture, "package-lock.json"), { force: true });
  await rm(join(fixture, ".github", "dependency-policy.json"), { force: true });
  await rmdir(join(fixture, ".github"));
  await rmdir(fixture);
}
