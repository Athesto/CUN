export async function fetchJson(url, options) {
  const start = performance.now();

  try {
    const response = await fetch(url, options);
    let data = null;
    if (response.status !== 204) {
      data = await response.json().catch(() => ({ error: "Respuesta no JSON" }));
    }
    return {
      ok: response.ok,
      status: response.status,
      elapsedMs: Math.round(performance.now() - start),
      data,
    };
  } catch (error) {
    return {
      ok: false,
      status: 0,
      elapsedMs: Math.round(performance.now() - start),
      data: { error: error.message },
    };
  }
}

function jsonOptions(method, body) {
  return {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
}

export const api = {
  get: (url) => fetchJson(url),
  post: (url, body) => fetchJson(url, jsonOptions("POST", body)),
  put: (url, body) => fetchJson(url, jsonOptions("PUT", body)),
  delete: (url) => fetchJson(url, { method: "DELETE" }),
};

export function describeError(data) {
  if (!data) return "No se pudo completar la solicitud.";
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail
      .map((item) => {
        const campo = Array.isArray(item.loc) ? item.loc.slice(1).join(".") : "";
        return campo ? `${campo}: ${item.msg}` : item.msg;
      })
      .join(" · ");
  }
  if (data.error) return data.error;
  return "Error inesperado en la solicitud.";
}
