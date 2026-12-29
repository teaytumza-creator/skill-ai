# `skill-ai`

ระบบจัดการวิธีคิดแบบ **Non-Linear Modular Cognitive Mesh** สำหรับ AI Agents — สั้น เบา แยกโหนดได้ ไม่บังคับขั้นตอน `1-2-3-4-5`

- อ่านโครงสร้างหลัก: [`ARCHITECTURE.md`](ARCHITECTURE.md)
- ดูรายการโหนด (เลือกโหลดเฉพาะตัวที่ใช้): [`nodes/INDEX.md`](nodes/INDEX.md)
- โครงสร้างตารางกลาง (Google Sheet / CSV / JSONL): [`schema/board.schema.json`](schema/board.schema.json)
- กติกาสำหรับเอเจนต์/คนที่มาทำงานใน repo นี้: [`AGENTS.md`](AGENTS.md)

## ทดลองรันเอนจินต้นแบบ (ไม่ต้องลงไลบรารีเพิ่ม)

```bash
python3 engine/mesh.py
```

## สำหรับคนที่จะพัฒนาต่อ (evals / tests / lint)

```bash
python -m pip install -r requirements-dev.txt

python -m evals.run_evals
pytest -q
ruff check engine tests evals
```

ทั้งสามต้องเขียวก่อน push — CI รันคำสั่งเดียวกันบน Python 3.10 และ 3.12
(ไฟล์ `ci.yml` ต้องเพิ่มด้วยมือหนึ่งครั้ง — สิทธิ์ Workflows ของ GitHub App แยกต่างหาก ดูรายละเอียดใน PR)
