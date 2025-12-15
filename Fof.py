#!/usr/bin/env python3
"""
أداة بسيطة لاستخراج SMS
استخدام: python3 simple_sms_extractor.py
"""

import sqlite3
import os
import sys

def quick_extract():
    print("[*] أداة استخراج الرسائل السريعة")
    
    # التحقق من root
    if os.geteuid() != 0:
        print("[!] قم بتشغيل كـ root: sudo python3 script.py")
        return
    
    # البحث عن الملف
    db_path = "/data/data/com.android.providers.telephony/databases/mmssms.db"
    
    if not os.path.exists(db_path):
        print(f"[!] الملف غير موجود: {db_path}")
        return
    
    try:
        # الاتصال
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # جلب أحدث 50 رسالة
        cursor.execute("""
            SELECT address, datetime(date/1000, 'unixepoch'), 
                   CASE type WHEN 1 THEN '📥' ELSE '📤' END, 
                   substr(body, 1, 50) 
            FROM sms 
            ORDER BY date DESC 
            LIMIT 50
        """)
        
        messages = cursor.fetchall()
        
        print("\n" + "="*80)
        print("أحدث 50 رسالة:")
        print("="*80)
        
        for msg in messages:
            phone, date, direction, text = msg
            print(f"{direction} {date} | {phone}")
            print(f"   {text}{'...' if len(str(text)) > 50 else ''}")
            print("-" * 80)
        
        # إحصائيات سريعة
        cursor.execute("SELECT COUNT(*), SUM(CASE WHEN type=1 THEN 1 ELSE 0 END) FROM sms")
        total, received = cursor.fetchone()
        sent = total - received
        
        print(f"\n[الإحصائيات]")
        print(f"   الإجمالي: {total} رسالة")
        print(f"   المستلمة: {received}")
        print(f"   المرسلة: {sent}")
        
        conn.close()
        
        # نسخ الملف
        os.system(f"cp {db_path} ./mmssms_backup.db")
        print(f"\n[+] تم نسخ قاعدة البيانات إلى: ./mmssms_backup.db")
        
    except Exception as e:
        print(f"[!] خطأ: {e}")

if __name__ == "__main__":
    quick_extract()
