export type CourseConfig = {
  key: string
  label: string
  min: number
  max: number
  step: number
  default: number
}

export type MajorConfig = {
  key: string
  label: string
}

export type PublicConfig = {
  courses: CourseConfig[]
  majors: MajorConfig[]
  weights: { ai: number; expert: number }
}

export type RankedMajor = {
  rank?: number
  major: string
  major_vi: string
  final_score: number
  ai_score: number
  expert_score: number
}

export type FiredRule = {
  rule_id: number
  name: string
  description: string
  action_type: "boost" | "exclude"
  target_major: string
  weight: number
  validation_precision?: number | null
  validation_support?: number | null
}

export type RecommendationResult = {
  recommended_major: string
  recommended_major_vi: string
  confidence: number
  ranking_margin: number
  evidence_status: "moderate" | "weak"
  evidence_message: string
  top_recommendations: RankedMajor[]
  ranking: RankedMajor[]
  ai_prediction: string
  ai_proba: Record<string, number>
  expert_proba: Record<string, number>
  final_proba: Record<string, number>
  fired_rules: FiredRule[]
  expert_applied: boolean
  explanations: string[]
  top_features: Array<{
    course: string
    course_vi: string
    score: number
    importance: number
  }>
}

export type Comparison = {
  ai_only: string
  expert_only: string | null
  hybrid: string
  ai_proba: Record<string, number>
  expert_proba: Record<string, number>
  hybrid_proba: Record<string, number>
}

export type RecommendationResponse = {
  result: RecommendationResult
  comparison: Comparison
}

export type RecommendationHistoryItem = {
  id: number
  timestamp: string
  student_id: string
  recommended_major: string
  recommended_major_vi: string
  confidence: number
}

export type DashboardData = {
  summary: {
    total_students: number
    total_records: number
    majors: Record<string, number>
    gpa_mean: number
    gpa_std: number
    score_mean_by_course: Record<string, number>
  }
  metrics: Record<string, number | string>
  best_params: Record<string, string | number | boolean>
  metadata: Record<string, string | number | Record<string, number>>
  feature_importance: Array<{
    course: string
    course_vi: string
    importance: number
  }>
  confusion: number[][]
  major_labels: string[]
  major_distribution: Array<{
    major: string
    major_vi: string
    count: number
  }>
  course_averages: Array<{
    course: string
    course_vi: string
    average: number
  }>
}

export type ExpertRule = {
  id: number
  name: string
  description: string
  conditions: Array<{
    course: string
    operator: string
    value: number
  }>
  logic: "AND" | "OR"
  action_type: "boost" | "exclude"
  target_major: string
  weight: number
  active: boolean
  rule_family: string
  validation_support?: number | null
  validation_precision?: number | null
  validation_lift?: number | null
  test_support?: number | null
  test_precision?: number | null
  precision_gap?: number | null
  quality_passed: boolean
  priority: number
}
