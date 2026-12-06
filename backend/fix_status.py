"""
Mashinalar holatini (status) katta harflarga o'zgartirish skripti
Ishlatish: python fix_status.py
"""
import sys
import os

# Loyiha papkasini import yo'liga qo'shish
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine
from sqlalchemy import text

def fix_machine_status():
    print("🔄 Mashinalar holatini to'g'rilash boshlandi...")
    
    with engine.connect() as conn:
        # Kichik harflarni katta harflarga o'zgartiramiz
        updates = [
            ("operation", "OPERATION"),
            ("waiting_txk", "WAITING_TXK"),
            ("in_txk", "IN_TXK"),
            ("repair", "REPAIR"),
            ("inactive", "INACTIVE"),
        ]
        
        total_updated = 0
        for old_status, new_status in updates:
            query = text(f"UPDATE machines SET status = :new_status WHERE status = :old_status")
            result = conn.execute(query, {"new_status": new_status, "old_status": old_status})
            count = result.rowcount
            if count > 0:
                print(f"  ✅ '{old_status}' -> '{new_status}' ({count} ta o'zgartirildi)")
            total_updated += count
            
        conn.commit()
        
        if total_updated == 0:
            print("ℹ️ O'zgartirishga hojat yo'q, barcha holatlar to'g'ri.")
        else:
            print(f"\n🎉 Jami {total_updated} ta yozuv muvaffaqiyatli yangilandi!")

if __name__ == "__main__":
    try:
        fix_machine_status()
    except Exception as e:
        print(f"❌ Xatolik yuz berdi: {e}")