"use client"

import * as React from "react"
import { CalendarIcon } from "lucide-react"
import { format } from "date-fns"

import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { Calendar } from "@/components/ui/calendar"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"

interface DatePickerProps {
  date?: Date
  setDate: (date: Date | undefined) => void
  placeholder?: string
  className?: string
  /** Ixtiyoriy: shu sanadan keyingi kunlarni tanlab bo'lmaydi (masalan, kelajak sanani taqiqlash) */
  maxDate?: Date
}

export function DatePicker({ date, setDate, placeholder = "Sanani tanlang...", className, maxDate }: DatePickerProps) {
  // Sana formatini dd.MM.yyyy qiluvchi funksiya
  const formatDate = (d: Date) => {
    const day = String(d.getDate()).padStart(2, '0')
    const month = String(d.getMonth() + 1).padStart(2, '0')
    const year = d.getFullYear()
    return `${day}.${month}.${year}`
  }

  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button
          variant="outline"
          className={cn(
            "w-full justify-start text-left font-normal h-9",
            !date && "text-muted-foreground",
            className
          )}
        >
          <CalendarIcon className="mr-2 h-4 w-4" />
          {date ? (
            <span className="font-mono text-[12px]">{formatDate(date)}</span>
          ) : (
            <span className="text-[12px]">{placeholder}</span>
          )}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-auto p-0" align="start">
        <Calendar
          mode="single"
          selected={date}
          onSelect={setDate}
          defaultMonth={date}
          disabled={maxDate ? { after: maxDate } : undefined}
          autoFocus
        />
      </PopoverContent>
    </Popover>
  )
}