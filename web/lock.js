const ROUNDS = 600000;
const SALT_SIZE = 16;
const IV_SIZE = 12;

async function makeKey(password, salt) {
  const base = await crypto.subtle.importKey(
    "raw", new TextEncoder().encode(password), "PBKDF2", false, ["deriveKey"],
  );
  return crypto.subtle.deriveKey(
    { name: "PBKDF2", hash: "SHA-256", salt, iterations: ROUNDS },
    base,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"],
  );
}

export async function lock(bytes, name, password) {
  const nameBytes = new TextEncoder().encode(name.slice(0, 60));
  const plain = new Uint8Array(1 + nameBytes.length + bytes.length);
  plain[0] = nameBytes.length;
  plain.set(nameBytes, 1);
  plain.set(bytes, 1 + nameBytes.length);

  const salt = crypto.getRandomValues(new Uint8Array(SALT_SIZE));
  const iv = crypto.getRandomValues(new Uint8Array(IV_SIZE));
  const key = await makeKey(password, salt);
  const secret = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, plain));

  const result = new Uint8Array(SALT_SIZE + IV_SIZE + secret.length);
  result.set(salt);
  result.set(iv, SALT_SIZE);
  result.set(secret, SALT_SIZE + IV_SIZE);
  return result;
}

export async function unlock(bytes, password) {
  const start = SALT_SIZE + IV_SIZE;
  const key = await makeKey(password, bytes.slice(0, SALT_SIZE));
  const plain = new Uint8Array(await crypto.subtle.decrypt(
    { name: "AES-GCM", iv: bytes.slice(SALT_SIZE, start) }, key, bytes.slice(start),
  ));
  const nameEnd = 1 + plain[0];
  return { name: new TextDecoder().decode(plain.slice(1, nameEnd)), bytes: plain.slice(nameEnd) };
}
