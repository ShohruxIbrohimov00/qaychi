// lib/api.ts

// Brauzerda DOIM nisbiy yo'l: "/api/..." (prod'da nginx, dev'da next rewrites backendga yo'naltiradi).
// ⚠️ NEXT_PUBLIC_API_URL build paytida kodga qotib qoladi; u "127.0.0.1" bo'lsa, boshqa
// kompyuterlardagi brauzer o'zidan qidirib xato beradi. Shuning uchun u faqat SSR uchun ishlatiladi.
const BASE_URL =
  typeof window !== "undefined" ? "" : process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

const REQUEST_TIMEOUT_MS = 30_000;

class ApiClient {
  baseURL = BASE_URL;

  getToken(): string | null {
    if (typeof window === "undefined") return null;

    try {
      const sessionStr = localStorage.getItem("uat_session");
      if (sessionStr) {
        const parsed = JSON.parse(sessionStr);
        if (parsed?.access_token) return parsed.access_token;
      }
    } catch {}

    const directToken =
      localStorage.getItem("auth_token") ||
      localStorage.getItem("access_token") ||
      localStorage.getItem("token");

    if (directToken && directToken !== "undefined" && directToken !== "null") {
      return directToken;
    }

    return null;
  }

  clearToken() {
    if (typeof window !== "undefined") {
      localStorage.removeItem("uat_session");
      localStorage.removeItem("auth_token");
      localStorage.removeItem("access_token");
      localStorage.removeItem("token");
      localStorage.removeItem("user");
    }
  }

  setToken(token: string) {
    if (typeof window !== "undefined") {
      // Token faqat "uat_session" ichida saqlanadi (eski kalitlar faqat o'qish uchun qoldirilgan)
      try {
        const parsed = JSON.parse(localStorage.getItem("uat_session") || "{}");
        localStorage.setItem("uat_session", JSON.stringify({ ...parsed, access_token: token }));
      } catch {
        localStorage.setItem("uat_session", JSON.stringify({ access_token: token }));
      }
    }
  }

  async request<T>(
    method: string,
    path: string,
    body?: any,
    isFormData = false,
    timeoutMs: number = REQUEST_TIMEOUT_MS
  ): Promise<T> {
    const token = this.getToken();

    const headers: Record<string, string> = {};
    if (!isFormData) {
      headers["Content-Type"] = "application/json";
    }
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    // Tarmoq yoki server osilib qolsa, sahifa abadiy "yuklanmoqda"da qolmasligi uchun timeout
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);

    const opts: RequestInit = { method, headers, signal: controller.signal };
    if (body) {
      opts.body = isFormData ? body : JSON.stringify(body);
    }

    try {
      const res = await fetch(`${this.baseURL}${path}`, opts);

      if (res.status === 204) return undefined as T;

      const isAuthRoute = path.includes("/auth/login");
      // trailingSlash: true bo'lsa pathname "/login/" bo'ladi
      const isAlreadyOnLoginPage =
        typeof window !== "undefined" &&
        window.location.pathname.startsWith("/login");

      if ((res.status === 401 && !isAuthRoute) || (res.status === 403 && !token)) {
        this.clearToken();
        if (typeof window !== "undefined" && !isAlreadyOnLoginPage) {
          window.location.href = "/login/";
        }
        throw new Error("Sessiya tugagan yoki ruxsat yo'q. Qaytadan tizimga kiring.");
      }

      if (!res.ok) {
        let msg = `Xato ${res.status}`;
        try {
          const err = await res.json();
          const d = err.detail ?? err.message;
          if (typeof d === "string") {
            msg = d;
          } else if (Array.isArray(d)) {
            msg = d.map((x: any) => x?.msg || JSON.stringify(x)).join("; ");
          } else if (d) {
            msg = JSON.stringify(d);
          }
        } catch {}
        throw new Error(msg);
      }

      const contentType = res.headers.get("content-type") || "";
      if (contentType.includes("application/json")) {
        return (await res.json()) as T;
      }
      return (await res.text()) as unknown as T;
    } catch (error: any) {
      if (error?.name === "AbortError") {
        throw new Error("Server javob bermadi (vaqt tugadi). Birozdan keyin qayta urinib ko'ring.");
      }
      if (error?.message === "Failed to fetch") {
        throw new Error("Backend serverga ulanib bo'lmadi. Server yoki tarmoqni tekshiring.");
      }
      throw error;
    } finally {
      clearTimeout(timer);
    }
  }

  get<T>(path: string) {
    return this.request<T>("GET", path);
  }
  post<T>(path: string, body?: any) {
    return this.request<T>("POST", path, body);
  }
  put<T>(path: string, body?: any) {
    return this.request<T>("PUT", path, body);
  }
  patch<T>(path: string, body?: any) {
    return this.request<T>("PATCH", path, body);
  }
  delete<T>(path: string) {
    return this.request<T>("DELETE", path);
  }
  /** timeoutMs — uzoq davom etadigan so'rovlar uchun (masalan AI tahlili, ~4 daqiqa) */
  postMultipart<T>(path: string, formData: FormData, timeoutMs?: number) {
    return this.request<T>("POST", path, formData, true, timeoutMs ?? REQUEST_TIMEOUT_MS);
  }
}

export const api = new ApiClient();
export default api;