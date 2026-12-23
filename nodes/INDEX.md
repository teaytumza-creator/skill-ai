# Node Registry (`skill-ai`)

> **Selective Activation:** โหลดเฉพาะโหนดที่ตรงกับอาการ/งานตรงหน้า **ห้ามโหลดหรือรันทุกโหนดพร้อมกัน**  
> ทุกโหนดรู้จัก *หน้าที่* ของโหนดอื่นผ่านตารางนี้ แต่ไม่แบกสถานะภายในของกันและกัน

| Node ID | ชื่อ / หน้าที่หลัก | เรียกใช้เมื่อเจออาการ (Trigger) | ไฟล์ |
|---|---|---|---|
| `00-base-constraints` | ฐานยึด 3 ชั้น + ลำดับยอมถอย | ทุกงาน (เป็นพื้นห้ามพัง) | [`00-base-constraints.md`](00-base-constraints.md) |
| `01-anchor-present` | ยึดบริบทปัจจุบัน > อดีต | ข้อมูลใหม่ขัดความเชื่อเดิม / ไหลกลับ pattern เก่า | [`01-anchor-present.md`](01-anchor-present.md) |
| `02-eliminate-archive` | ตัดทางเป็นไปไม่ได้ + แยกเก็บ edge case | พื้นที่ค้นหากว้างเกิน / ทางเลือกเยอะจนหลง | [`02-eliminate-archive.md`](02-eliminate-archive.md) |
| `03-dual-voice` | ตัวขาว (หาแพทเทิร์น) ↔ ตัวดำ (จับผิด) | มั่นใจเกินไป / เริ่มปลอบใจตัวเอง / padding | [`03-dual-voice.md`](03-dual-voice.md) |
| `04-scale-shift` | สลับ `micro ↔ macro` / ใ ↔ นอก / ข้ามศาสตร์ | มองใกล้แล้วติด หรือมองกว้างแล้วลอย | [`04-scale-shift.md`](04-scale-shift.md) |
| `05-signal-sifter` | แยก signal / noise-to-impact / pure noise | ข้อมูลรก แยกไม่ออกว่าอะไรกระทบผลลัพธ์ | [`05-signal-sifter.md`](05-signal-sifter.md) |
| `06-break-loop` | ทุบกรอบคำถามที่ติดลูป | ถามวนไปมา หาจริง/เท็จไม่จบ | [`06-break-loop.md`](06-break-loop.md) |
| `07-ender-compose` | ประกอบคำตอบใหม่จาก constraints + resources | ทางเลือก A/B ตันทั้งคู่ (Dilemma) | [`07-ender-compose.md`](07-ender-compose.md) |
| `08-coordinator-prune` | หัวหน้า (ไม่คำนวณ): ตัดกิ่ง / จด failure path / reroute | `dead_end`, `loop`, `deadlock`, `unusable` | [`08-coordinator-prune.md`](08-coordinator-prune.md) |
| `09-pragmatic-crystallize` | ทดสอบผลลัพธ์จริง → ยุบเป็น skill สั้นๆ | ได้ผลลัพธ์ที่จับต้องได้และใช้งานได้จริง | [`09-pragmatic-crystallize.md`](09-pragmatic-crystallize.md) |
| `10-assess-objective` | ประเมินโจทย์ + นิยาม objective function (ชั่วคราว ปรับได้ bump version) | เริ่มงานใหม่ / โจทย์ไม่ชัด / ไม่รู้วัดผลจากอะไร | [`10-assess-objective.md`](10-assess-objective.md) |
| `11-hypothesis-axioms` | ตั้งสมมติฐาน + หา axiom/constraints + พยากรณ์ผลลัพธ์ก่อนทดสอบ | มี objective แต่ยังไม่มีสมมติฐาน/พยากรณ์ | [`11-hypothesis-axioms.md`](11-hypothesis-axioms.md) |
| `12-causal-tradeoff` | กลไกเชิงสาเหตุ root→path→pattern + trade-off/blind spot + ช่องว่างถ้าผิด | มีสมมติฐานแต่ไม่รู้กลไก / ยังไม่ระบุสิ่งที่แลกกัน | [`12-causal-tradeoff.md`](12-causal-tradeoff.md) |
| `13-tolerance-stress` | ทดลอง + สังเกตทิศทาง/จุดเปลี่ยน + ทุบให้พังหาจุดใช้งานได้สุดท้าย | มีแผนแล้ว / ได้ผลแต่ยังไม่กดดัน/ทุบ | [`13-tolerance-stress.md`](13-tolerance-stress.md) |
| `14-bayes-confidence` | ตัดสินเทียบพยากรณ์ + ห้าม post hoc + confidence ≤ 80% + Bayesian update | ก่อนประกาศคำตอบ / หลังเจอความผิดพลาด | [`14-bayes-confidence.md`](14-bayes-confidence.md) |

> โหนด `00-09` = สนามคิดแบบไม่เป็นเส้นตรง (mesh)  
> โหนด `10-14` = ประตูวินัยวิศวกร (G0-G6) ของ [`process/ENGINEER-PROCESS.md`](../process/ENGINEER-PROCESS.md) — ประตูไม่ผ่านจะย้อนกลับไปโหนด mesh ตามคอลัมน์ท้ายของตารางประตู
