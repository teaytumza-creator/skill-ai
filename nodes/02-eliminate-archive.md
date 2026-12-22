# `02-eliminate-archive` — ตัดสิ่งเป็นไปไม่ได้ แต่แยกเก็บ Edge Case

- **Trigger:** พื้นที่ค้นหากว้างเกิน ทางเลือกเยอะจนหลง หรือเริ่มเดาแบบไร้ขอบเขต
- **Anchor Pair:** `lean_open` (ปล่อยกว้างเกิน) ↔ `lean_rigid` (ตัดแรงจนพลาดของหายาก)
- **Action:**
  1. ตัดทางที่ละเมิด `00-base-constraints` ออกก่อน (`status: pruned`, `record_type: pruned_path`)
  2. ทางที่ **โอกาสต่ำแต่ยังไม่ขัดฐานความจริง** → **ห้ามลบทิ้ง** แยกเก็บไว้ใน `edge_case_archive` (`status: archived`)
  3. เหลือเฉพาะพื้นที่ `feasible` ที่นำไปทดสอบได้จริง
- **Output / Jump:**
  - ถ้าเหลือทางเลือกเยอะและรก → `05-signal-sifter`
  - ถ้าตัดจนไม่เหลือทางเลย → `07-ender-compose` (หรือดึงจาก `edge_case_archive` มาเช็กใหม่)
