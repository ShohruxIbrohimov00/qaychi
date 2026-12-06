"use client";

import { useEditor, EditorContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import Placeholder from "@tiptap/extension-placeholder";
import {
  BoldIcon, ItalicIcon, ListOrderedIcon, ListIcon,
  QuoteIcon, UndoIcon, RedoIcon, Heading2Icon
} from "lucide-react";
import { cn } from "@/lib/utils";

interface RichTextEditorProps {
  value: string;
  onChange: (html: string) => void;
  placeholder?: string;
}

export function RichTextEditor({ value, onChange, placeholder = "Qoidalarni kiriting..." }: RichTextEditorProps) {
  const editor = useEditor({
    extensions: [
      StarterKit,
      Placeholder.configure({
        placeholder,
      }),
    ],
    content: value,
    immediatelyRender: false,
    onUpdate: ({ editor }) => {
      onChange(editor.getHTML());
    },
    editorProps: {
      attributes: {
        class: "prose prose-sm max-w-none focus:outline-none min-h-[160px] p-3 text-xs leading-relaxed text-slate-800",
      },
    },
  });

  if (!editor) return null;

  return (
    <div className="border border-slate-200 rounded-xl overflow-hidden bg-white focus-within:border-rose-500 transition-colors">
      {/* 🛠️ ASBOBLAR PANELI (TOOLBAR) */}
      <div className="flex items-center gap-1 p-1.5 border-b border-slate-100 bg-slate-50 flex-wrap">
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleBold().run()}
          className={cn(
            "p-1.5 rounded-lg text-slate-600 hover:bg-slate-200 hover:text-slate-900 transition-all",
            editor.isActive("bold") && "bg-white text-rose-600 font-bold shadow-sm ring-1 ring-slate-200"
          )}
          title="Qalin (Bold)"
        >
          <BoldIcon className="size-3.5" />
        </button>

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleItalic().run()}
          className={cn(
            "p-1.5 rounded-lg text-slate-600 hover:bg-slate-200 hover:text-slate-900 transition-all",
            editor.isActive("italic") && "bg-white text-rose-600 font-bold shadow-sm ring-1 ring-slate-200"
          )}
          title="Qiya (Italic)"
        >
          <ItalicIcon className="size-3.5" />
        </button>

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleHeading({ level: 3 }).run()}
          className={cn(
            "p-1.5 rounded-lg text-slate-600 hover:bg-slate-200 hover:text-slate-900 transition-all",
            editor.isActive("heading", { level: 3 }) && "bg-white text-rose-600 font-bold shadow-sm ring-1 ring-slate-200"
          )}
          title="Sarlavha"
        >
          <Heading2Icon className="size-3.5" />
        </button>

        <div className="w-[1px] h-4 bg-slate-200 mx-1" />

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleOrderedList().run()}
          className={cn(
            "p-1.5 rounded-lg text-slate-600 hover:bg-slate-200 hover:text-slate-900 transition-all",
            editor.isActive("orderedList") && "bg-white text-rose-600 font-bold shadow-sm ring-1 ring-slate-200"
          )}
          title="Raqamli ro'yxat (1, 2, 3)"
        >
          <ListOrderedIcon className="size-3.5" />
        </button>

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleBulletList().run()}
          className={cn(
            "p-1.5 rounded-lg text-slate-600 hover:bg-slate-200 hover:text-slate-900 transition-all",
            editor.isActive("bulletList") && "bg-white text-rose-600 font-bold shadow-sm ring-1 ring-slate-200"
          )}
          title="Nuqtali ro'yxat"
        >
          <ListIcon className="size-3.5" />
        </button>

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleBlockquote().run()}
          className={cn(
            "p-1.5 rounded-lg text-slate-600 hover:bg-slate-200 hover:text-slate-900 transition-all",
            editor.isActive("blockquote") && "bg-white text-rose-600 font-bold shadow-sm ring-1 ring-slate-200"
          )}
          title="Ogohlantirish bloki"
        >
          <QuoteIcon className="size-3.5" />
        </button>

        <div className="w-[1px] h-4 bg-slate-200 mx-1" />

        <button
          type="button"
          onClick={() => editor.chain().focus().undo().run()}
          disabled={!editor.can().undo()}
          className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 disabled:opacity-30"
          title="Orqaga (Undo)"
        >
          <UndoIcon className="size-3.5" />
        </button>

        <button
          type="button"
          onClick={() => editor.chain().focus().redo().run()}
          disabled={!editor.can().redo()}
          className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 disabled:opacity-30"
          title="Oldinga (Redo)"
        >
          <RedoIcon className="size-3.5" />
        </button>
      </div>

      {/* 📝 MATN MAYDONI */}
      <EditorContent editor={editor} className="bg-slate-50/30" />
    </div>
  );
}