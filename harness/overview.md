# Harness Engineering cho Android và iOS native

Nếu bạn muốn đi theo hướng **Harness Engineering**, mình khuyên bạn xem việc xây dựng môi trường làm việc cho AI Agent như một dự án cải tiến năng suất phát triển phần mềm của team.

Với Android, iOS native, CI, unit test, quy trình PR và một số skill, bạn đã có khá nhiều thành phần nền tảng để bắt đầu.

Mình cũng đã chuẩn bị **5 prompt để bạn giao cho Codex tự xây dựng và cải tiến Harness trên chính project của mình.**

[Đọc bộ prompt xây dựng Harness Engineering](./Harness-mobile-prompts.md)

---

## 1. Hiểu đúng về Harness Engineering

Trong [bài viết về Harness Engineering](https://openai.com/index/harness-engineering/), OpenAI chia sẻ kinh nghiệm xây dựng một sản phẩm nội bộ trong khoảng 5 tháng, với khoảng một triệu dòng code và 1.500 PR do Codex tạo ra.

Một tư duy quan trọng trong bài viết là khi AI thực hiện công việc không tốt, kỹ sư cần xem xét môi trường làm việc của AI đang thiếu năng lực gì.

| Vấn đề gặp phải | Cách cải tiến Harness |
|---|---|
| AI thường xuyên viết sai architecture | Cung cấp architecture docs, code mẫu và architecture test |
| AI tạo code không đúng convention | Bổ sung lint và formatter |
| AI không biết cách chạy test | Chuẩn hóa lệnh chạy test |
| AI thường xuyên quên xử lý API error | Bổ sung test, reference implementation |
| AI hiểu sai spec | Chuẩn hóa quy trình phân tích requirement |
| AI tạo PR quá lớn | Bổ sung quy tắc chia PR trong planning skill |
| AI báo hoàn thành dù code chưa build | Yêu cầu bằng chứng kết quả build và test |
| AI lặp lại lỗi đã từng bị review | Chuyển lỗi thành regression test hoặc quy tắc kiểm tra |

**Mỗi lần bạn phải sửa lỗi cho AI là một cơ hội để cải tiến Harness, giúp những lần phát triển tiếp theo tốn ít công sức hơn.**

---

## 2. Một Harness hoàn chỉnh cho Mobile Development gồm những gì?

Dưới đây là kiến trúc mình đề xuất dành riêng cho dự án Android và iOS native của bạn.

```mermaid
flowchart TD
    U[Developer / Product Spec] --> A[AI Agent - Codex]

    subgraph H[Engineering Harness]
        B[Knowledge Base]
        C[Rules and Constraints]
        D[Skills and Workflows]
        E[Development Tools]
        F[Automated Verification]
        G[Feedback and Improvement]
    end

    A <--> B
    A <--> C
    A <--> D
    A <--> E
    A <--> F
    A <--> G

    E --> M[Android / iOS App]
    F --> M
    M --> G
    G --> B
    G --> C
    G --> D

    style A fill:#DBEAFE,color:#1E3A8A
    style G fill:#D1FAE5,color:#065F46
    style F fill:#D1FAE5,color:#065F46
    style M fill:#FDE8CD,color:#78350F
```

Mình chia Harness thành sáu thành phần để bạn dễ triển khai. Đây là cách phân loại mình đề xuất dựa trên các nguyên tắc của OpenAI.

| Thành phần | Mục đích | Mức độ ưu tiên |
|---|---|---|
| Knowledge Base | Giúp AI hiểu project | P0 |
| Rules & Constraints | Giúp AI tuân thủ quy tắc | P0 |
| Skills & Workflows | Giúp AI tự thực hiện quy trình | P0 |
| Development Tools | Giúp AI thao tác với project | P0 |
| Automated Verification | Giúp AI tự kiểm chứng kết quả | P0 |
| Feedback & Improvement | Giúp hệ thống cải thiện qua từng feature | P1 |

**Bạn có thể nhờ chính AI xây dựng phần lớn các thành phần này.**

---

## 3. Những phần bạn có thể nhờ AI xây dựng

### 3.1. Knowledge Base — Giúp AI hiểu project

Đây là phần mình khuyên bạn bắt đầu trước tiên, sau khi khảo sát những gì project đang có.

Hãy nhờ Codex đọc những phần liên quan trong codebase và xây dựng tài liệu kỹ thuật phục vụ agent.

#### Cấu trúc tham khảo

```text
project/
├── AGENTS.md
├── ARCHITECTURE.md
│
├── docs/
│   ├── architecture/
│   │   ├── overview.md
│   │   ├── module-dependencies.md
│   │   ├── navigation.md
│   │   ├── state-management.md
│   │   └── networking.md
│   │
│   ├── conventions/
│   │   ├── coding-style.md
│   │   ├── error-handling.md
│   │   └── testing.md
│   │
│   ├── references/
│   │   ├── reference-features.md
│   │   └── common-patterns.md
│   │
│   └── decisions/
│       └── ...
```

Bạn không cần tạo tất cả những file này ngay từ đầu. Chỉ tạo tài liệu khi có nhu cầu sử dụng thực tế.

#### Những việc AI có thể làm

- Phân tích kiến trúc hiện tại.
- Phân tích dependency giữa các module.
- Tìm các design pattern đang sử dụng.
- Phân tích cách quản lý state.
- Phân tích cách navigation.
- Phân tích cách gọi API.
- Phân tích cách xử lý lỗi.
- Tìm những feature có thể dùng làm mẫu.
- Tổng hợp những convention đang tồn tại.
- Phát hiện những implementation không nhất quán.
- Tạo sơ đồ kiến trúc bằng Mermaid.
- Tạo tài liệu Markdown.

#### Prompt giao cho Codex

```text
Bạn là Senior Mobile Architect.

Tôi muốn xây dựng Engineering Harness cho AI Coding
Agent trên repository này.

Hãy phân tích codebase và xác định các nội dung sau.

1. Kiến trúc tổng thể.
2. Cấu trúc module và dependency.
3. Luồng dữ liệu từ API đến UI.
4. State management.
5. Navigation.
6. Dependency injection.
7. Error handling.
8. Testing strategy.
9. Coding conventions.
10. Những feature có thể sử dụng làm reference.

Yêu cầu

- Mỗi kết luận phải có dẫn chứng từ source code.
- Cung cấp đường dẫn file cụ thể.
- Phân biệt kiến trúc đang được sử dụng và kiến trúc
  được đề xuất.
- Phát hiện những implementation không nhất quán.
- Không mặc định code xuất hiện nhiều nhất là
  best practice.
- Chưa thay đổi source code.

Đề xuất cấu trúc Knowledge Base tối thiểu để một
AI Agent mới có thể phát triển feature đúng với
kiến trúc hiện tại.
```

#### Phần bạn cần làm

Bạn cần xác nhận những pattern nào thực sự là định hướng của team.

Đây là điểm rất quan trọng đối với các project đã phát triển nhiều năm, bởi codebase có thể đồng thời tồn tại legacy code, kiến trúc mới và những giải pháp tạm thời.

Nếu để AI tự quyết định hoàn toàn, nó có thể chuẩn hóa luôn những technical debt đang tồn tại.

### 3.2. AGENTS.md — Bản đồ hướng dẫn cho Codex

Một sai lầm OpenAI từng gặp phải là đưa quá nhiều thông tin vào một file `AGENTS.md`.

Sau đó họ chuyển sang sử dụng một file ngắn, khoảng 100 dòng trong dự án của họ, đóng vai trò như mục lục dẫn tới các nguồn thông tin chuyên sâu. [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/).

#### Ví dụ AGENTS.md

```markdown
# Project Guide

## Project Overview

Native Android application.

## Architecture

Read ARCHITECTURE.md for system architecture.

- Module structure — docs/architecture/modules.md
- State management — docs/architecture/state.md
- Networking — docs/architecture/networking.md
- Navigation — docs/architecture/navigation.md

## Reference Implementations

- Standard feature — [verified path]
- API integration — [verified path]
- Unit test — [verified path]

## Development Workflow

1. Understand requirements.
2. Identify affected modules.
3. Read relevant reference implementations.
4. Plan changes.
5. Implement.
6. Run affected tests.
7. Review the final diff.

## Constraints

- Follow existing architecture.
- Avoid unrelated refactoring.
- Reuse existing components.
- Preserve existing behavior outside the scope.

## Verification

See docs/testing.md for verified commands.
```

#### Bạn có thể giao AI những việc sau

- Audit file `AGENTS.md` hiện tại.
- Tìm instruction bị trùng lặp.
- Tìm instruction mâu thuẫn.
- Phân chia instruction chung và instruction riêng theo module.
- Kiểm tra đường dẫn tài liệu.
- Đề xuất phần instruction nào nên chuyển thành lint hoặc test.

Codex hỗ trợ `AGENTS.md` theo phạm vi thư mục. Vì vậy bạn có thể tổ chức hướng dẫn theo module nếu project đủ lớn. [Tài liệu chính thức AGENTS.md](https://developers.openai.com/codex/guides/agents-md/).

### 3.3. Rules & Constraints — Biến quy tắc thành thứ có thể kiểm tra được

Đây là thành phần rất quan trọng của Harness Engineering và cũng là phần giúp giảm thời gian review code của bạn.

Giả sử bạn thường xuyên phải review những lỗi sau.

- ViewModel gọi API trực tiếp trái với kiến trúc của team.
- UI chứa business logic.
- Module này phụ thuộc sai module khác.
- AI tạo thêm abstraction không cần thiết.
- AI sử dụng API đã bị deprecated.
- AI hardcode string.
- AI không tuân thủ coding convention.

Bạn có thể nhờ AI phân loại các quy tắc thành ba nhóm.

| Loại quy tắc | Cơ chế phù hợp |
|---|---|
| Có thể kiểm tra chính xác bằng máy | Lint, static analysis, architecture test |
| Cần hiểu ngữ cảnh kỹ thuật | AI review |
| Cần đánh giá trade-off và nghiệp vụ | Human review |

#### Công cụ có thể cân nhắc

| Android | iOS |
|---|---|
| Android Lint | SwiftLint |
| Detekt | SwiftFormat |
| ktlint | Custom lint rules |
| Architecture tests | Architecture tests |
| Gradle verification tasks | XCTest / Swift Testing |

Ưu tiên tận dụng công cụ mà team đã sử dụng.

#### Prompt giao AI

```text
Phân tích các quy tắc kiến trúc và coding convention
hiện tại của project.

Hãy xác định những quy tắc nào có thể được kiểm tra
tự động bằng lint, static analysis, architecture test
hoặc unit test.

Với mỗi quy tắc, hãy cung cấp các thông tin sau.

- Rule description.
- Reason.
- Existing violations.
- Proposed enforcement mechanism.
- Implementation cost.
- False positive risk.
- Priority.

Ưu tiên những lỗi thường xuyên xuất hiện trong
code review và có thể kiểm tra chính xác.

Chưa thay đổi CI.
```

#### Một nguyên tắc mình rất khuyến khích

Thông báo lỗi của lint hoặc architecture test nên hướng dẫn luôn cách sửa cho agent.

```text
ERROR: ViewModel depends directly on ApiService.

Expected:
ViewModel -> UseCase -> Repository -> ApiService

Reference:
features/product/ProductViewModel.kt

Documentation:
docs/architecture/data-flow.md
```

Ví dụ này giả định team đã thống nhất kiến trúc trên.

Khi đó Codex có thể đọc lỗi, tìm implementation đúng và tự sửa mà không cần bạn viết thêm prompt.

### 3.4. Development Tools — Cho AI khả năng tự thao tác

Bạn cần giúp Codex có thể tự build, test, chạy app và đọc kết quả.

Mình thường khuyên chuẩn hóa các thao tác phổ biến bằng những script đơn giản.

```text
scripts/
├── doctor
├── build
├── test
├── lint
├── verify
├── run-app
├── screenshot
└── logs
```

Đây là các tên script đề xuất. AI cần hiện thực chúng dựa trên project thực tế.

| Command đề xuất | Mục đích |
|---|---|
| `./scripts/doctor` | Kiểm tra môi trường phát triển |
| `./scripts/build` | Build app |
| `./scripts/test` | Chạy test |
| `./scripts/test search` | Chạy test module Search |
| `./scripts/lint` | Kiểm tra convention |
| `./scripts/verify` | Kiểm tra tổng hợp |
| `./scripts/run-app` | Chạy app trên thiết bị test |
| `./scripts/screenshot` | Thu thập ảnh màn hình |
| `./scripts/logs` | Đọc log phục vụ debug |

#### Android

AI có thể xây dựng script dựa trên Gradle Wrapper, Android SDK, ADB, Android Emulator, Logcat và instrumented tests.

#### iOS

AI có thể xây dựng script dựa trên `xcodebuild`, `xcrun simctl`, iOS Simulator, XCTest, Swift Testing và Xcode test result bundles.

Tham khảo tài liệu [Android Command Line Testing](https://developer.android.com/studio/test/command-line) và [Apple Running Tests and Interpreting Results](https://developer.apple.com/documentation/xcode/running-tests-and-interpreting-results).

#### Prompt giao AI

```text
Đọc cấu hình project, CI pipeline và các script hiện có.

Hãy xác định các lệnh chính xác cho từng việc sau.

1. Kiểm tra development environment.
2. Build app.
3. Chạy unit test.
4. Chạy unit test theo module.
5. Chạy lint.
6. Chạy các verification cần thiết trước PR.

Ưu tiên tái sử dụng những lệnh và script đã tồn tại.

Nếu cần, tạo script đơn giản để chuẩn hóa cách gọi.

Yêu cầu

- Dùng đường dẫn tương đối thay vì ghi cố định đường dẫn trên một máy.
- Không thay đổi CI hiện tại.
- Không tự thêm dependency nếu chưa cần thiết.
- Trả về exit code chính xác.
- Có thông báo lỗi dễ hiểu.
- Không báo thành công khi test không thực sự chạy.

Hãy trực tiếp chạy thử và báo cáo kết quả.
```

---

## 4. Automated Verification — Thành phần giúp bạn tiết kiệm nhiều thời gian nhất

Với vấn đề bạn đã chia sẻ về review và sửa code AI, đây là phần mình ưu tiên đầu tư ngay sau khi hoàn thành khảo sát ban đầu.

### 4.1. Tạo vòng lặp tự kiểm tra

```mermaid
flowchart TD
    A[AI Implement] --> B[Build]
    B --> C[Lint]
    C --> D[Unit Test]
    D --> E[Architecture Test]
    E --> F[Review Diff]
    F --> G{Đạt yêu cầu?}

    G -->|Không| H[Phân tích lỗi]
    H --> I[AI tự sửa]
    I --> B

    G -->|Có| J[Independent AI Review]
    J --> K{Có vấn đề?}
    K -->|Có| H
    K -->|Không| L[Human Review]

    style L fill:#FDE8CD,color:#78350F
    style I fill:#D1FAE5,color:#065F46
    style J fill:#DBEAFE,color:#1E3A8A
```

Bạn nên giới hạn vòng lặp sửa lỗi. Ví dụ nếu agent gặp cùng một lỗi nhiều lần mà không thu được thông tin mới, yêu cầu nó báo cáo nguyên nhân và phần còn thiếu để bạn quyết định.

### 4.2. Chia verification thành các mức

| Level | Nội dung | Khi nào chạy |
|---|---|---|
| Level 1 – Fast | Compile, lint, unit test liên quan | Trong quá trình implement |
| Level 2 – Feature | Integration test, feature test | Sau khi hoàn thành feature |
| Level 3 – PR | Các kiểm tra bắt buộc của CI | Trước merge |
| Level 4 – UI | UI automation, screenshot, smoke test | Khi thay đổi UI hoặc luồng quan trọng |
| Level 5 – Human | UX, nghiệp vụ, exploratory testing | Khi nghiệm thu |

Cách này giúp AI nhận phản hồi sớm mà vẫn giữ được các kiểm tra đầy đủ trước merge.

---

## 5. Mobile-specific Harness — Phần đặc biệt quan trọng với Android và iOS

Một thành phần mình muốn bạn đầu tư trong giai đoạn tiếp theo là **khả năng giúp AI tự chạy app và đưa app vào trạng thái cần kiểm thử.**

Trong phát triển mobile, chi phí test thường đến từ việc phải thực hiện nhiều thao tác chuẩn bị trước khi đến được màn hình cần kiểm tra.

Ví dụ bạn đang phát triển màn hình Order Detail. Thông thường bạn phải thực hiện các bước sau.

```text
Mở app
→ Login
→ Home
→ Profile
→ Order History
→ Chọn Order
→ Order Detail
→ Test
```

Bạn có thể nhờ AI xây dựng các tiện ích dành riêng cho môi trường development và test.

### 5.1. Debug Menu

```text
Developer Menu
├── Test Environment
├── Test Accounts
├── Mock Data
├── Feature Flags
├── Screen Navigation
├── Reset Local State
└── Simulate API Error
```

### 5.2. Test fixtures và mock data

```text
fixtures/
└── order-detail/
    ├── success.json
    ├── empty.json
    ├── loading.json
    ├── api-error.json
    └── cancelled.json
```

### 5.3. Khởi chạy trực tiếp màn hình cần kiểm thử

Ví dụ giao diện lệnh mà bạn có thể yêu cầu AI xây dựng.

```bash
./scripts/run-app --screen order-detail --scenario success
./scripts/run-app --screen order-detail --scenario api-error
./scripts/run-app --screen order-detail --scenario empty
```

Đây là những lệnh minh họa cho công cụ tự xây dựng.

Các khả năng điều hướng test, dữ liệu giả và chọn kịch bản cần được giới hạn trong môi trường debug/test, sử dụng dữ liệu tổng hợp và tách khỏi bản phát hành production.

Khi có các thành phần này, bạn có thể giao cho Codex một yêu cầu như sau.

```text
Implement màn hình Order Detail.

Sau khi hoàn thành

- Build app.
- Launch simulator.
- Mở trực tiếp Order Detail.
- Kiểm tra success state.
- Kiểm tra error state.
- Kiểm tra empty state.
- Thu thập screenshot từng trạng thái.
- Đối chiếu với acceptance criteria.
- Fix các vấn đề phát hiện được.
- Báo cáo những phần chưa kiểm chứng.
```

Đây là hướng chuyển Harness Engineering của OpenAI sang môi trường phát triển mobile native.

---

## 6. Feedback Loop — Giúp Harness ngày càng tốt hơn

Đây là phần có giá trị tích lũy lâu dài nhất.

Giả sử hôm nay reviewer phát hiện một lỗi.

> Khi người dùng tìm kiếm liên tục, response của request cũ có thể ghi đè kết quả của request mới.

Quy trình xử lý nên đi qua các bước sau.

```mermaid
flowchart LR
    A[Review Finding] --> B[Phân tích nguyên nhân]
    B --> C[Fix code]
    C --> D[Regression Test]
    D --> E[Cải tiến Harness]
    E --> F[Ngăn lỗi tái diễn]
```

Sau khi fix, bạn có thể sử dụng prompt sau.

```text
Phân tích các review comment trong PR này.

Với mỗi issue, hãy xác định

1. Root cause.
2. Tại sao AI không phát hiện được trước đó?
3. Harness đang thiếu thông tin hoặc công cụ gì?
4. Có thể ngăn lỗi tương tự bằng cách nào?

Phân loại giải pháp

- Update documentation.
- Update AGENTS.md.
- Update existing skill.
- Add regression test.
- Add architecture test.
- Add lint rule.
- Improve verification script.
- Keep as human review responsibility.

Không biến tất cả review comment thành instruction.

Ưu tiên giải pháp nhỏ nhất có khả năng ngăn lỗi
tái diễn và có thể kiểm chứng được.
```

Ví dụ kết quả

| Review finding | Cải tiến Harness |
|---|---|
| Sai business logic | Cập nhật acceptance criteria và test |
| Sai kiến trúc | Architecture test |
| Quên xử lý loading | Reference implementation và test |
| Hardcode string | Lint |
| Race condition | Regression test điều khiển thứ tự response |
| PR quá lớn | Planning skill |
| Quên chạy test | Verification script |
| Tạo abstraction không cần thiết | Review guideline |

Đây là cách để kinh nghiệm của bạn và reviewer chuyển thành tài sản dùng chung của team.

---

## 7. Lộ trình triển khai mình đề xuất cho bạn

Mình sẽ không xây dựng tất cả các thành phần cùng một lúc.

### Tuần 1 — Khảo sát và chuẩn hóa

| Công việc | AI thực hiện | Bạn thực hiện |
|---|---|---|
| Audit codebase | Có | Xác nhận kết quả |
| Audit skill hiện tại | Có | Xác nhận phạm vi |
| Phân tích PR và review comment gần đây | Có, nếu truy cập được | Cung cấp ngữ cảnh |
| Tạo Knowledge Base tối thiểu | Có | Review |
| Chuẩn hóa AGENTS.md | Có | Review |
| Chuẩn hóa lệnh build/test | Có | Xác nhận môi trường |

### Tuần 2 — Chuẩn hóa workflow phát triển

- Xây dựng hoặc cải tiến planning skill.
- Chuẩn hóa Acceptance Criteria dùng chung Android và iOS.
- Tạo quy trình chia PR.
- Chuẩn hóa implementation workflow.
- Tạo independent review workflow.
- Xây dựng verification script.

### Tuần 3 — Tự động hóa kiểm tra chất lượng

- Tổng hợp các lỗi AI thường mắc.
- Thêm regression test.
- Bổ sung architecture test cần thiết.
- Cải tiến lint.
- Tạo cơ chế AI tự sửa lỗi sau verification.

### Tuần 4 — Mobile automation

- Chuẩn hóa cách chạy simulator/emulator.
- Xây dựng test fixtures cho một feature.
- Hỗ trợ mở nhanh màn hình test.
- Thu thập screenshot.
- Thử nghiệm UI automation.
- Đánh giá hiệu quả trước khi mở rộng.

Đây là lộ trình thử nghiệm đề xuất. Thời gian thực tế phụ thuộc vào quy mô và mức độ sẵn sàng của từng repository.

---

## 8. Việc đầu tiên mình khuyên bạn thực hiện ngay hôm nay

Mở Codex trong một trong hai repository Android hoặc iOS mà bạn thường xuyên làm việc nhất.

Chọn một module đã có unit test và thường xuyên phát sinh review comment.

Sau đó sử dụng prompt này.

```text
Bạn là Principal Mobile Engineer và chuyên gia
Harness Engineering cho AI Coding Agents.

Bối cảnh

- Project đang được phát triển bởi con người
  kết hợp với Codex.
- Project đã có CI và unit test.
- Project đã có một số AI skill.
- Team sử dụng nhiều PR nhỏ và human code review.

Vấn đề hiện tại

- Developer mất nhiều thời gian phân tích spec.
- Developer mất thời gian chia task và viết prompt.
- Code do AI tạo ra thường cần review và chỉnh sửa.
- Developer muốn AI có khả năng tự thực hiện và
  tự kiểm chứng công việc nhiều hơn.

Nhiệm vụ

Thực hiện Engineering Harness Audit cho repository này.

Hãy khảo sát

1. Project architecture.
2. Existing documentation.
3. AGENTS.md và các instruction hiện có.
4. Existing AI skills.
5. Development tools.
6. Build và testing workflow.
7. CI/CD verification.
8. Architecture constraints.
9. Khả năng AI tự chạy và kiểm tra ứng dụng.
10. Những điểm AI vẫn cần con người hướng dẫn.

Nếu có dữ liệu, hãy phân tích các thay đổi và review
comment gần đây để tìm những vấn đề lặp lại.

Với mỗi vấn đề, cung cấp

- Current state.
- Evidence.
- Impact.
- Proposed improvement.
- Implementation effort.
- Verification method.
- Priority.

Output mong muốn

1. Current Harness Assessment.
2. Missing Capabilities.
3. Recommended Harness Architecture.
4. Prioritized Improvement Backlog.
5. Đề xuất 3 PR đầu tiên để cải tiến Harness.

Nguyên tắc

- Tận dụng hạ tầng hiện có.
- Không over-engineering.
- Không tự suy diễn thông tin thiếu bằng chứng.
- Phân biệt rõ dữ kiện và giả định.
- Ưu tiên giảm thời gian con người phải can thiệp.
- Chưa thay đổi bất kỳ file nào.

Tôi muốn review kết quả audit trước khi triển khai.
```

Sau khi có kết quả audit, bạn sẽ có cơ sở chính xác hơn để biết mình nên đầu tư vào đâu.

---

## 9. Gợi ý áp dụng cho dự án mobile

Nếu là người chịu trách nhiệm cải thiện năng suất phát triển trong team của bạn, mình sẽ phân bổ ưu tiên ban đầu như sau.

| Hạng mục | Tỷ trọng công sức đề xuất |
|---|---:|
| Automated Verification & Self-correction | 30% |
| Knowledge Base & Architecture | 20% |
| Spec Analysis & Planning Workflow | 20% |
| Coding Rules & Constraints | 15% |
| Mobile Runtime Automation | 10% |
| Feedback Improvement | 5% |

Đây là phân bổ đề xuất ban đầu dựa trên những khó khăn bạn đã mô tả, chưa phải số liệu benchmark.

Bạn đã có skill, CI và unit test. Vì vậy, mình chưa thấy cần thiết phải đầu tư ngay vào việc tạo thêm hàng chục skill hoặc xây dựng hệ thống multi-agent phức tạp.

**Hãy ưu tiên làm cho một Codex Agent có thể thực hiện trọn vẹn một PR từ spec, tự chạy test, tự phát hiện lỗi và tự sửa trước khi chuyển cho bạn review.**

Khi một agent đã làm tốt quy trình đó, việc mở rộng sang nhiều agent chạy song song sẽ có giá trị hơn.

Ở thời điểm hiện tại, mình chưa audit source code thực tế của bạn nên kiến trúc trên là đề xuất ban đầu. Bạn có thể bắt đầu bằng [bộ 5 prompt xây dựng Harness](./Harness-mobile-prompts.md), bao gồm cả bước nghiệm thu Harness bằng một phiên Codex mới.
