# `skill-ai`

ระบบจัดการวิธีคิดแบบ **Non-Linear Modular Cognitive Mesh** สำหรับ AI Agents — สั้น เบา แยกโหนดได้ ไม่บังคับขั้นตอน `1-2-3-4-5`

- อ่านโครงสร้างหลัก: [`ARCHITECTURE.md`](ARCHITECTURE.md)
- ดูรายการโหนด (เลือกโหลดเฉพาะตัวที่ใช้): [`nodes/INDEX.md`](nodes/INDEX.md)
- โครงสร้างตารางกลาง (Google Sheet / CSV / JSONL): [`schema/board.schema.json`](schema/board.schema.json)

**ชั้นวินัยวิศวกร (Engineer Mechanisms Process)** — ทำให้งาน "เป็นระดับ วัดผลได้ เทียบได้ ทดสอบได้":

- ประตู 7 บาน: `G0 ประเมิน → G1 วางแผน → G2 ตั้งฐาน (สมมติฐาน/axiom/constraint/กลไก/trade-off) → G3 ทดลอง → G4 ทุบให้พัง → G5 ตัดสิน → G6 ปรับตัว (Bayesian)`: [`process/ENGINEER-PROCESS.md`](process/ENGINEER-PROCESS.md)
- โหนดเกตวิศวกร `10-14`: [`nodes/INDEX.md`](nodes/INDEX.md)
- แม่แบบบันทึกงาน (task card / experiment log / verdict card): [`templates/`](templates/)
- กติกาเหล็ก: objective function ชั่วคราวปรับได้ (bump version) / พยากรณ์ก่อนเห็นผล ห้าม post hoc / confidence เพดาน 80% (20% = gap รับ error) / ความผิด = evidence สำหรับ Bayesian update

ทดลองรันเอนจินต้นแบบ (ไม่ต้องลงไลบรารีเพิ่ม):

```bash
python3 engine/mesh.py                   # mesh เดิม
python3 engine/engineer_process.py       # กระบวนการวิศวกร (demo 1 รอบเต็ม: ผิด → คำนวณใหม่ → ผ่าน)
python3 engine/test_engineer_process.py  # ชุดทดสอบ 11 เคส
```
