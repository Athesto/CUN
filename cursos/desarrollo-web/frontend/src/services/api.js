export async function fetchJson(url, options = {}) {
  const started = performance.now();
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });
  const elapsedMs = Math.round(performance.now() - started);

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = { raw: await response.text() };
  }

  return {
    ok: response.ok,
    status: response.status,
    elapsedMs,
    data,
  };
}

export function getHealth() {
  return fetchJson("/api/health");
}

export function getHello(name = "CUN") {
  const query = new URLSearchParams({ name: name.trim() || "Mundo" });
  return fetchJson(`/api/hello?${query.toString()}`);
}
