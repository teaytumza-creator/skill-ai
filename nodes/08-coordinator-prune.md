# `08-coordinator-prune` — หัวหน้า (ไม่คำนวณเอง)

- **กฎเหล็ก:** งานไม่จำเป็นต้องผ่านหัวหน้า และ **หัวหน้าห้ามคำนวณ/แก้โจทย์แทนโหนดอื่น**
- **Trigger:** พบ `dead_end`, `loop_detected`, `deadlock` (สองฝั่งเตะงานกลับไปมาวนไม่จบ เช่น A ส่งให้ B, B ส่งกลับ A ซ้ำๆ), `unusable_outcome`, หรือละเมิด `00-base-constraints`
- **Action:**
  1. **PRUNE:** ตัดกิ่งนั้นออกทันที (`status: pruned`)
  2. **LOG:** บันทึก `failure_path` ลง `board` พร้อม `failure_reason` (กันเอเจนต์ตัวอื่นเดินซ้ำ)
  3. **CHECK ARCHIVE:** ถ้าเป็นความล้มเหลวที่ยังมีโอกาสเปลี่ยนเกมได้ → แยกเก็บเป็น `edge_case_archive` แทนการลบทิ้ง
  4. **REROUTE:** เด้งกลับจุดตั้งต้นใหม่ที่เหมาะสม — ละเมิดฐาน → `01-anchor-present`, ลูป/เดดล็อก → `06-break-loop`, ทางตัน A/B → `07-ender-compose`
- **Output / Jump:** `failure_path` พร้อม `next_hint` ลง `board` — งานเด้งต่อที่โหนดเป้าหมาย โดยหัวหน้าไม่คำนวณอะไรเลย
