"use client"

import {
  Eye,
  EyeOff,
  FilePenLine,
  LoaderCircle,
  LogOut,
  Plus,
  Search,
  ShieldCheck,
  Trash2,
} from "lucide-react"
import { useCallback, useEffect, useMemo, useState } from "react"
import { toast } from "sonner"

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import { Textarea } from "@/components/ui/textarea"
import {
  createRule,
  deleteRule,
  getRules,
  updateRule,
} from "@/lib/api"
import { fallbackConfig } from "@/lib/fallback-config"
import type { ExpertRule } from "@/lib/types"
import { formatNumber, formatPercent } from "@/lib/utils"

type RuleDraft = {
  name: string
  description: string
  target_major: string
  action_type: "boost" | "exclude"
  weight: string
  logic: "AND" | "OR"
  rule_family: string
  priority: string
  conditions: string
}

const emptyDraft: RuleDraft = {
  name: "",
  description: "",
  target_major: fallbackConfig.majors[0].key,
  action_type: "boost",
  weight: "0.1",
  logic: "AND",
  rule_family: "",
  priority: "0",
  conditions: JSON.stringify(
    [{ course: fallbackConfig.courses[0].key, operator: ">=", value: 70 }],
    null,
    2,
  ),
}

function draftFromRule(rule: ExpertRule): RuleDraft {
  return {
    name: rule.name,
    description: rule.description,
    target_major: rule.target_major,
    action_type: rule.action_type,
    weight: String(rule.weight),
    logic: rule.logic,
    rule_family: rule.rule_family || "",
    priority: String(rule.priority || 0),
    conditions: JSON.stringify(rule.conditions, null, 2),
  }
}

