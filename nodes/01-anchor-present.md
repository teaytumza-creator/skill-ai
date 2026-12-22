# `01-anchor-present` — ยึดบริบทปัจจุบันก่อนอดีต

- **Trigger:** ข้อมูลใหม่ขัดกับความจำ/ข้อสรุปเดิม หรือระบบเริ่มไหลกลับไปใช้ pattern เก่า
- **Input:** `current_input`, `recent_context`, `historical_context`
- **Action:**
  1. จัดลำดับน้ำหนัก: `current_input > recent_context > historical_context`
  2. เช็กว่าข้อสรุปเดิมยังเข้ากับสภาพปัจจุบันไหม ถ้าไม่ → อัปเดตทิศทางทันที
  3. เขียน `signal` ลง `board` พร้อมระบุสิ่งที่เปลี่ยนไปจากเดิม
- **Output / Jump:** ไป `02-eliminate-archive` หรือ `03-dual-voice` ตามสัญญาณที่เจอ
