# `07-ender-compose` — ประกอบคำตอบใหม่ (Ender-Move)

- **Trigger:** ชนทางตันแบบ A ก็แพ้ B ก็แพ้ (Dilemma) หรือคำตอบสำเร็จรูปที่มีอยู่ใช้ไม่ได้ทั้งหมด
- **Action:**
  1. **เลิกเลือก** จากตัวเลือกที่บังคับมา (`A` / `B`)
  2. ดึงเฉพาะของที่ยังมีอยู่จริง: `active_constraints` + `available_resources` + `edge_case_archive` (ถ้าจำเป็น)
  3. **ประกอบคำตอบ/กลไกใหม่ขึ้นมาเอง** ให้พุ่งตรงไปที่ `usable_outcome` ภายใต้ฐาน `00-base-constraints`
- **Output / Jump:**
  - ส่งไปทดสอบ/จับผิดที่ `03-dual-voice`
  - ถ้ารันได้จริงและใช้งานได้ → `09-pragmatic-crystallize`
  - ถ้ายังใช้งานไม่ได้ → `08-coordinator-prune`
