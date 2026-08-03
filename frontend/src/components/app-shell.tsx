"use client"

import {
  BarChart3,
  BookOpenCheck,
  GraduationCap,
  Home,
  Menu,
  Scale,
} from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import type { ReactNode } from "react"

import { ThemeToggle } from "@/components/theme-toggle"
import { Button } from "@/components/ui/button"
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet"
import { cn } from "@/lib/utils"

const navigation = [
  { href: "/", label: "Trang chủ", icon: Home },
  { href: "/recommendation", label: "Tư vấn", icon: BookOpenCheck },
  { href: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { href: "/admin", label: "Quản trị luật", icon: Scale },
]

function NavigationLinks({ pathname }: { pathname: string }) {
  return navigation.map((item) => {
    const Icon = item.icon
    const active = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href)
    return (
      <Button
        className={cn(
          "h-11 justify-start gap-2.5 px-3 text-base lg:text-sm",
          active && "bg-primary/10 text-primary hover:bg-primary/15",
        )}
        key={item.href}
        render={<Link href={item.href} />}
        variant="ghost"
      >
        <Icon aria-hidden="true" />
        {item.label}
      </Button>
    )
  })
}

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname()

  return (
    <div className="min-h-dvh bg-background text-foreground">
      <a
        className="sr-only z-50 rounded-lg bg-primary px-4 py-3 text-primary-foreground focus:not-sr-only focus:fixed focus:left-4 focus:top-4"
        href="#main-content"
      >
        Chuyển tới nội dung chính
      </a>
      <header className="sticky top-0 z-40 border-b border-border/80 bg-background/90 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4 sm:px-6 lg:px-8">
          <Link className="flex min-w-0 items-center gap-3" href="/">
            <span className="grid size-10 shrink-0 place-items-center rounded-xl bg-primary text-primary-foreground shadow-sm">
              <GraduationCap aria-hidden="true" className="size-5" />
            </span>
            <span className="min-w-0">
              <span className="block truncate font-heading text-lg font-bold leading-none">
                Chọn ngành thông minh
              </span>
              <span className="mt-1 hidden text-xs text-muted-foreground sm:block">
                AI và hệ chuyên gia
              </span>
            </span>
          </Link>

          <nav aria-label="Điều hướng chính" className="ml-auto hidden items-center gap-1 lg:flex">
            <NavigationLinks pathname={pathname} />
          </nav>

          <div className="ml-auto flex items-center gap-1 lg:ml-2">
            <ThemeToggle />
            <Sheet>
              <SheetTrigger
                aria-label="Mở menu"
                className="inline-flex size-11 cursor-pointer items-center justify-center rounded-lg hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring lg:hidden"
              >
                <Menu aria-hidden="true" />
              </SheetTrigger>
              <SheetContent side="right">
                <SheetHeader>
                  <SheetTitle>Điều hướng</SheetTitle>
                  <SheetDescription>Chọn chức năng cần sử dụng.</SheetDescription>
                </SheetHeader>
                <nav aria-label="Điều hướng di động" className="grid gap-2 px-4">
                  <NavigationLinks pathname={pathname} />
                </nav>
              </SheetContent>
            </Sheet>
          </div>
        </div>
      </header>

      <main id="main-content" className="mx-auto w-full max-w-7xl px-4 py-8 sm:px-6 lg:px-8 lg:py-12">
        {children}
      </main>

      <footer className="border-t border-border/80 py-8">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-4 text-sm text-muted-foreground sm:px-6 md:flex-row md:items-center md:justify-between lg:px-8">
          <p>Hệ thống hỗ trợ quyết định, không thay thế tư vấn học thuật.</p>
          <p>Random Forest · Hệ chuyên gia · Supabase</p>
        </div>
      </footer>
    </div>
  )
}
