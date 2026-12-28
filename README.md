# `skill-ai`

ระบบจัดการวิธีคิดแบบ **Non-Linear Modular Cognitive Mesh** สำหรับ AI Agents — สั้น เบา แยกโหนดได้ ไม่บังคับขั้นตอน `1-2-3-4-5`

- อ่านโครงสร้างหลัก: [`ARCHITECTURE.md`](ARCHITECTURE.md)
- ดูรายการโหนด (เลือกโหลดเฉพาะตัวที่ใช้): [`nodes/INDEX.md`](nodes/INDEX.md)
- โครงสร้างตารางกลาง (Google Sheet / CSV / JSONL): [`schema/board.schema.json`](schema/board.schema.json)
- กฎสำหรับเอเจนต์/คนที่มาทำงานใน repo นี้: [`AGENTS.md`](AGENTS.md)

## ทดลองรันเอนจินต้นแบบ (ไม่ต้องลงไลบรารีเพิ่ม)

```bash
python3 engine/mesh.py
```

## สำหรับคนที่จะพัฒนาต่อ (tests / lint)

```bash
python -m pip install -r requirements-dev.txt
pytest -q
ruff check engine tests
```

`pytest -q` ต้องเขียวทั้งชุดก่อน push — CI ตรวจเหมือนกันทุกครั้งบน Python 3.10 และ 3.12
