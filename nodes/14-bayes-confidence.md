# `14-bayes-confidence` — ตัดสินจากผลจริง + Confidence ≤ 80% + Bayesian Update

- **Tier:** `process` (ประตู G5 ตัดสิน + G6 ปรับตัว)
- **Trigger:** ผลทดสอบครบทุกจุดแล้ว / ก่อนประกาศคำตอบ / หลังเจอความผิดพลาด
- **Action:**
  1. ตัดสินโดยเทียบ **พยากรณ์ที่เขียนไว้ก่อน** กับผลจริง: ถูก → ผ่าน / ผิด → **กลับไปคำนวณใหม่** (ปรับสมมติฐานหรือ objective แล้วรันรอบใหม่)
  2. **ห้ามสุดท้าย:** ห้ามหา post hoc reasoning / rational reasoning (แก้ตัว) / hedging reasoning (เลี่ยง) มาสนับสนุนคำตอบหลังรู้ผล — เจอแล้วตีตกทันที
  3. **Confidence เพดาน 80% เสมอ** — 20% ที่เหลือคือ gap พื้นที่ยอมรับ loss / ค่าความผิดพลาด (error budget ให้เกิด feedback learning)
  4. **ความผิดพลาด = evidence ไม่ใช่ความล้มเหลว:** เอาไป Bayesian update (inverse motivation) — loss กลายเป็นข้อมูลสำหรับรอบถัดไป ไม่ใช่สิ่งที่ต้องกลัว
- **Output:** verdict + confidence trail ลง board → ยังไม่ใกล้ methodology → ย้อนกลับ G0 คำนวณใหม่ / จบงาน → `09-pragmatic-crystallize`
