# Node Registry (`skill-ai`)

> **Selective Activation:** โหลดเฉพาะโหนดที่ตรงกับอาการ/งานตรงหน้า **ห้ามโหลดหรือรันทุกโหนดพร้อมกัน**  
> ทุกโหนดรู้จัก *หน้าที่* ของโหนดอื่นผ่านตารางนี้ แต่ไม่แบกสถานะภายในของกันและกัน

| Node ID | ชื่อ / หน้าที่หลัก | เรียกใช้เมื่อเจออาการ (Trigger) | ไฟล์ |
|---|---|---|---|
| `00-base-constraints` | ฐานยึด 3 ชั้น + ผลลัพธ์มาก่อน + ห้ามงานพิธีกรรม | ทุกงาน (พื้นยืนห้ามพัง) | [`00-base-constraints.md`](00-base-constraints.md) |
| `01-anchor-present` | ยึดบริบทปัจจุบัน > อดีต | ข้อมูลใหม่ขัดความเชื่อเดิม / ไหลกลับ pattern เก่า | [`01-anchor-present.md`](01-anchor-present.md) |
| `02-eliminate-archive` | ตัดทางที่ละเมิดฐาน (ต้องมีหลักฐาน) + แยกเก็บ edge case | พื้นที่ค้นหากว้างเกิน / ทางเลือกเยอะจนหลง | [`02-eliminate-archive.md`](02-eliminate-archive.md) |
| `03-dual-voice` | ตัวขาว (หาแพทเทิร์น) ↔ ตัวดำ (จับผิด) | มั่นใจเกินไป / เริ่มปลอบใจตัวเอง / padding | [`03-dual-voice.md`](03-dual-voice.md) |
| `04-scale-shift` | สลับ `micro ↔ macro` / ใน ↔ นอก / ข้ามศาสตร์ | มองใกล้แล้วติด หรือมองกว้างแล้วลอย | [`04-scale-shift.md`](04-scale-shift.md) |
| `05-signal-sifter` | แยก signal / noise-to-impact / pure noise | ข้อมูลรก แยกไม่ออกว่าอะไรกระทบผลลัพธ์ | [`05-signal-sifter.md`](05-signal-sifter.md) |
| `06-break-loop` | ทุบกรอบคำถามที่ติดลูป | ถามวนไปมา หาจริง/เท็จไม่จบ | [`06-break-loop.md`](06-break-loop.md) |
| `07-ender-compose` | ประกอบคำตอบใหม่จาก constraints + resources | ทางเลือก A/B ตันทั้งคู่ (Dilemma) | [`07-ender-compose.md`](07-ender-compose.md) |
| `08-coordinator-prune` | หัวหน้า (ไม่คำนวณ): ตัดกิ่ง / จด failure path / reroute | `dead_end`, `loop`, `deadlock`, `unusable` | [`08-coordinator-prune.md`](08-coordinator-prune.md) |
| `09-pragmatic-crystallize` | ทดสอบผลลัพธ์จริง → ยุบเป็น skill สั้นๆ | ได้ผลลัพธ์ที่ทดสอบแล้ว จับต้องได้ ใช้งานได้จริง | [`09-pragmatic-crystallize.md`](09-pragmatic-crystallize.md) |
| `10-no-excuse-search` | ห้ามอ้าง "ไม่มี/เป็นไปไม่ได้" ก่อนเสาะหาละเอียด | กำลังจะสรุปว่า "ทำไม่ได้" ทั้งที่ยังไม่ค้นจริง | [`10-no-excuse-search.md`](10-no-excuse-search.md) |
