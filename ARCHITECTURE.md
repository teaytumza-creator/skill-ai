# Non-Linear Cognitive Mesh Architecture (`skill-ai`)

> **หลักการเดียว:** ไม่ใช่เวิร์กโฟลว์ `1 -> 2 -> 3 -> 4 -> 5`  
> แต่เป็น **สนามโหนดแบบไม่เป็นเส้นตรง** ที่เข้าจากจุดไหน ข้ามขั้น หรือย้อนกลับเมื่อไหร่ก็ได้ โดยยึดฐานความจริงร่วมกัน และวัดผลจาก **"ใช้งานได้จริงหรือไม่"**

---

## 1. กลไกหลัก 3 ตัวที่ผ่านการพิสูจน์แล้ว

### 1.1 Dynamic Equilibrium (สมดุลพลวัตโดยไม่ใช้เลข threshold แข็ง)
- ใช้ **จุดอ้างอิงคู่ตรงข้าม 2 ด้าน (2 Anchors)** + **เช็กจากผลลัพธ์จริง (`usable` / `unusable`)**
- ตัวอย่างคู่สมดุลหลัก:
  - `open_exploration` (เปิดกว้างหาทางออก/long-tail) ↔ `hard_constraints` (ตัดทิ้งตามฐานความจริง)
  - `white_pattern` (สร้าง/เชื่อมแพทเทิร์น) ↔ `black_falsify` (จับผิด/ห้ามปลอบใจตัวเอง)
  - `micro_detail` (ลงลึกจุดเล็ก) ↔ `macro_structure` (ถอยดูภาพรวม/ระบบ)
- **กฎ:** ถ้าระบบเอียงไปด้านใดจน **ผลลัพธ์ใช้งานไม่ได้** → รู้ *ทิศทาง* ที่เสียสมดุลทันที → ออกแรงกด/ดึงฝั่งตรงข้ามกลับมา ไม่ต้องรอเลขคะแนน
- **ข้อยกเว้นสำคัญ:** ฝั่ง `black_falsify` ที่ชนะเดี่ยว (จับผิดอย่างเดียว ไม่มีของจริงเกิดขึ้น) ต้องถูกแก้ด้วย **การประกอบของจริง** (`07-ender-compose`) เท่านั้น — ไม่ใช่ `09-pragmatic-crystallize` เพราะ 09 รับเฉพาะผลที่ทดสอบ usable แล้ว

### 1.2 Cooperative Resonance (ภาษากลางสำหรับทำงานร่วมกัน — ไม่ใช่การบังคับให้เห็นตรงกัน)
- แต่ละโหนดมีมุมมองและหน้าที่ต่างกันได้เต็มที่ **ไม่จำเป็นต้องเห็นตรงกันหรือ "ลงตัว"**
- สิ่งที่แชร์กันมีแค่ **Contract มาตรฐานเดียว** คือ [`schema/board.schema.json`](schema/board.schema.json) — ฟิลด์จริงของ contract: `node_id`, `record_type`, `constraint_tier`, `signal_class`, `anchor_balance`, `outcome_usable`, `status`, `summary`, `failure_reason`, `next_hint`
- โหนดรู้จักแค่ **หน้าที่/อินเทอร์เฟซ** ของโหนดอื่น ไม่ต้องแบกสถานะภายในของกันและกัน → กันคอขวดและ deadlock

### 1.3 Hive Mind & Non-Computing Coordinator ("หัวหน้า")
- ใช้ **ฐานข้อมูลกลาง 1 ตาราง (`board.csv` / Google Sheet / JSONL)** เป็นพื้นที่ read/write ร่วมของเอเจนต์
- **กฎของ "หัวหน้า" (`08-coordinator-prune`):**
  1. **ไม่คำนวณแก้โจทย์เอง** (งานไม่จำเป็นต้องผ่านหัวหน้าเสมอ)
  2. เฝ้าดูเฉพาะ: `dead_end`, `loop_detected`, `deadlock` (ping-pong สองฝั่งเตะงานกลับไปมา), `unusable_outcome`, `constraint_violation`
  3. เมื่อเจอ → **ตัดกิ่ง (`PRUNE`)**, **บันทึก `failure_path`** (กันเดินซ้ำ), **แยกเก็บ `edge_case`** (ไม่ลบทิ้ง), แล้ว **เด้งกลับจุดตั้งต้นใหม่ (`REROUTE`)**

---

## 2. ฐานยึด 3 ชั้น (Graceful Degradation)

เมื่อข้อมูลหรือทรัพยากรจำกัด:
1. ผ่อน `semi-hard` ก่อน (เช่น ความสวยงาม/รูปแบบ)
2. ค่อยผ่อน `hard` (ข้อจำกัดเฉพาะงาน)
3. **ห้ามทำ `BASE (Common Ground)` พังเด็ดขาด:**
   - **World Constraints:** เหตุ-ผล, เวลา, ทรัพยากร, กฎอนุรักษ์/แลกเปลี่ยน
   - **Universal Constraints:** ความสอดคล้องเชิงตรรกะ, สมมาตร/ความไม่แปรเปลี่ยนข้ามมุมมอง
   - **Scientific Method:** สังเกต → สมมติฐาน → หาวิธีทำให้ผิด → ทดสอบ → ทำซ้ำได้
   - **Temporal Priority:** `current_input > recent_context > historical_context`

---

## 3. โครงสร้างไฟล์ใน repo นี้

- [`ARCHITECTURE.md`](ARCHITECTURE.md) — ภาพรวมสถาปัตยกรรม (ไฟล์นี้)
- [`schema/board.schema.json`](schema/board.schema.json) — โครงสร้าง 1 แถว/1 เรคคอร์ด สำหรับ Google Sheet หรือฐานกลาง
- [`nodes/`](nodes/) — โหนดย่อยแบบ modular อ่าน/เรียกใช้ทีละตัวได้ (ไม่ต้องโหลดหมดทุกครั้ง) — ทะเบียนรวมอยู่ที่ [`nodes/INDEX.md`](nodes/INDEX.md)
- [`engine/mesh.py`](engine/mesh.py) — โค้ดต้นแบบที่รันได้จริง (`python3 engine/mesh.py`) ไม่ต้องลงแพ็กเกจเพิ่ม
- [`tests/`](tests/) — pytest ล็อกคำอ้างในเอกสาร ตาราง failure-mode ของ coordinator รูปทรง node contract และ golden trace
- [`evals/`](evals/) — เคส engine แบบ deterministic (`python -m evals.run_evals`) + สเปกพฤติกรรม node (`cases.yaml`) + บันทึกผลรันจริง (`runs.md`)
- [`pyproject.toml`](pyproject.toml) / [`requirements-dev.txt`](requirements-dev.txt) — ค่าตั้ง dev / lint / test
- `.github/workflows/ci.yml` — CI รัน evals → pytest → ruff บน Python 3.10 และ 3.12 (เพิ่มด้วยมือหนึ่งครั้ง — สิทธิ์ Workflows ของ GitHub App แยกต่างหากจาก Contents)
- [`AGENTS.md`](AGENTS.md) — กติกาสำหรับ agent ที่มาทำงานใน repo (อ่านก่อน commit แรก)
