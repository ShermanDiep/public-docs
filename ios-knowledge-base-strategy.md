# iOS Knowledge Base — Master Plan

**Bối cảnh:** Maintain iOS app ~10 năm tuổi (Objective-C + Swift), nhiều dev cùng phát triển liên tục, số màn hình/tính năng/business logic rất lớn.

**Mục tiêu:**
1. Hiểu sâu toàn bộ tính năng & business logic.
2. Knowledge Base (KB) dùng chung cho mọi agent, tránh đào lại từ đầu mỗi phiên.
3. Sáng tạo feature mới từ hiện trạng.
4. Kiểm tra feature có đáp ứng nhu cầu đặt ra.

---

## 1. Quyết định đã chốt

| Hạng mục | Lựa chọn |
|---|---|
| Bản chất codebase | ObjC + Swift hỗn hợp |
| Ngôn ngữ tài liệu | Hybrid: intent/context tiếng Việt, technical tiếng Anh |
| Vị trí KB | Ngoài source, git repo riêng `~/kb/<app>` |
| Quy trình team | PR-based trên git host |
| CI | Có sẵn — chạy warning job, không chặn build |
| Cách bắt đầu | Pilot 1–2 module trước, freeze format rồi nhân rộng |

## 2. Nguyên tắc cốt lõi

1. **Code = sự thật; văn bản = dẫn xuất.** Inventory máy sinh, không nuôi tay.
2. **Staleness phải đo được.** Mọi card khai `files:` → công cụ gắn cờ STALE khi neo gãy.
3. **Card lưu *ý nghĩa bền vững*** (intent, business rule, invariant, coupling) + `where`, không lưu "ảnh chụp" implementation → giảm diện tích dễ cũ.
4. **KB được đối xử như code:** 1 card = 1 file, versioned, blame/PR/diff được, hết xung đột concurrent.
5. **Mỗi module có OWNER;** agent đề xuất, owner duyệt. Business intent lấy từ owner hiện tại.

## 3. Vấn đề "thay đổi liên tục" & cách chống drift

Với nhiều người cùng sửa liên tục, KB viết một lần sẽ nhanh chóng sai. Chiến lược chống drift:

- **P1 Evidence-anchored:** mọi claim kèm `file:line`; index máy đọc được `_INDEX.yaml` (bản đồ `file → card`).
- **P2 Event-driven sync:** PR chạm file có trong index → cập nhật card trong cùng PR. Friction thấp vì card ngắn + neo sẵn (1 sửa code ≈ 1 dòng sửa doc).
- **P3 Release sweep:** mỗi release, agent so toàn bộ diff + commit message → gom các card lỡ sót + regen inventory thành **1 doc-PR** duy nhất cho owner duyệt.
- **P4 Inventory tự sinh:** SCREENS/NETWORKING/DATAMODEL/THIRDPARTY do script/agent sinh lại trên cadence; con người chỉ review diff, không viết tay.
- **P5 Lưu intent, không lưu snapshot:** phân tầng volatility cho từng trường — intent/business rule/invariant/coupling = ổn định (viết kỹ); implementation chi tiết = volatile (chỉ trỏ `where`).
- **P6 Chống xung đột:** KB đặt git repo riêng; 1 card = 1 file (cấm monolith); mỗi module 1 owner → agent đề xuất, owner duyệt.
- **P7 Bắt intent đúng thời điểm:** deep-dive ghép agent với owner hiện tại của module, capture + xác nhận trong cùng phiên.

## 4. Kiến trúc KB repo