export function RulesManager() {
  const [password, setPassword] = useState("")
  const [authenticated, setAuthenticated] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [rules, setRules] = useState<ExpertRule[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [query, setQuery] = useState("")
  const [editorOpen, setEditorOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<ExpertRule | null>(null)
  const [draft, setDraft] = useState<RuleDraft>(emptyDraft)
  const [saving, setSaving] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<ExpertRule | null>(null)

  const authenticate = useCallback(async (candidate: string) => {
    if (!candidate) return
    setLoading(true)
    setError("")
    try {
      const data = await getRules(candidate)
      setRules(data)
      setPassword(candidate)
      setAuthenticated(true)
      sessionStorage.setItem("kbs-admin-password", candidate)
    } catch (requestError) {
      setAuthenticated(false)
      sessionStorage.removeItem("kbs-admin-password")
      setError(requestError instanceof Error ? requestError.message : "Không thể xác thực.")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    const timer = window.setTimeout(() => {
      const saved = sessionStorage.getItem("kbs-admin-password")
      if (saved) void authenticate(saved)
    }, 0)
    return () => window.clearTimeout(timer)
  }, [authenticate])

  const filteredRules = useMemo(() => {
    const normalized = query.trim().toLocaleLowerCase("vi")
    if (!normalized) return rules
    return rules.filter((rule) =>
      [rule.name, rule.description, rule.target_major, rule.rule_family]
        .join(" ")
        .toLocaleLowerCase("vi")
        .includes(normalized),
    )
  }, [query, rules])

  function signOut() {
    sessionStorage.removeItem("kbs-admin-password")
    setAuthenticated(false)
    setPassword("")
    setRules([])
  }

  async function reloadRules() {
    const data = await getRules(password)
    setRules(data)
  }

  async function toggle(rule: ExpertRule, active: boolean) {
    try {
      const updated = await updateRule(password, rule.id, { active })
      setRules((current) => current.map((item) => (item.id === rule.id ? updated : item)))
      toast.success(active ? "Đã bật luật." : "Đã tắt luật.")
    } catch (requestError) {
      toast.error(requestError instanceof Error ? requestError.message : "Không thể cập nhật luật.")
    }
  }

  function openCreate() {
    setEditingRule(null)
    setDraft(emptyDraft)
    setEditorOpen(true)
  }

  function openEdit(rule: ExpertRule) {
    setEditingRule(rule)
    setDraft(draftFromRule(rule))
    setEditorOpen(true)
  }

  async function saveDraft() {
    setSaving(true)
    try {
      const conditions = JSON.parse(draft.conditions) as Array<Record<string, unknown>>
      if (!Array.isArray(conditions) || !conditions.length) {
        throw new Error("Điều kiện phải là một mảng JSON không rỗng.")
      }
      const payload = {
        name: draft.name.trim(),
        description: draft.description.trim(),
        target_major: draft.target_major,
        action_type: draft.action_type,
        weight: draft.action_type === "exclude" ? 0 : Number(draft.weight),
        logic: draft.logic,
        rule_family: draft.rule_family.trim(),
        priority: Number(draft.priority),
        conditions,
      }
      if (editingRule) {
        await updateRule(password, editingRule.id, payload)
        toast.success("Đã cập nhật luật. Luật được tắt để kiểm định lại.")
      } else {
        await createRule(password, payload)
        toast.success("Đã tạo luật ở trạng thái tắt.")
      }
      await reloadRules()
      setEditorOpen(false)
    } catch (requestError) {
      toast.error(requestError instanceof Error ? requestError.message : "Dữ liệu luật không hợp lệ.")
    } finally {
      setSaving(false)
    }
  }

  async function confirmDelete() {
    if (!deleteTarget) return
    try {
      await deleteRule(password, deleteTarget.id)
      setRules((current) => current.filter((item) => item.id !== deleteTarget.id))
      toast.success(`Đã xóa luật #${deleteTarget.id}.`)
      setDeleteTarget(null)
    } catch (requestError) {
      toast.error(requestError instanceof Error ? requestError.message : "Không thể xóa luật.")
    }
  }

  if (!authenticated) {
    return (
      <div className="mx-auto max-w-md">
        <Card className="border-primary/25 shadow-xl shadow-primary/10">
          <CardHeader className="text-center">
            <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-primary/10 text-primary"><ShieldCheck aria-hidden="true" /></span>
            <CardTitle className="mt-3 font-heading text-3xl">Đăng nhập</CardTitle>
          </CardHeader>
          <CardContent className="space-y-5">
            {error && <Alert variant="destructive"><AlertTitle>Đăng nhập thất bại</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
            <div className="space-y-2">
              <Label htmlFor="admin-password">Mật khẩu quản trị</Label>
              <div className="relative">
                <Input
                  autoComplete="current-password"
                  className="h-12 pr-12"
                  id="admin-password"
                  onChange={(event) => setPassword(event.target.value)}
                  onKeyDown={(event) => event.key === "Enter" && void authenticate(password)}
                  type={showPassword ? "text" : "password"}
                  value={password}
                />
                <Button
                  aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                  className="absolute right-1 top-0.5 size-11"
                  onClick={() => setShowPassword((value) => !value)}
                  size="icon"
                  type="button"
                  variant="ghost"
                >
                  {showPassword ? <EyeOff /> : <Eye />}
                </Button>
              </div>
            </div>
            <Button className="h-12 w-full cursor-pointer text-base" disabled={loading || !password} onClick={() => void authenticate(password)}>
              {loading ? <><LoaderCircle className="animate-spin" />Đang xác thực</> : "Đăng nhập"}
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div className="relative w-full md:max-w-md">
          <Search aria-hidden="true" className="absolute left-3 top-3.5 size-4 text-muted-foreground" />
          <Input className="h-11 pl-10" onChange={(event) => setQuery(event.target.value)} placeholder="Tìm theo tên, ngành hoặc nhóm luật" value={query} />
        </div>
        <div className="flex flex-col gap-2 sm:flex-row">
          <Button className="h-11 cursor-pointer" onClick={openCreate}><Plus />Thêm luật</Button>
          <Button className="h-11 cursor-pointer" onClick={signOut} variant="outline"><LogOut />Đăng xuất</Button>
        </div>
      </div>

      <div className="flex flex-wrap gap-3 text-sm">
        <Badge variant="secondary">{rules.length} luật</Badge>
        <Badge variant="outline">{rules.filter((rule) => rule.active).length} đang bật</Badge>
        <Badge variant="outline">{rules.filter((rule) => rule.quality_passed).length} đạt chuẩn</Badge>
      </div>

      <div className="grid gap-4">
        {filteredRules.map((rule) => {
          const target = fallbackConfig.majors.find((major) => major.key === rule.target_major)?.label || rule.target_major
          return (
            <Card className="border-border/80" key={rule.id}>
              <CardContent className="p-5 sm:p-6">
                <div className="flex flex-col gap-5 lg:flex-row lg:items-start lg:justify-between">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge variant="outline">#{rule.id}</Badge>
                      <Badge variant={rule.quality_passed ? "secondary" : "outline"}>{rule.quality_passed ? "Đạt chuẩn" : "Chờ kiểm định"}</Badge>
                      <Badge variant={rule.action_type === "exclude" ? "destructive" : "default"}>{rule.action_type === "exclude" ? "Loại trừ" : `Boost ${formatPercent(rule.weight, 0)}`}</Badge>
                    </div>
                    <h2 className="mt-3 font-heading text-2xl font-bold">{rule.name}</h2>
                    <p className="mt-1 leading-relaxed text-muted-foreground">{rule.description || "Không có mô tả."}</p>
                    <p className="mt-3 text-sm"><span className="text-muted-foreground">Chuyên ngành:</span> <strong>{target}</strong></p>
                    <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                      <Metric label="Validation support" value={rule.validation_support ?? "—"} />
                      <Metric label="Validation precision" value={rule.validation_precision == null ? "—" : formatPercent(rule.validation_precision)} />
                      <Metric label="Validation lift" value={rule.validation_lift == null ? "—" : formatNumber(rule.validation_lift, 2)} />
                      <Metric label="Precision gap" value={rule.precision_gap == null ? "—" : formatPercent(rule.precision_gap)} />
                    </div>
                    <details className="mt-4 rounded-xl border bg-muted/25 p-4">
                      <summary className="cursor-pointer font-medium">Điều kiện ({rule.logic})</summary>
                      <ul className="mt-3 space-y-2 text-sm text-muted-foreground">
                        {rule.conditions.map((condition, index) => <li key={`${condition.course}-${index}`}>{condition.course} {condition.operator} {condition.value}</li>)}
                      </ul>
                    </details>
                  </div>

                  <div className="flex shrink-0 flex-wrap items-center gap-2 lg:flex-col lg:items-stretch">
                    <div className="flex min-h-11 items-center gap-3 rounded-xl border px-3">
                      <Switch
                        aria-label={`${rule.active ? "Tắt" : "Bật"} luật ${rule.name}`}
                        checked={rule.active}
                        disabled={!rule.active && !rule.quality_passed}
                        onCheckedChange={(checked) => void toggle(rule, checked)}
                      />
                      <span className="text-sm font-medium">{rule.active ? "Đang bật" : "Đang tắt"}</span>
                    </div>
                    <Button className="h-11 cursor-pointer" onClick={() => openEdit(rule)} variant="outline"><FilePenLine />Chỉnh sửa</Button>
                    <Button className="h-11 cursor-pointer" onClick={() => setDeleteTarget(rule)} variant="destructive"><Trash2 />Xóa</Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          )
        })}
        {!filteredRules.length && <Card><CardContent className="p-10 text-center text-muted-foreground">Không tìm thấy luật phù hợp.</CardContent></Card>}
      </div>

      <Dialog onOpenChange={setEditorOpen} open={editorOpen}>
        <DialogContent className="max-h-[90dvh] overflow-y-auto sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle className="font-heading text-2xl">{editingRule ? `Chỉnh sửa luật #${editingRule.id}` : "Thêm luật mới"}</DialogTitle>
            <DialogDescription>Luật mới hoặc luật bị thay đổi luôn ở trạng thái tắt cho tới khi được kiểm định lại.</DialogDescription>
          </DialogHeader>
          <div className="grid gap-5 py-2">
            <Field label="Tên luật" id="rule-name"><Input id="rule-name" onChange={(event) => setDraft({ ...draft, name: event.target.value })} value={draft.name} /></Field>
            <Field label="Mô tả" id="rule-description"><Textarea id="rule-description" onChange={(event) => setDraft({ ...draft, description: event.target.value })} value={draft.description} /></Field>
            <div className="grid gap-5 sm:grid-cols-2">
              <Field label="Chuyên ngành đích" id="target-major">
                <Select onValueChange={(value) => setDraft({ ...draft, target_major: value as string })} value={draft.target_major}>
                  <SelectTrigger className="h-11 w-full" id="target-major"><SelectValue /></SelectTrigger>
                  <SelectContent>{fallbackConfig.majors.map((major) => <SelectItem key={major.key} value={major.key}>{major.label}</SelectItem>)}</SelectContent>
                </Select>
              </Field>
              <Field label="Hành động" id="action-type">
                <Select onValueChange={(value) => setDraft({ ...draft, action_type: value as "boost" | "exclude" })} value={draft.action_type}>
                  <SelectTrigger className="h-11 w-full" id="action-type"><SelectValue /></SelectTrigger>
                  <SelectContent><SelectItem value="boost">Cộng trọng số</SelectItem><SelectItem value="exclude">Loại trừ</SelectItem></SelectContent>
                </Select>
              </Field>
              <Field label="Logic" id="rule-logic">
                <Select onValueChange={(value) => setDraft({ ...draft, logic: value as "AND" | "OR" })} value={draft.logic}>
                  <SelectTrigger className="h-11 w-full" id="rule-logic"><SelectValue /></SelectTrigger>
                  <SelectContent><SelectItem value="AND">AND</SelectItem><SelectItem value="OR">OR</SelectItem></SelectContent>
                </Select>
              </Field>
              <Field label="Trọng số (0–1)" id="rule-weight"><Input disabled={draft.action_type === "exclude"} id="rule-weight" max="1" min="0" onChange={(event) => setDraft({ ...draft, weight: event.target.value })} step="0.01" type="number" value={draft.action_type === "exclude" ? "0" : draft.weight} /></Field>
              <Field label="Nhóm luật" id="rule-family"><Input id="rule-family" onChange={(event) => setDraft({ ...draft, rule_family: event.target.value })} value={draft.rule_family} /></Field>
              <Field label="Độ ưu tiên" id="rule-priority"><Input id="rule-priority" min="0" onChange={(event) => setDraft({ ...draft, priority: event.target.value })} step="1" type="number" value={draft.priority} /></Field>
            </div>
            <Field label="Điều kiện JSON" id="rule-conditions">
              <Textarea className="min-h-48 font-mono text-sm" id="rule-conditions" onChange={(event) => setDraft({ ...draft, conditions: event.target.value })} spellCheck={false} value={draft.conditions} />
              <p className="text-xs text-muted-foreground">Mỗi phần tử cần course, operator và value. Điểm nằm trong khoảng 0–100.</p>
            </Field>
          </div>
          <DialogFooter>
            <DialogClose render={<Button variant="outline" />}>Hủy</DialogClose>
            <Button disabled={saving || !draft.name.trim()} onClick={() => void saveDraft()}>{saving && <LoaderCircle className="animate-spin" />}{editingRule ? "Lưu thay đổi" : "Tạo luật"}</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog onOpenChange={(open) => !open && setDeleteTarget(null)} open={Boolean(deleteTarget)}>
        <DialogContent>
          <DialogHeader><DialogTitle>Xóa luật #{deleteTarget?.id}</DialogTitle><DialogDescription>Thao tác này xóa vĩnh viễn luật “{deleteTarget?.name}”. Bạn không thể hoàn tác.</DialogDescription></DialogHeader>
          <DialogFooter><DialogClose render={<Button variant="outline" />}>Hủy</DialogClose><Button onClick={() => void confirmDelete()} variant="destructive">Xóa luật</Button></DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return <div className="rounded-lg bg-muted/45 p-3"><p className="text-xs text-muted-foreground">{label}</p><p className="mt-1 font-semibold tabular-nums">{value}</p></div>
}

function Field({ label, id, children }: { label: string; id: string; children: React.ReactNode }) {
  return <div className="space-y-2"><Label htmlFor={id}>{label}</Label>{children}</div>
}
