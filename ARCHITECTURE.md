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

### 1.2 Cooperative Resonance (ภาษากลางสำหรับทำงานร่วมกัน — ไม่ใช่การบังคับให้เห็นตรงกัน)
- แต่ละโหนดมีมุมมองและหน้าที่ต่างกันได้เต็มที่ **ไม่จำเป็นต้องเห็นตรงกันหรือ "ลงตัว"**
- สิ่งที่แชร์กันใน context window มีแค่ **Contract มาตรฐาน (Packet กลาง)**:
  - `from_node`, `to_node`, `intent`, `constraints_active`, `anchors_state`, `payload`, `outcome_status`, `signal_type`
- โหนดรู้จักแค่ **หน้าที่/อินเทอร์เฟซ** ของโหนดอื่น ไม่ต้องแบกสถานะภายในของกันและกัน → กันคอขวดและ deadlock

### 1.3 Hive Mind & Non-Computing Coordinator ("หัวหน้า")
- ใช้ **ฐานข้อมูลกลาง 1 ตาราง (`board.csv` / Google Sheet / JSONL)** เป็นพื้นที่ read/write ร่วมของเอเจนต์
- **กฎของ "หัวหน้า" (`08-coordinator-prune`):**
  1. **ไม่คำนวณแก้โจทย์เอง** (งานไม่จำเป็นต้องผ่านหัวหน้าเสมอ)
  2. เฝ้าดูเฉพาะ: `dead_end`, `loop_detected`, `deadlock`, `unusable_outcome`, `constraint_violation`
  3. เมื่อเจอ → **ตัดกิ่ง (`PRUNE`)**, **บันทึก `failure_path`** (กันเดินซ้ำ), **แยกเก็บ `edge_case`** (ไม่ลบทิ้ง), แล้ว **เด้งกลับจุดตั้งต้นใหม่ (`REROUTE`)**

---

## 2. ฐานยึด 3 ชั้น (Graceful Degradation)

เมื่อข้อมูลหรือทรัพยากรจำกัด:
1. ผ่อน `semi-hard` ก่อน (เช่น ความสวยงาม/รูปแบบ)
2. ค่อยผ่อน `hard` (ข้อจำกัดเฉพาะงาน)
3. **ห้ามทำ `BASE (Common Ground)` พังเด็ดขาด:**
   - **World Constraints:** เหตุ-ผล, เวลา, ทรัพยากร, กฎอนุรักษ์/แลกเปลี่ยน
   - **Universal Constraints:** ความสอดคล้องเชิงตรรกะ, สมมติ/ความไม่แปรเปลี่ยนข้ามมุมมอง
   - **Scientific Method:** สังเกต → สมมติฐาน → หาวิธีทำให้ผิด → ทดสอบ → ทำซ้ำได้
   - **Temporal Priority:** `current_input > recent_context > historical_context`

---

## 3. โครงสร้างไฟล์ใน repo นี้

- [`ARCHITECTURE.md`](ARCHITECTURE.md) — ภาพรวมสถาปัตยกรรม (ไฟล์นี้)
- [`process/ENGINEER-PROCESS.md`](process/ENGINEER-PROCESS.md) — ชั้นวินัยวิศวกร 7 ประตู (G0-G6) + ตัวชี้วัด
- [`schema/board.schema.json`](schema/board.schema.json) — โครงสร้าง 1 แถว/1 เรคคอร์ด สำหรับ Google Sheet หรือฐานกลาง
- [`nodes/`](nodes/) — โหนดย่อยแบบ modular อ่าน/เรียกใช้ทีละตัวได้ (ไม่ต้องโหลดหมดทุกครั้ง) — mesh `00-09` + เกตวิศวกร `10-14`
- [`templates/`](templates/) — แม่แบบบันทึกงาน: task card / experiment log / verdict card
- [`engine/mesh.py`](engine/mesh.py) — โค้ดต้นแบบที่รันได้จริง (`python3 engine/mesh.py`) ไม่ต้องลงแพ็กเกจเพิ่ม
- [`engine/engineer_process.py`](engine/engineer_process.py) — เอนจินกระบวนการวิศวกร + [`engine/test_engineer_process.py`](engine/test_engineer_process.py) (ชุดทดสอบ)
- [`.github/workflows/tests.yml`](.github/workflows/tests.yml) — CI รัน demo + tests ทุก push

---

## 4. Engineer Process Spine (ชั้นวินัยวิศวกร — เพิ่มเติม)

> Mesh บอกว่า *คิดอย่างไรให้รอด* — Process spine บอกว่า *ก่อนจะไปต่อ ต้องมีอะไรในมือ* ทั้งสองชั้นอยู่ด้วยกันได้: ประตู (gate) ไม่ใช่ลำดับบังคับ แต่เป็นเงื่อนไขขาดไม่ได้ — เข้า/ย้อนทางไหนก็ได้ แต่ห้ามข้ามประตูที่ยังไม่มีของ

- 7 ประตู: `G0 ประเมิน → G1 วางแผน → G2 ตั้งฐาน → G3 ทดลอง → G4 ทุบ → G5 ตัดสิน → G6 ปรับตัว` (ผิด → คำนวณใหม่ ห้าม post hoc)
- กติกาเหล็ก: objective function เป็นของชั่วคราว (context window) ปรับได้แต่ต้อง bump version / พยากรณ์ก่อนเห็นผล (pre-registration) / confidence เพดาน 80% (20% = gap รับ error) / ความผิด = evidence สำหรับ Bayesian update
- ประตูไม่ผ่าน → ย้อนกลับโหนด mesh ที่เกี่ยวข้อง (ดูตาราง mapping ใน [`process/ENGINEER-PROCESS.md`](process/ENGINEER-PROCESS.md))
- ตัวชี้วัดต่อ task: `gate_coverage`, `prediction_error`, `tolerance`, `trend/changepoint`, `confidence_trail`, `post_hoc_rejected` — บันทึกลง board เดียวกัน เทียบข้าม task ได้
- รันได้จริง: `python3 engine/engineer_process.py` และ `python3 engine/test_engineer_process.py`
