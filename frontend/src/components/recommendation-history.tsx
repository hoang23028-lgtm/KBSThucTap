"use client"

import { Clock3, History, RefreshCw } from "lucide-react"
import { useCallback, useEffect, useState } from "react"

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { getRecommendationHistory } from "@/lib/api"
import type { RecommendationHistoryItem } from "@/lib/types"
import { formatPercent } from "@/lib/utils"

function formatTimestamp(value: string) {
  const [date = "", time = ""] = value.split(/[ T]/)
  const [year, month, day] = date.split("-")
  if (!year || !month || !day) return value || "—"
  return `${day}/${month}/${year}${time ? ` · ${time.slice(0, 5)}` : ""}`
}

export function RecommendationHistory() {
  const [items, setItems] = useState<RecommendationHistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const loadHistory = useCallback(async () => {
    setLoading(true)
    setError("")
    try {
      setItems(await getRecommendationHistory(10))
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Không thể tải lịch sử gợi ý.",
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    const initialLoad = window.setTimeout(() => void loadHistory(), 0)
    const refresh = () => void loadHistory()
    window.addEventListener("recommendation-history-updated", refresh)
    return () => {
      window.clearTimeout(initialLoad)
      window.removeEventListener("recommendation-history-updated", refresh)
    }
  }, [loadHistory])

  return (
    <section aria-labelledby="history-title" className="mt-12 scroll-mt-24" id="recommendation-history">
      <Card>
        <CardHeader className="border-b bg-primary/5">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="flex items-center gap-2 text-sm font-semibold text-primary">
                <History aria-hidden="true" className="size-4" /> Dữ liệu đã được đồng ý lưu
              </p>
              <CardTitle className="mt-1 font-heading text-3xl" id="history-title">
                Lịch sử gợi ý gần đây
              </CardTitle>
            </div>
            <Button className="h-11 cursor-pointer" disabled={loading} onClick={() => void loadHistory()} variant="outline">
              <RefreshCw aria-hidden="true" className={loading ? "animate-spin" : ""} />
              Làm mới
            </Button>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          {error ? (
            <div className="p-5 sm:p-6">
              <Alert variant="destructive">
                <AlertTitle>Không tải được lịch sử</AlertTitle>
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            </div>
          ) : !loading && !items.length ? (
            <div className="grid min-h-48 place-items-center p-8 text-center text-muted-foreground">
              <div>
                <Clock3 aria-hidden="true" className="mx-auto mb-3 size-8 text-primary" />
                <p>Chưa có lịch sử gợi ý.</p>
                <p className="mt-1 text-sm">Bật “Lưu lịch sử gợi ý” trước khi phân tích để tạo bản ghi.</p>
              </div>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Thời gian</TableHead>
                  <TableHead>Mã sinh viên</TableHead>
                  <TableHead>Gợi ý Top-1</TableHead>
                  <TableHead className="text-right">Điểm xếp hạng</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {items.map((item) => (
                  <TableRow key={item.id}>
                    <TableCell className="text-muted-foreground">{formatTimestamp(item.timestamp)}</TableCell>
                    <TableCell><Badge variant="outline">{item.student_id}</Badge></TableCell>
                    <TableCell className="font-medium">{item.recommended_major_vi}</TableCell>
                    <TableCell className="text-right font-semibold tabular-nums">{formatPercent(item.confidence)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </section>
  )
}
