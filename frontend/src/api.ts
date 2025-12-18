const API_BASE = (import.meta as any).env?.VITE_API_BASE || "";

function buildUrl(path: string) {
  if (!path.startsWith("/")) path = "/" + path;
  return API_BASE ? `${API_BASE}${path}` : path;
}

async function readError(res: Response): Promise<string> {
  const ct = res.headers.get("content-type") || "";

  if (ct.includes("application/json")) {
    try {
      const j: any = await res.json();
      if (j && typeof j === "object") {
        if ("detail" in j) return String(j.detail);
        return JSON.stringify(j);
      }
    } catch {
      // ignore
    }
  }

  try {
    return await res.text();
  } catch {
    return "";
  }
}

export async function sendMessage(message: string): Promise<string> {
  const res = await fetch(buildUrl("/api/chat"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });

  if (!res.ok) {
    const err = await readError(res);
    throw new Error(err || `Request failed with status ${res.status}`);
  }

  const data = await res.json();
  return data.answer as string;
}
