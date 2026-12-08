/** Verify registry ECDSA signatures over the exact npm lockfile integrity values. */
import { createHash, createPublicKey, verify } from "node:crypto";
import { readFile } from "node:fs/promises";

const registry = "https://registry.npmjs.org";
const lock = JSON.parse(await readFile("package-lock.json", "utf8"));
const policy = JSON.parse(await readFile(".github/dependency-policy.json", "utf8"));

async function registryJson(path) {
  const response = await fetch(registry + path, {
    redirect: "error",
    signal: AbortSignal.timeout(20_000),
  });
  if (!response.ok) {
    throw new Error("npm registry returned HTTP " + response.status + " for " + path);
  }
  return response.json();
}

const allowedKeys = policy.npm_registry_keys;
const { keys } = await registryJson("/-/npm/v1/keys");
const registryKeys = new Map();
for (const candidate of keys) {
  const der = Buffer.from(candidate.key, "base64");
  const fingerprint = "SHA256:" + createHash("sha256").update(der).digest("base64").replace(/=+$/, "");
  if (allowedKeys[candidate.keyid] === fingerprint) {
    registryKeys.set(candidate.keyid, {
      key: createPublicKey({ key: der, type: "spki", format: "der" }),
      expires: candidate.expires === null ? Infinity : Date.parse(candidate.expires),
    });
  }
}

for (const [path, entry] of Object.entries(lock.packages)) {
  if (!path) {
    continue;
  }
  const name = path.split("node_modules/").at(-1);
  const release = name + "@" + entry.version;
  const metadata = await registryJson("/" + encodeURIComponent(name));
  const version = metadata.versions[entry.version];
  const published = Date.parse(metadata.time[entry.version]);
  if (!version || version.name !== name || version.version !== entry.version ||
      version.dist.tarball !== entry.resolved || version.dist.integrity !== entry.integrity ||
      !Number.isFinite(published)) {
    throw new Error("npm metadata differs from the reviewed lock for " + release);
  }
  const verified = (version.dist.signatures ?? []).some(({ keyid, sig }) => {
    const candidate = registryKeys.get(keyid);
    return candidate && published < candidate.expires &&
      verify("sha256", Buffer.from(release + ":" + entry.integrity), candidate.key, Buffer.from(sig, "base64"));
  });
  if (!verified) {
    throw new Error("No valid npm registry signature for " + release);
  }
  console.log(release + ": registry signature validated");
}
