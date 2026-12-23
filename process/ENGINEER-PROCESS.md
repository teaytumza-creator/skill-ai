# Engineer Mechanisms Process — ชั้นวินัยวิศวกร (`skill-ai`)

> **สรุป 1 บรรทัด:** Mesh (`nodes/00-09`) บอกว่า *คิดอย่างไรให้รอด* — Process นี้บอกว่า *ก่อนจะไปต่อ ต้องมีอะไรอยู่ในมือ* เป็น 7 ประตู (Gate) ที่ขาดไม่ได้ วัดผลได้ เทียบได้ ทดสอบได้

```
G0 ประเมิน → G1 วางแผน → G2 ตั้งฐาน → G3 ทดลอง → G4 ทุบ → G5 ตัดสิน → G6 ปรับตัว
(โจทย์ถามอะไร) (แผน+จุดทดสอบ) (สมมติฐาน+กลไก) (ทำตามแผน) (ทุบให้พัง) (วัดจากโจทย์) (Bayes+confidence)
    ↑_____________________ ผิด → คำนวณใหม่ (ห้าม post hoc) _____________________|
```

เข้าได้จากทางไหน ย้อนกลับเมื่อไหร่ก็ได้ (ไม่ใช่เวิร์กโฟลว์เส้นตรง 1-2-3-4-5) **แต่ห้ามข้ามประตูที่ยังไม่มีของในมือ** — ประตูคือ "เงื่อนไขจบงาน" ไม่ใช่ "ลำดับบังคับ"

---

## 1. กติกาเหล็ก 4 ข้อ

1. **Objective function = ผลลัพธ์ชั่วคราว** — นิยามต่อ 1 task / 1 context window ปรับตัวได้ (ทุกครั้งที่ปรับต้อง **bump version**) แต่ระหว่างที่ใช้อยู่ต้องเป็นเกณฑ์เดียว
   - ระวังใหญ่สุด: *ถ้านิยามผลลัพธ์ผิด ทุกอย่างหลังจากนั้นพังทั้งแผน* — เจอทีหลังให้ปรับ objective แล้ว **คำนวณใหม่ทั้งรอบ** ไม่ใช่แก้คำอธิบายให้ตรงกับผลเก่า
2. **พยากรณ์ก่อนเห็นผล (Pre-registration)** — เขียน "หน้าตาผลลัพธ์ + ตัวเลข/ทิศทางที่คาด" ลง board ก่อนทดสอบเสมอ แล้วห้ามแก้
   - **ห้าม 3 ชนิด:** post hoc reasoning / rational reasoning (แก้ตัว) / hedging reasoning (เลี่ยงไปทางไหนก็ได้) มาสนับสนุนคำตอบหลังรู้ผล
3. **Confidence เพดาน 80% เสมอ** — 20% ที่เหลือคือ gap พื้นที่ยอมรับ loss / ค่าความผิดพลาด (error budget ให้เกิด feedback learning)
4. **ผิด ≠ ล้มเหลว** — ความผิดพลาดคือ evidence สำหรับ **Bayesian update** (inverse motivation ให้ feedback learning) แล้วกลับไปคำนวณรอบใหม่ด้วย prior ที่ปรับแล้ว ไม่ใช่สิ่งที่ต้องกลัวจนต้องเก็บซ่อน

---

## 2. ประตู 7 บาน — ต้องมีอะไรในมือ (Artifacts)

