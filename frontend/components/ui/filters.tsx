"use client"

import * as React from "react"
import { ListFilterIcon, XIcon } from "lucide-react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"
import { cn } from "@/lib/utils"

/* ═══════════════ TYPES ═══════════════ */
export interface FilterOption {
  value: string
  label: string
  icon?: React.ReactNode
  count?: number
}

export interface FilterGroup {
  key: string
  label: string
  icon?: React.ReactNode
  multiple?: boolean // false = faqat bittasi tanlanadi
  options: FilterOption[]
}

interface FiltersProps {
  groups: FilterGroup[]
  values: Record<string, string[]>
  onChange: (next: Record<string, string[]>) => void
  className?: string
}

/* ═══════════════ COMPONENT ═══════════════ */
export function Filters({ groups, values, onChange, className }: FiltersProps) {
  const [open, setOpen] = React.useState(false)

  const toggle = (group: FilterGroup, value: string) => {
    const current = values[group.key] ?? []
    let next: string[]
    if (group.multiple === false) {
      next = current.includes(value) ? [] : [value]
    } else {
      next = current.includes(value)
        ? current.filter(v => v !== value)
        : [...current, value]
    }
    onChange({ ...values, [group.key]: next })
  }

  const clearAll = () => {
    onChange(Object.fromEntries(groups.map(g => [g.key, []])))
  }

  const activeEntries = groups.flatMap(g =>
    (values[g.key] ?? []).map(v => ({
      group: g,
      option: g.options.find(o => o.value === v),
    }))
  )
  const totalActive = activeEntries.length

  return (
    <div className={cn("flex items-center gap-2 flex-wrap", className)}>
      {/* Trigger tugma */}
      <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger asChild>
          <Button
            variant="outline"
            size="sm"
            className={cn(
              "h-8 gap-1.5 text-[11px] font-semibold",
              totalActive > 0 && "border-indigo-400 bg-indigo-50/60 text-indigo-700"
            )}
          >
            <ListFilterIcon className="size-3.5" />
            Filtr
            {totalActive > 0 && (
              <Badge className="bg-indigo-600 text-white text-[9px] px-1.5 py-0">
                {totalActive}
              </Badge>
            )}
          </Button>
        </PopoverTrigger>

        <PopoverContent align="start" className="w-80 p-3 space-y-3">
          {groups.map(group => (
            <div key={group.key}>
              <div className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500 mb-1.5">
                {group.icon}
                {group.label}
              </div>
              <div className="flex flex-wrap gap-1.5">
                {group.options.map(opt => {
                  const active = (values[group.key] ?? []).includes(opt.value)
                  return (
                    <button
                      key={opt.value}
                      onClick={() => toggle(group, opt.value)}
                      className={cn(
                        "px-2 py-1 rounded-md text-[11px] font-medium border flex items-center gap-1.5 transition-all",
                        active
                          ? "bg-indigo-600 border-indigo-600 text-white shadow-sm"
                          : "bg-white border-slate-200 text-slate-600 hover:border-indigo-300"
                      )}
                    >
                      {opt.icon}
                      {opt.label}
                      {typeof opt.count === "number" && (
                        <span className={cn("px-1 rounded text-[9px]", active ? "bg-white/20" : "bg-slate-100")}>
                          {opt.count}
                        </span>
                      )}
                    </button>
                  )
                })}
              </div>
            </div>
          ))}

          {totalActive > 0 && (
            <div className="pt-2 border-t border-slate-100 flex justify-end">
              <Button
                variant="ghost"
                size="sm"
                onClick={clearAll}
                className="h-7 px-2 text-[11px] text-slate-500 hover:text-red-600"
              >
                <XIcon className="size-3 mr-1" /> Tozalash
              </Button>
            </div>
          )}
        </PopoverContent>
      </Popover>

      {/* Aktiv filtrlar — chip ko'rinishida */}
      {activeEntries.map(({ group, option }) =>
        option ? (
          <Badge
            key={group.key + option.value}
            className="gap-1 pl-2 pr-1 py-1 text-[10px] font-medium bg-indigo-50 text-indigo-700 border border-indigo-200 hover:bg-indigo-100"
          >
            {option.label}
            <button
              onClick={() => toggle(group, option.value)}
              className="rounded-full p-0.5 hover:bg-indigo-200 transition-colors"
            >
              <XIcon className="size-3" />
            </button>
          </Badge>
        ) : null
      )}
    </div>
  )
}