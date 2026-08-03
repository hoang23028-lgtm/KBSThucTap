import type {
  DashboardData,
  ExpertRule,
  PublicConfig,
  RecommendationHistoryItem,
  RecommendationResponse,
} from "@/lib/types"

const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(
  /\/$/,
  "",
)

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = "ApiError"
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  })

  if (!response.ok) {
    let message = `Yêu cầu thất bại (${response.status}).`
    try {
      const body = (await response.json()) as { detail?: string }
      if (body.detail) message = body.detail
    } catch {
      // Giữ thông báo an toàn khi backend không trả JSON.
    }
    throw new ApiError(message, response.status)
  }

  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export function getPublicConfig() {
  return request<PublicConfig>("/api/config", { cache: "no-store" })
}

export function getDashboard() {
  return request<DashboardData>("/api/dashboard", { cache: "no-store" })
}

export function createRecommendation(payload: {
  scores: Record<string, number>
  student_id: string
  save_history: boolean
}) {
  return request<RecommendationResponse>("/api/recommendations", {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

export function getRecommendationHistory(limit = 10) {
  return request<RecommendationHistoryItem[]>(
    `/api/recommendations/history?limit=${Math.max(1, Math.min(limit, 100))}`,
    { cache: "no-store" },
  )
}

function adminHeaders(password: string) {
  return { "X-Admin-Password": password }
}

export function getRules(password: string) {
  return request<ExpertRule[]>("/api/rules", {
    headers: adminHeaders(password),
    cache: "no-store",
  })
}

export function createRule(password: string, payload: Record<string, unknown>) {
  return request<ExpertRule>("/api/rules", {
    method: "POST",
    headers: adminHeaders(password),
    body: JSON.stringify(payload),
  })
}

export function updateRule(
  password: string,
  ruleId: number,
  payload: Record<string, unknown>,
) {
  return request<ExpertRule>(`/api/rules/${ruleId}`, {
    method: "PATCH",
    headers: adminHeaders(password),
    body: JSON.stringify(payload),
  })
}

export function deleteRule(password: string, ruleId: number) {
  return request<void>(`/api/rules/${ruleId}`, {
    method: "DELETE",
    headers: adminHeaders(password),
  })
}