| ประตู | ชื่อ | ต้องมีอะไร (ขาด = ยังไม่จบ) | ไม่ผ่าน → ย้อนโหนด mesh |
|---|---|---|---|
| **G0 ประเมิน** | ประเมินโจทย์ | objective function (*ถามอะไร / จากไหน / วัดด้วยอะไร*) + scope ชั่วคราว | `06-break-loop` |
| **G1 วางแผน** | วางแผนงาน + แผนทดสอบ | แผนทำงาน + จุดทดสอบที่เช็คได้ | `04-scale-shift` |
| **G2 ตั้งฐาน** | สมมติฐาน + เงื่อนไข + กลไก | ข้อสังเกต / สมมติฐาน / สันนิษฐาน, axioms, constraints, **พยากรณ์ผลลัพธ์**, causal path `root→path→pattern`, trade-off, blind spot, ช่องว่างถ้าผิด | `03-dual-voice` |
| **G3 ทดลอง** | ทำตามแผน | ผลเป็น series + ทิศทางความน่าจะเป็น (มีแนวโน้มไหม) + จุดเปลี่ยนตัวแปร (changepoint) | `08-coordinator-prune` |
| **G4 ทุบ** | ทุบให้พัง (stress/tolerance) | จุดใช้งานได้สุดท้าย + จุดพัง + tolerance margin — วัดจาก *ผลลัพธ์โจทย์* ไม่ใช่ความรู้สึก | `05-signal-sifter` |
| **G5 ตัดสิน** | ตัดสินจากผลจริง | เทียบพยากรณ์เดิมกับผลจริง: ถูก = ผ่าน / ผิด = กลับไปคำนวณใหม่ | `01-anchor-present` |
| **G6 ปรับตัว** | Confidence + Bayes | confidence ≤ 80% หลัง update จาก evidence ของรอบนี้ | `09-pragmatic-crystallize` |

**วงจร:** ผิด → ปรับสมมติฐานหรือ objective (version ใหม่) → คำนวณใหม่ตั้งแต่ G0/G2 → ทดสอบซ้ำ จนกว่า (ก) ผ่าน + confidence มีเหตุมีผล หรือ (ข) `08-coordinator-prune` ตัดกิ่งว่าเป็น dead end แล้วบันทึก failure_path

---

## 3. ตัวชี้วัด (ทำให้ "เทียบได้ ชี้วัดผลได้ ทดสอบได้")

ทุก task จบด้วยตัวเลขชุดเดียวกัน บันทึกลง board เดียวกัน (schema เดิม) เทียบข้าม task ได้:

| ตัวชี้วัด | ความหมาย | คำนวณจาก |
|---|---|---|
| `gate_coverage` | งานปิดครบ 7 ประตูไหม | `validate_gates` |
| `prediction_error` | พยากรณ์เพี้ยนแค่ไหน (พยากรณ์เดิม vs ผลจริง) | \|พยากรณ์ − ผลจริง\| / ผลจริง |
| `tolerance` (last_usable / breaking / margin) | ทนได้แค่ไหนก่อนพัง | `stress_test` |
| `trend + changepoint` | ผลมีแนวโน้มทางไหน เปลี่ยนที่จุดไหน | `observe_trend` / `detect_changepoint` |
| `confidence_trail` | ความมั่นใจก่อน-หลัง update (เพดาน 0.80) | `bayes_update` |
| `post_hoc_rejected` | จับได้ว่ามีแก้ตัวกี่จุด | `check_post_hoc` |

---

## 4. โหนดประตู (nodes 10-14) + แม่แบบ

| ประตู | โหนด | แม่แบบบันทึก |
|---|---|---|
| G0 | [`nodes/10-assess-objective.md`](../nodes/10-assess-objective.md) | [`templates/task-card.md`](../templates/task-card.md) |
| G1-G2 | [`nodes/11-hypothesis-axioms.md`](../nodes/11-hypothesis-axioms.md), [`nodes/12-causal-tradeoff.md`](../nodes/12-causal-tradeoff.md) | [`templates/task-card.md`](../templates/task-card.md) |
| G3-G4 | [`nodes/13-tolerance-stress.md`](../nodes/13-tolerance-stress.md) | [`templates/experiment-log.md`](../templates/experiment-log.md) |
| G5-G6 | [`nodes/14-bayes-confidence.md`](../nodes/14-bayes-confidence.md) | [`templates/verdict-card.md`](../templates/verdict-card.md) |

---

## 5. รัน / ทดสอบ

```bash
python3 engine/engineer_process.py        # ตัวอย่างงานจริง 1 รอบเต็ม (ผิด → คำนวณใหม่ → ผ่าน)
python3 engine/test_engineer_process.py   # ชุดทดสอบ 11 เคส
```

ผลรันตัวอย่าง (demo) จะพิมพ์: gate coverage, prediction error, tolerance, trend/changepoint, confidence trail และ export board เป็น `demo_output/eng/board.csv` + `.jsonl` (ต่อ Google Sheet ได้)

CI รันทุก push: [`.github/workflows/tests.yml`](../.github/workflows/tests.yml)