```
~/kb/<app>/                    (git repo riêng)
├── README.md                  Cách agent dùng: đọc index trước
├── STATUS.md                  Tiến độ + danh sách card STALE
├── ARCHITECTURE.md            Layers, patterns, entry points, dependency
├── SCREENS.md                 Bản đồ màn hình: storyboard ↔ VC ↔ feature
├── DATAMODEL.md               CoreData/Realm/NSCoding, quan hệ, migration
├── NETWORKING.md              Toàn bộ endpoint + client + model
├── THIRDPARTY.md              Pods/Carthage/SPM + SDK nhúng cổ
├── CONVENTIONS.md             Naming, threading, localization, anti-pattern
├── FEATURES/
│   ├── README.md              Index + ma trận (feature × module/đối tượng/độ chín/tech debt)
│   ├── _INDEX.yaml            file → card (anchor cho kb-check/kb-stale)
│   └── <module>/<MOD-XX>.md   Feature card
├── CONCEPTS/                  Feature Concept Cards (ý tưởng mới)
├── REVIEWS/                   Feature Validation reports
├── TEMPLATES/
│   ├── feature-card.md
│   ├── feature-concept.md
│   └── feature-review.md
└── scripts/
    ├── kb-check               PR diff → list card bị ảnh hưởng
    ├── kb-sync                Release sweep → đề xuất cập nhật card
    └── kb-stale               Audit anchor → báo cáo STALE
```

## 5. Feature card template (chốt ở pilot)

```markdown
# [MOD-XX] <Tên feature>
Module | Entry/nav | Status (active/deprecated/partial) | Ngữ cảnh người dùng (VN)
Volatility: stable-intent · volatile-impl

## Business flow          (luồng chính + nhánh)
## Business rules         (đánh số, mỗi rule kèm file:line)
## Data & Persistence     (model/entity/field)
## Networking/Services
## Analytics/Flags
## Gotchas                (dead code, TODO, legacy quirks)
## Fragility & tech debt  (low/med/high + lý do)
## Cross-links            (feature/màn hình liên quan)
## Changelog              (từ git log: thêm/sửa/bỏ + lý do)
files: [danh sách neo cho kb-stale]
```

## 6. Operating model — vòng đời freshness

| Vòng | Trigger | Cơ chế |
|---|---|---|
| **PR-driven** | PR chạm file có trong `_INDEX.yaml` | CI **kb-check** (non-blocking): diff → list card bị ảnh hưởng, comment vào PR |
| **Release sweep** | Mỗi release | **kb-sync**: sweep card lỡ sót + regen inventory → 1 doc-PR, owner duyệt |
| **On-demand** | Vài release / nghi ngờ lệch | **kb-stale**: rà anchor + đối chiếu `git log` KB vs source → audit + phỏng vấn owner phần intent |

**Rule team:** "ai chạm code thì cập nhật card trong cùng PR" — ghi vào CONTRIBUTING/PR checklist.

## 7. Workflow sản phẩm (sau khi registry đủ)

- **Feature Ideation:** agent rà ma trận + capability → 10–20 Feature Concept Card theo 4 hướng
  (khả năng chưa khai thác / hợp nhất luồng / hiện đại hoá / mở rộng đối tượng) + bảng điểm để chọn.
- **Feature Validation:** nhu cầu → tiêu chí kiểm chứng → map registry → traceability `file:line`
  → coverage matrix (đạt/thiếu/chưa xử lý) → verdict *đã có / một phần / chưa có* + effort.
  Output vào `REVIEWS/`.

## 8. Trình tự triển khai

1. Khởi tạo KB repo + cấu trúc + template; trỏ agent vào KB path.
2. **Phase 0:** `xcodebuild -list`, đếm file/dòng, xác nhận git history (nguồn `Changelog`).
3. **Pilot:** chọn 1 module lõi → inventory giới hạn → dự thảo 3–5 card → owner duyệt ngữ nghĩa.
4. **Freeze format** → nhân rộng các module còn lại theo ưu tiên (doanh thu / tech debt).
5. Bật **kb-check** lên CI + công bố rule cho team.
6. Kích hoạt Feature Ideation & Feature Validation.

## 9. Hạ tầng công cụ

- `kb-check <branch/PR>`: so diff với `_INDEX.yaml` → in ra "cards bị ảnh hưởng".
- `kb-sync <scope>`: đọc diff + commit message → đề xuất cập nhật card → tạo doc-PR.
- `kb-stale`: kiểm tra anchor + đối chiếu git log KB vs source → báo cáo STALE vào `STATUS.md`.
- CI: job non-blocking (cảnh báo, không chặn build), tự comment vào PR.

## 10. Điều kiện bắt đầu

- Đường dẫn source code đã clone local.
- Owner module pilot (hoặc agent đề xuất top-2 module lõi).
- Loại git host + CI hook để gắn `kb-check`.
