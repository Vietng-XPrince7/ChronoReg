---
schema: chronoreg-generated-questions/v1
generated_at: deterministic
generator_version: qa-gen-1.0
seed: 20261127
corpus_fingerprint: 26a90101e915ca60f57c3e1585a65c7243ff2987ac72625d40040f95ad12b894
counts:
  total_accepted: 150
  verified: 147
  rag_gap: 3
  rejected: 5
  abstain: 15
review_status: candidate
---

# Bộ câu hỏi RAG tự sinh (ứng viên, chưa duyệt)

> Tài liệu này được sinh tự động từ các dòng dữ kiện có cấu trúc của ChronoReg RAG và đã qua 8 cổng kiểm định (G1–G8).
> Trạng thái mặc định: `candidate` — tuyệt đối không nạp trực tiếp vào tập huấn luyện LoRA hoặc thay thế benchmark gốc khi chưa qua duyệt độc lập.

## 1. Tóm tắt phân bổ

### Theo nhóm câu hỏi (`category`)

| Nhóm | Tổng số câu | `verified` | `rag_gap` |
| --- | ---: | ---: | ---: |
| `active_rule` | 25 | 25 | 0 |
| `superseded_rule` | 9 | 9 | 0 |
| `temporal_specific` | 101 | 98 | 3 |
| `abstain` | 15 | 15 | 0 |

### Theo chủ đề (`topic`) & Năm mục tiêu (`target_year`)

| Chủ đề | Số câu | Năm áp dụng |
| --- | ---: | --- |
| `ctdt` | 48 | 2022, 2024, 2025, 2026 |
| `diem_chuan` | 23 | 2022, 2023, 2024, 2025, 2026 |
| `hoc_bong` | 7 | 2025 |
| `hoc_phi` | 38 | 2024, 2025, 2026 |
| `lich_hoc` | 12 | 2022, 2023, 2024, 2025, 2026 |
| `ngoai_mien` | 15 | 2026 |
| `quy_che_nckh` | 7 | 2023, 2024, 2025, 2026 |

- **Phân bổ theo năm (không tính `abstain`)**: **2022**: 24 câu · **2023**: 13 câu · **2024**: 29 câu · **2025**: 48 câu · **2026**: 21 câu

## 2. Lỗi RAG phát hiện được (`rag_gap`: 3 câu)

| ID | Câu hỏi | RAG trả lời (`chrono_rag`) | Đáp án chuẩn | Văn bản nguồn |
| --- | --- | --- | --- | --- |
| `GEN_TEM_0005` | Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EMA3110 (Kỹ thuật đường ống) có th... | Năm học 2022-2023: Học phần Kỹ thuật đườngống (EMA3110, 3 TC) | Học phần Kỹ thuật đường ống (mã học phần EMA3110) có khối lượng 3 tín chỉ. | `uet-curriculum-engineering-mechanics-QH-2022-to-2024` |
| `GEN_TEM_0027` | Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ thông t... | Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí khóa QH-2024 CNTT, AI nă... | Theo quy định năm học 2024-2025, ngành Công nghệ thông tin (mã CN1) có mức học phí 40.000.00... | `uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd` |
| `GEN_TEM_0078` | Theo danh mục học phần khóa QH-2022 của UET, môn Động lực học trong công trình với mã học ph... | Năm học 2022-2023: Học phần Độnglực học trongcôngtrình(LT) (EMA3120, 4 TC) | Học phần Động lực học trong công trình (mã học phần EMA3120) có khối lượng 4 tín chỉ. | `uet-curriculum-engineering-mechanics-QH-2022-to-2024` |

## 3. Danh sách câu hỏi đạt chuẩn (150 câu)

<!-- qa:start id=GEN_TEM_0001 -->
### GEN_TEM_0001 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Kiến trúc máy tính với mã học phần INT2212 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Kiến trúc máy tính (mã học phần INT2212) có khối lượng 4 tín chỉ.

```yaml
id: GEN_TEM_0001
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Kiến trúc máy tính với mã học phần INT2212 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Kiến trúc máy tính (mã học phần INT2212) có khối lượng 4 tín chỉ.
key_facts:
- INT2212
- Kiến trúc máy tính
- '4'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần INT2212 (không phải 4 tín chỉ).
source_doc_id: uet-curriculum-agricultural-technology-QH-2022-to-2024
source_clause: Danh mục học phần (INT2212 - Kiến trúc máy tính)
source_sha256: f43bb4a5dc93eead3cbdbe67587942278d633d9b8db25c11ddac12d102a0f3cd
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ nông nghiệp] Danh sách đầy đủ (36 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ nông nghiệp (QH-2022-to-2024): Các học phần tự chọn chuyên ngành (34 môn): Lập trình Python cho nông nghiệp (AGT3101, 3 TC), Lập trình trực quan hóa dữ liệu (AGT3102, 3 TC), Phân tích dữ liệu nông nghiệp (AGT3103, 3 TC), Ứng dụng trí tuệ nhân tạo trong nông nghiệp (AGT3104, 3 TC), Chuyên đề nông nghiệp số (AGT3105, 3 TC), Kỹ thuật đo lường và cảm biến ứng dụng trong nông nghiệp (AGT3018, 3 TC), Vi điều khiển và ứng dụng trong nông nghiệp (AGT3106, 3 TC), Phát triển ứng dụng IoT trong nông nghiệp (AGT3107, 3 TC), Ứng dụng Robotic và Drone trong nông nghiệp (AGT3108, 3 TC), Công nghệ sinh học phân tử (AGT3120, 4 TC), Công nghệ vi sinh nông nghiệp (AGT3121, 4 TC), Công nghệ tế bào động và thực vật (AGT3122, 4 TC), Công nghệ nhân giống cây trồng và vật nuôi (AGT3023, 3 TC), Công nghệ nano trong nông nghiệp (AGT2009, 3 TC), Công nghệ mới trong
  chọn tạo giống cây trồng, vật nuôi (AGT3134, 3 TC), Công nghệ canh tác nấm và cây trồng ngắn ngày (AGT3130, 3 TC), Nghiên cứu phát triển sản phẩm (AGT3135, 3 TC), Tin sinh học nông nghiệp (AGT3112, 2 TC), Quản trị sản xuất và logistics trong nông nghiệp (AGT2012, 3 TC), Công nghệ sau thu hoạch (AGT3016, 3 TC), Quản lý và kiểm nghiệm chất lượng an toàn nông sản và thực phẩm. (AGT3117, 3 TC), Thiết kế, quản lý và vận hành các hệ thống thiết bị nông nghiệp (AGT3025, 3 TC), Marketing trong nông nghiệp (AGT3026, 3 TC), Tiếng Anh chuyên ngành (AGT3128, 3 TC), Các vấn đề hiện đại trong công nghệ nông nghiệp (AGT3129, 3 TC), Kiểm soát ô nhiễm trong sản xuất nông nghiệp (AGT3032, 3 TC), Quản lý quy trình sản xuất nông nghiệp (AGT3109, 3 TC), GIS và viễn thám trong nông nghiệp (AGT3110, 3 TC), Kiến trúc máy tính (INT2212, 4 TC), Mạng máy tính (INT2213, 4 TC), Lập trình hướng đối tượng (INT2204, 3 TC), Lập trình nâng cao (INT2215, 4 TC), Cấu trúc dữ liệu và giải thuật (INT2210, 4 TC), Trí tuệ nhân
  tạo (INT3401, 3 TC) ; Khối kiến thức bổ trợ tự chọn (2 môn): Kỹ năng khởi nghiệp (UET1002, 2 TC), Đồ án tốt nghiệp (AGT4000, 10 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-ctdt-cong-nghe-thong-tin-chat-luong-cao-tkb
  - uet-ctdt-cong-nghe-thong-tin-dinh-huong-thi-truong-nhat-ban-tkb
  - uet-ctdt-cong-nghe-thong-tin-tkb
  - uet-ctdt-he-thong-thong-tin-tkb
  - uet-ctdt-khoa-hoc-may-tinh-tkb
  - uet-ctdt-mang-may-tinh-va-truyen-thong-du-lieu-tkb
  - uet-curriculum-agricultural-technology-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Kiến trúc máy tính (INT2212, 4 TC)'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0002 -->
### GEN_TEM_0002 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AGT4000 (Đồ án tốt nghiệp) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Đồ án tốt nghiệp (mã học phần AGT4000) có khối lượng 10 tín chỉ.

```yaml
id: GEN_TEM_0002
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AGT4000 (Đồ án tốt nghiệp) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Đồ án tốt nghiệp (mã học phần AGT4000) có khối lượng 10 tín chỉ.
key_facts:
- AGT4000
- Đồ án tốt nghiệp
- '10'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần AGT4000 (không phải 10 tín chỉ).
source_doc_id: uet-curriculum-agricultural-technology-QH-2022-to-2024
source_clause: Danh mục học phần (AGT4000 - Đồ án tốt nghiệp)
source_sha256: f43bb4a5dc93eead3cbdbe67587942278d633d9b8db25c11ddac12d102a0f3cd
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ nông nghiệp] Danh sách đầy đủ (36 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ nông nghiệp (QH-2022-to-2024): Các học phần tự chọn chuyên ngành (34 môn): Lập trình Python cho nông nghiệp (AGT3101, 3 TC), Lập trình trực quan hóa dữ liệu (AGT3102, 3 TC), Phân tích dữ liệu nông nghiệp (AGT3103, 3 TC), Ứng dụng trí tuệ nhân tạo trong nông nghiệp (AGT3104, 3 TC), Chuyên đề nông nghiệp số (AGT3105, 3 TC), Kỹ thuật đo lường và cảm biến ứng dụng trong nông nghiệp (AGT3018, 3 TC), Vi điều khiển và ứng dụng trong nông nghiệp (AGT3106, 3 TC), Phát triển ứng dụng IoT trong nông nghiệp (AGT3107, 3 TC), Ứng dụng Robotic và Drone trong nông nghiệp (AGT3108, 3 TC), Công nghệ sinh học phân tử (AGT3120, 4 TC), Công nghệ vi sinh nông nghiệp (AGT3121, 4 TC), Công nghệ tế bào động và thực vật (AGT3122, 4 TC), Công nghệ nhân giống cây trồng và vật nuôi (AGT3023, 3 TC), Công nghệ nano trong nông nghiệp (AGT2009, 3 TC), Công nghệ mới trong
  chọn tạo giống cây trồng, vật nuôi (AGT3134, 3 TC), Công nghệ canh tác nấm và cây trồng ngắn ngày (AGT3130, 3 TC), Nghiên cứu phát triển sản phẩm (AGT3135, 3 TC), Tin sinh học nông nghiệp (AGT3112, 2 TC), Quản trị sản xuất và logistics trong nông nghiệp (AGT2012, 3 TC), Công nghệ sau thu hoạch (AGT3016, 3 TC), Quản lý và kiểm nghiệm chất lượng an toàn nông sản và thực phẩm. (AGT3117, 3 TC), Thiết kế, quản lý và vận hành các hệ thống thiết bị nông nghiệp (AGT3025, 3 TC), Marketing trong nông nghiệp (AGT3026, 3 TC), Tiếng Anh chuyên ngành (AGT3128, 3 TC), Các vấn đề hiện đại trong công nghệ nông nghiệp (AGT3129, 3 TC), Kiểm soát ô nhiễm trong sản xuất nông nghiệp (AGT3032, 3 TC), Quản lý quy trình sản xuất nông nghiệp (AGT3109, 3 TC), GIS và viễn thám trong nông nghiệp (AGT3110, 3 TC), Kiến trúc máy tính (INT2212, 4 TC), Mạng máy tính (INT2213, 4 TC), Lập trình hướng đối tượng (INT2204, 3 TC), Lập trình nâng cao (INT2215, 4 TC), Cấu trúc dữ liệu và giải thuật (INT2210, 4 TC), Trí tuệ nhân
  tạo (INT3401, 3 TC) ; Khối kiến thức bổ trợ tự chọn (2 môn): Kỹ năng khởi nghiệp (UET1002, 2 TC), Đồ án tốt nghiệp (AGT4000, 10 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-agricultural-technology-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Đồ án tốt nghiệp (AGT4000, 10 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0003 -->
### GEN_TEM_0003 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EPN2025 (Kỹ thuật màng mỏng và công nghệ nano) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Kỹ thuật màng mỏng và công nghệ nano (mã học phần EPN2025) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0003
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EPN2025 (Kỹ thuật màng mỏng và công nghệ nano) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Kỹ thuật màng mỏng và công nghệ nano (mã học phần EPN2025) có khối lượng 3 tín chỉ.
key_facts:
- EPN2025
- Kỹ thuật màng mỏng và công nghệ nano
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EPN2025 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-engineering-physics-QH-2022-to-2024
source_clause: Danh mục học phần (EPN2025 - Kỹ thuật màng mỏng và công nghệ nano)
source_sha256: c022845d2972231924f7b9af0013b17369b4ef8f4e696235b9b15d7d2fdef05c
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EPN2025 | Học phần *(ghi bằng tiếng Việt và t: Kỹ thuật màng mỏng và công nghệ nano *Thin Films Techniques and Nanotechnology* | Số tín chỉ: 3 tín chỉ | Số tín chỉ: 30 tín chỉ | Mã số học phần tiên quyết: 15 | EPN2029'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-engineering-physics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Kỹ thuật màng mỏng và công nghệ nano (EPN2025, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0004 -->
### GEN_TEM_0004 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Thiết kế, tích hợp vệ tinh nhỏ và đồ án với mã học phần AER3028 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Thiết kế, tích hợp vệ tinh nhỏ và đồ án (mã học phần AER3028) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0004
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Thiết kế, tích hợp vệ tinh nhỏ và đồ án với mã học phần AER3028 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Thiết kế, tích hợp vệ tinh nhỏ và đồ án (mã học phần AER3028) có khối lượng 3 tín chỉ.
key_facts:
- AER3028
- Thiết kế, tích hợp vệ tinh nhỏ và đồ án
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần AER3028 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-space-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (AER3028 - Thiết kế, tích hợp vệ tinh nhỏ và đồ án)
source_sha256: ffcd83ac90e92b2b33145e50d19548e4f6e7fe8639f85e9f7d2b6911d40797b1
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ hàng không vũ trụ] Danh sách đầy đủ (48 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ hàng không vũ trụ (QH-2022-to-2024): Các học phần tự chọn chuyên ngành (48 môn): Kỹ năng khởi nghiệp (UET1002, 2 TC), Hệ sinh thái ứng dụng (AER3052, 2 TC), Khoa học đo lường, chuẩn hóa và xác thực (AER3053, 3 TC), Công nghệ phần mềm (INT2208, 3 TC), Nguyên lý quản trị kinh doanh (BSA2103, 3 TC), Kinh tế vi mô (INE1050, 3 TC), Lập trình hướng đối tượng (INT2204, 3 TC), Lập trình nhúng và thời gian thực (INT3108, 3 TC), Phát triển hệ thống nhúng bảo mật (AER3017, 3 TC), Hệ thống vi xử lý (ELT3048, 3 TC), Truyền thông số và mã hóa (ELT3057, 3 TC), Thiết kế hệ thống máy tính nhúng (ELT3069, 3 TC), Kỹ thuật điện từ (ELT2036, 3 TC), Kỹ thuật cao tần (ELT3060, 3 TC), Kỹ thuật Anten (ELT3189, 3 TC), Nguyên lý Rada (AER3019, 3 TC), Mạng truyền dữ liệu (AER3020, 3 TC), Truyền thông vệ tinh (ELT3098, 3 TC), Cơ sở trí tuệ nhân tạo (AIT2004, 3
  TC), Thiết kế UAV (AER3054, 3 TC), Động lực học bay và điều khiển (AER3023, 3 TC), Nguyên lý máy (AER3044, 3 TC), Công nghệ chế tạo, CAM và CNC (AER3024, 3 TC), Kỹ thuật mô hình và mô phỏng thiết bị bay (AER3025, 3 TC), Kiểm tra và bảo dưỡng máy bay (AER3026, 3 TC), Cơ học quỹ đạo bay (EMA3014, 3 TC), Vật liệu Hàng không (AER3036, 3 TC), Mô phỏng, phân tích và điều khiển hệ thống động lực học (AER3029, 3 TC), Hệ thống Điều khiển điện thủy khí (AER3041, 3 TC), Điều khiển tự động bay cho UAV (AER3042, 3 TC), Hệ thống Điều khiển nhúng (EMA3134, 3 TC), Phân tích dữ liệu và nhận dạng hệ thống (AER3034, 3 TC), Nguyên lý Định vị và dẫn đường Thiết bị hàng không (AER3035, 3 TC), Nhập môn viễn thám (AER3015, 3 TC), Nhập môn Hệ thống thông tin địa lý (AER3006, 3 TC), Xử lý ảnh viễn thám (AER3007, 3 TC), Phân tích dữ liệu không gian (AER3008, 3 TC), Tính toán lớn trên dữ liệu không gian (AER3010, 3 TC), Cơ sở dữ liệu không gian (AER3011, 3 TC), Hạ tầng thông tin không gian (AER3013, 3 TC), Các vấn
  đề hiện đại trong Viễn thám và GIS (AER3014, 3 TC), Thử nghiệm kết cấu thiết bị không gian (EMA3048, 3 TC), Cảm biến, điều khiển vệ tinh và đồ án (AER3027, 3 TC), Thiết kế, tích hợp vệ tinh nhỏ và đồ án (AER3028, 3 TC), Dự án thực tế (AER4001, 5 TC), Thực tập tốt nghiệp (AER4002, 3 TC), Đồ án tốt nghiệp (AER4050, 10 TC), Tiểu luận tốt nghiệp (AER4051, 4 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-space-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Thiết kế, tích hợp vệ tinh nhỏ và đồ án (AER3028, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0005 -->
### GEN_TEM_0005 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EMA3110 (Kỹ thuật đường ống) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Kỹ thuật đường ống (mã học phần EMA3110) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0005
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EMA3110 (Kỹ thuật đường ống) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Kỹ thuật đường ống (mã học phần EMA3110) có khối lượng 3 tín chỉ.
key_facts:
- EMA3110
- Kỹ thuật đường ống
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EMA3110 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-engineering-mechanics-QH-2022-to-2024
source_clause: Danh mục học phần (EMA3110 - Kỹ thuật đường ống)
source_sha256: f7ab77134e852b58c185a332582d78bcc4327f8b91f5029ce37638cd8b4986fa
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EMA3110 | Học phần: Kỹ thuật đường ống *Pipelines Engineering* | Số tín chỉ: 3 tín chỉ | Số tín chỉ: 39 tín chỉ | Mã số học phần tiên quyết: 6 | EMA2008 EMA2012'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: rag_gap
  key_fact_score: 0.6667
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-ctdt-co-hoc-ky-thuat-tkb
  - uet-curriculum-engineering-mechanics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Kỹ thuật đườngống (EMA3110, 3 TC)'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0006 -->
### GEN_TEM_0006 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EET3006 (Đồ án hệ thống quang điện) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Đồ án hệ thống quang điện (mã học phần EET3006) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0006
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EET3006 (Đồ án hệ thống quang điện) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Đồ án hệ thống quang điện (mã học phần EET3006) có khối lượng 2 tín chỉ.
key_facts:
- EET3006
- Đồ án hệ thống quang điện
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EET3006 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-energy-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (EET3006 - Đồ án hệ thống quang điện)
source_sha256: 80ac791ed4e522b9521433640cc39554d73b22159995f36897a50a6575307064
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EET3006 | Học phần (*ghi bằng tiếng Việt và t: Đồ án hệ thống quang điện *Project in Solar Photovoltaic Systems* | Số tín chỉ: 2 tín chỉ | 30 | EET3005'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-energy-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Đồ án hệ thống quang điện (EET3006, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0007 -->
### GEN_TEM_0007 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Vật lý đại cương 2 với mã học phần EPN1096 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Vật lý đại cương 2 (mã học phần EPN1096) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0007
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Vật lý đại cương 2 với mã học phần EPN1096 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Vật lý đại cương 2 (mã học phần EPN1096) có khối lượng 2 tín chỉ.
key_facts:
- EPN1096
- Vật lý đại cương 2
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EPN1096 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-agricultural-technology-QH-2022-to-2024
source_clause: Danh mục học phần (EPN1096 - Vật lý đại cương 2)
source_sha256: f43bb4a5dc93eead3cbdbe67587942278d633d9b8db25c11ddac12d102a0f3cd
evidence_quote: '[Về mức tự chủ và trách nhiệm PLO11. Tuân thủ pháp luật, giữ gìn đạo đức nghề nghiệp, có trách n] 16 | EPN1096 | Vật lý đại cương 2 | 3 | 2 | 2 | 2 | 2'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-ctdt-hoc-phan-dai-cuong-tkb
  - uet-curriculum-agricultural-technology-QH-2022-to-2024
  - uet-curriculum-artificial-intelligence-QH-2022-to-2024-original
  - uet-curriculum-artificial-intelligence-QH-2022-to-2024-updated
  - uet-curriculum-civil-engineering-QH-2022-to-2024
  - uet-curriculum-control-and-automation-QH-2022-to-2024
  - uet-curriculum-energy-engineering-QH-2022-to-2024
  - uet-curriculum-engineering-mechanics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Vật lý đại cương 2 (EPN1096, 2 TC)'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0008 -->
### GEN_TEM_0008 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AER3007 (Xử lý ảnh viễn thám) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Xử lý ảnh viễn thám (mã học phần AER3007) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0008
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AER3007 (Xử lý ảnh viễn thám) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Xử lý ảnh viễn thám (mã học phần AER3007) có khối lượng 3 tín chỉ.
key_facts:
- AER3007
- Xử lý ảnh viễn thám
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần AER3007 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-space-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (AER3007 - Xử lý ảnh viễn thám)
source_sha256: ffcd83ac90e92b2b33145e50d19548e4f6e7fe8639f85e9f7d2b6911d40797b1
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ hàng không vũ trụ] Danh sách đầy đủ (48 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ hàng không vũ trụ (QH-2022-to-2024): Các học phần tự chọn chuyên ngành (48 môn): Kỹ năng khởi nghiệp (UET1002, 2 TC), Hệ sinh thái ứng dụng (AER3052, 2 TC), Khoa học đo lường, chuẩn hóa và xác thực (AER3053, 3 TC), Công nghệ phần mềm (INT2208, 3 TC), Nguyên lý quản trị kinh doanh (BSA2103, 3 TC), Kinh tế vi mô (INE1050, 3 TC), Lập trình hướng đối tượng (INT2204, 3 TC), Lập trình nhúng và thời gian thực (INT3108, 3 TC), Phát triển hệ thống nhúng bảo mật (AER3017, 3 TC), Hệ thống vi xử lý (ELT3048, 3 TC), Truyền thông số và mã hóa (ELT3057, 3 TC), Thiết kế hệ thống máy tính nhúng (ELT3069, 3 TC), Kỹ thuật điện từ (ELT2036, 3 TC), Kỹ thuật cao tần (ELT3060, 3 TC), Kỹ thuật Anten (ELT3189, 3 TC), Nguyên lý Rada (AER3019, 3 TC), Mạng truyền dữ liệu (AER3020, 3 TC), Truyền thông vệ tinh (ELT3098, 3 TC), Cơ sở trí tuệ nhân tạo (AIT2004, 3
  TC), Thiết kế UAV (AER3054, 3 TC), Động lực học bay và điều khiển (AER3023, 3 TC), Nguyên lý máy (AER3044, 3 TC), Công nghệ chế tạo, CAM và CNC (AER3024, 3 TC), Kỹ thuật mô hình và mô phỏng thiết bị bay (AER3025, 3 TC), Kiểm tra và bảo dưỡng máy bay (AER3026, 3 TC), Cơ học quỹ đạo bay (EMA3014, 3 TC), Vật liệu Hàng không (AER3036, 3 TC), Mô phỏng, phân tích và điều khiển hệ thống động lực học (AER3029, 3 TC), Hệ thống Điều khiển điện thủy khí (AER3041, 3 TC), Điều khiển tự động bay cho UAV (AER3042, 3 TC), Hệ thống Điều khiển nhúng (EMA3134, 3 TC), Phân tích dữ liệu và nhận dạng hệ thống (AER3034, 3 TC), Nguyên lý Định vị và dẫn đường Thiết bị hàng không (AER3035, 3 TC), Nhập môn viễn thám (AER3015, 3 TC), Nhập môn Hệ thống thông tin địa lý (AER3006, 3 TC), Xử lý ảnh viễn thám (AER3007, 3 TC), Phân tích dữ liệu không gian (AER3008, 3 TC), Tính toán lớn trên dữ liệu không gian (AER3010, 3 TC), Cơ sở dữ liệu không gian (AER3011, 3 TC), Hạ tầng thông tin không gian (AER3013, 3 TC), Các vấn
  đề hiện đại trong Viễn thám và GIS (AER3014, 3 TC), Thử nghiệm kết cấu thiết bị không gian (EMA3048, 3 TC), Cảm biến, điều khiển vệ tinh và đồ án (AER3027, 3 TC), Thiết kế, tích hợp vệ tinh nhỏ và đồ án (AER3028, 3 TC), Dự án thực tế (AER4001, 5 TC), Thực tập tốt nghiệp (AER4002, 3 TC), Đồ án tốt nghiệp (AER4050, 10 TC), Tiểu luận tốt nghiệp (AER4051, 4 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-space-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Xử lý ảnh viễn thám (AER3007, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0009 -->
### GEN_TEM_0009 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EET2021 (Thực tập kỹ thuật năng lượng 1) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Thực tập kỹ thuật năng lượng 1 (mã học phần EET2021) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0009
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EET2021 (Thực tập kỹ thuật năng lượng 1) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Thực tập kỹ thuật năng lượng 1 (mã học phần EET2021) có khối lượng 3 tín chỉ.
key_facts:
- EET2021
- Thực tập kỹ thuật năng lượng 1
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EET2021 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-energy-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (EET2021 - Thực tập kỹ thuật năng lượng 1)
source_sha256: 80ac791ed4e522b9521433640cc39554d73b22159995f36897a50a6575307064
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EET2021 | Học phần (*ghi bằng tiếng Việt và t: Thực tập kỹ thuật năng lượng 1 *Energy EngineeringInternship 1* | Số tín chỉ: 3 tín chỉ | Số tín chỉ: 5 tín chỉ | Mã số học phần tiên quyết: 35 | 5 | EET2028'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-energy-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Thực tập kỹ thuật năng lượng 1 (EET2021, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0010 -->
### GEN_TEM_0010 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Công nghệ chế tạo máy với mã học phần EMA3005E được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Công nghệ chế tạo máy (mã học phần EMA3005E) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0010
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Công nghệ chế tạo máy với mã học phần EMA3005E được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Công nghệ chế tạo máy (mã học phần EMA3005E) có khối lượng 3 tín chỉ.
key_facts:
- EMA3005E
- Công nghệ chế tạo máy
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EMA3005E (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-mechatronics-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (EMA3005E - Công nghệ chế tạo máy)
source_sha256: 163a8e8c019acef3452b3fe2913e9f5031e3072ab9227be588c04380f95067c9
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EMA3005E | Học phần: Công nghệ chế tạo máy *Machinery Manufacturing Technology* | Số tín chỉ: 3 tín chỉ | Số tín chỉ: 39 tín chỉ | Mã số học phần tiên quyết: 6 | EMA2022E'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-mechatronics-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Công nghệ chế tạo máy (EMA3005E, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0011 -->
### GEN_TEM_0011 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EPN3073 (Thực hành chuyên đề các phương pháp tính trong Vật lý) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Thực hành chuyên đề các phương pháp tính trong Vật lý (mã học phần EPN3073) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0011
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EPN3073 (Thực hành chuyên đề các phương pháp tính trong Vật lý) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Thực hành chuyên đề các phương pháp tính trong Vật lý (mã học phần EPN3073) có khối lượng 2 tín chỉ.
key_facts:
- EPN3073
- Thực hành chuyên đề các phương pháp tính trong Vật lý
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EPN3073 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-engineering-physics-QH-2022-to-2024
source_clause: Danh mục học phần (EPN3073 - Thực hành chuyên đề các phương pháp tính trong Vật lý)
source_sha256: c022845d2972231924f7b9af0013b17369b4ef8f4e696235b9b15d7d2fdef05c
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Vật lý kỹ thuật] Danh sách đầy đủ (21 học phần) các môn học tự chọn và bổ trợ ngành Vật lý kỹ thuật (QH-2022-to-2024): Các học phần tự chọn chuyên ngành (17 môn): Thiết bị quang tử (EPN3024, 2 TC), Quang phi tuyến (EPN3016, 2 TC), Quang tử nano (EPN3020, 2 TC), Chiếu sáng rắn (EPN3034, 2 TC), Vật liệu quang tử hữu cơ nano (EPN3038, 2 TC), Quang tử học lý thuyết (EPN3019, 2 TC), Polyme dẫn (EPN3040, 2 TC), Các vật liệu polymer chức năng cấu trúc nano (EPN3009, 2 TC), Vật liệu từ thế hệ mới (EPN3067, 2 TC), Vật liệu gốm kỹ thuật (EPN3052, 2 TC), Kỹ thuật bảo vệ vật liệu và ứng dụng (EPN3053, 2 TC), Kỹ thuật nano trong chế tạo xúc tác công nghiệp (EPN3054, 2 TC), Công nghệ chế tạo pin mặt trời (EPN3055, 2 TC), Lý thuyết nhóm và biểu diễn nhóm (EPN3015, 2 TC), Quang phổ phân tử (EPN3068, 2 TC), Lý thuyết vật liệu từ (EPN3071, 2 TC), Thực hành chuyên đề các phương pháp tính trong Vật lý (EPN3073, 2 TC) ; Khối kiến thức bổ trợ tự chọn (4 môn):
  Vật lý hiện đại (PHY1105, 2 TC), Đo lường và tự động hóa các hệ thống năng lượng (EET2012, 2 TC), Khoa học quản lý đại cương (MNS1052, 2 TC), Đồ họa kỹ thuật (EET2020, 2 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-engineering-physics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Thực hành chuyên đề các phương pháp tính trong Vật lý (EPN3073, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0012 -->
### GEN_TEM_0012 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AIT2005 (Cơ sở toán học của trí tuệ nhân tạo) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Cơ sở toán học của trí tuệ nhân tạo (mã học phần AIT2005) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0012
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AIT2005 (Cơ sở toán học của trí tuệ nhân tạo) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Cơ sở toán học của trí tuệ nhân tạo (mã học phần AIT2005) có khối lượng 3 tín chỉ.
key_facts:
- AIT2005
- Cơ sở toán học của trí tuệ nhân tạo
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần AIT2005 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-artificial-intelligence-QH-2022-to-2024-updated
source_clause: Danh mục học phần (AIT2005 - Cơ sở toán học của trí tuệ nhân tạo)
source_sha256: 4aa973f460daa0606d458ed43272f3583d8089c7b3019f615b35ae885cee0549
evidence_quote: '[Tổng hợp các môn học / học phần ngành Trí tuệ nhân tạo] Chương trình đào tạo ngành Trí tuệ nhân tạo (QH-2022-to-2024-updated) gồm các môn học / học phần chuyên ngành tiêu biểu: Tin học cơ sở (INT1009, 3 TC), Nhập môn lập trình (INT1008, 3 TC), Tín hiệu và hệ thống (ELT2035, 3 TC), Cấu trúc dữ liệu và giải thuật (INT2210, 4 TC), Giới thiệu về trí tuệ nhân tạo (AIT1002, 2 TC), Cơ sở toán học của trí tuệ nhân tạo (AIT2005, 3 TC), Cơ sở hệ thống máy tính (AIT2002, 3 TC), Lập trình xử lý dữ liệu (AIT2006, 3 TC), Lập trình hướng đối tượng (INT2204, 3 TC), Cơ sở dữ liệu (INT2211, 4 TC), Công nghệ phần mềm (INT2208, 3 TC), Cơ sở trí tuệ nhân tạo (AIT2004, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-artificial-intelligence-QH-2022-to-2024-updated
  rag_answer: 'Năm học 2022-2023: Học phần Cơ sở toán học của trí tuệ nhân tạo (AIT2005, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0013 -->
### GEN_TEM_0013 · temporal_specific · quy_che_nckh · 2023
**Câu hỏi:** Văn bản 'ĐỊNH MỨC HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP, NĂM HỌC 2023-2024 (Kèm theo Quyết định số: 1388 /QĐ-ĐHCN ngày 21 tháng 12 năm 2023 của Hiệu trưởng Trường Đại học Công nghệ)' áp dụng cho năm học 2023-2024 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'ĐỊNH MỨC HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP, NĂM HỌC 2023-2024 (Kèm theo Quyết định số: 1388 /QĐ-ĐHCN ngày 21 tháng 12 năm 2023 của Hiệu trưởng Trường Đại học Công nghệ)' (năm học 2023-2024) được ban hành kèm theo số hiệu 1388/QĐ-ĐHCN.

```yaml
id: GEN_TEM_0013
category: temporal_specific
topic: quy_che_nckh
target_year: 2023
question: 'Văn bản ''ĐỊNH MỨC HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP, NĂM HỌC 2023-2024 (Kèm theo Quyết định số: 1388 /QĐ-ĐHCN ngày 21 tháng 12 năm 2023 của Hiệu trưởng Trường Đại học Công nghệ)'' áp dụng cho năm học 2023-2024 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?'
ground_truth_answer: 'Văn bản ''ĐỊNH MỨC HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP, NĂM HỌC 2023-2024 (Kèm theo Quyết định số: 1388 /QĐ-ĐHCN ngày 21 tháng 12 năm 2023 của Hiệu trưởng Trường Đại học Công nghệ)'' (năm học 2023-2024) được ban hành kèm theo số hiệu 1388/QĐ-ĐHCN.'
key_facts:
- 1388/QĐ-ĐHCN
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 1388/QĐ-ĐHCN.
source_doc_id: uet-2023-dinh-muc-hoc-bong-kkht-2023-eca6067120
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: 3f810dc0ac46bfccaa177a75cd2850aa5887fa49b0b56bad56f7b8b538bb3922
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 1388/QĐ-ĐHCN, 2014/TT-BGDĐT ban hành ngày 21/12/2023'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2023-dinh-muc-hoc-bong-kkht-2023-eca6067120
  rag_answer: 'Năm học 2023-2024 (quy định thời điểm trước đây): ĐẠI HỌC QUỐC GIA HÀ NỘI TRƯỜNG ĐẠI HỌC CÔNG NGHỆ CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM Độc lập - Tự do - Hạnh phúc ĐỊNH MỨC HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP, NĂM HỌC 2023-2024 (Kèm theo Quyết định số: 1388/QĐ-ĐHCN ngày 21 tháng 12 năm 2023 (21/12/2023, 21/12/2023) của Hiệu trưởng Trường Đại học Công nghệ) ; [Thông '
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0014 -->
### GEN_TEM_0014 · temporal_specific · lich_hoc · 2023
**Câu hỏi:** Theo kế hoạch học tập năm học 2023-2024 của UET, Học kỳ I diễn ra từ ngày nào đến ngày nào?

**Đáp án chuẩn:** Trong năm học 2023-2024, Học kỳ I bắt đầu từ ngày 28/08/2023 đến ngày 28/01/2024.

```yaml
id: GEN_TEM_0014
category: temporal_specific
topic: lich_hoc
target_year: 2023
question: Theo kế hoạch học tập năm học 2023-2024 của UET, Học kỳ I diễn ra từ ngày nào đến ngày nào?
ground_truth_answer: Trong năm học 2023-2024, Học kỳ I bắt đầu từ ngày 28/08/2023 đến ngày 28/01/2024.
key_facts:
- 28/08/2023
- 28/01/2024
outdated_trap_answer: Nhầm mốc ngày bắt đầu/kết thúc Học kỳ I của năm học khác không phải 2023-2024.
source_doc_id: uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
source_clause: Kế hoạch thời gian Học kỳ I năm học 2023-2024
source_sha256: 933815610cf7a03554795a912667443d3984d96fde1a1bba592560215b2f086c
evidence_quote: '[Tổng hợp Học kỳ I 2023-2024] Học kỳ I 2023-2024 chính thức bắt đầu từ ngày 28/08/2023 và kết thúc vào ngày 28/01/2024 (kéo dài 22 tuần).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
  rag_answer: 'Năm học 2023-2024 (quy định thời điểm trước đây): [Tổng hợp Học kỳ I 2023-2024] Học kỳ I 2023-2024 chính thức bắt đầu từ ngày 28/08/2023 và kết thúc vào ngày 28/01/2024 (kéo dài 22 tuần). ; ĐẠI HỌC QUỐC GIA HÀ NỘI TRƯỜNG ĐẠI HỌC CÔNG NGHỆ CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM Độc lập - Tự do - Hạnh phúc Số: 456/KH-ĐHCN Hà Nội, ngày 05/09/2023 (5/9/2023) KẾ HOẠC'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0015 -->
### GEN_TEM_0015 · temporal_specific · lich_hoc · 2023
**Câu hỏi:** Theo kế hoạch học tập năm học 2023-2024 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?

**Đáp án chuẩn:** Theo kế hoạch học tập năm học 2023-2024, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 05/02–11/02/2024.

```yaml
id: GEN_TEM_0015
category: temporal_specific
topic: lich_hoc
target_year: 2023
question: Theo kế hoạch học tập năm học 2023-2024 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?
ground_truth_answer: Theo kế hoạch học tập năm học 2023-2024, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 05/02–11/02/2024.
key_facts:
- 05/02–11/02/2024
outdated_trap_answer: Nhầm lịch nghỉ Tết Âm lịch của năm học khác không phải năm học 2023-2024.
source_doc_id: uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
source_clause: Lịch nghỉ Tết Nguyên đán năm học 2023-2024
source_sha256: 933815610cf7a03554795a912667443d3984d96fde1a1bba592560215b2f086c
evidence_quote: '[Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 05/02–11/02/2024, 12/02–18/02/2024.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
  rag_answer: 'Năm học 2023-2024 (quy định thời điểm trước đây): [Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 05/02–11/02/2024, 12/02–18/02/2024. ; ĐẠI HỌC QUỐC GIA HÀ NỘI TRƯỜNG ĐẠI HỌC CÔNG NGHỆ CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM Độc lập - Tự do - Hạnh phúc Số: 456/KH-ĐHCN Hà Nội, ngày 05/09/2023 (5/9/2023) KẾ HOẠCH H'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0016 -->
### GEN_TEM_0016 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Năm 2023, ngành Kỹ thuật năng lượng (CN13) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật năng lượng (mã xét tuyển CN13) là 23.8 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0016
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Năm 2023, ngành Kỹ thuật năng lượng (CN13) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật năng lượng (mã xét tuyển CN13) là 23.8 điểm (thang điểm 30).
key_facts:
- Kỹ thuật năng lượng
- CN13
- '23.8'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 22 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN13
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Kỹ thuật năng lượng (mã xét tuyển CN13): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 23.8 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Kỹ thuật năng lượng (mã xét tuyển CN13): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 23.8 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0017 -->
### GEN_TEM_0017 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Năm 2023, ngành Công nghệ kỹ thuật điện tử – viễn thông (CN9) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật điện tử – viễn thông (mã xét tuyển CN9) là 25.15 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0017
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Năm 2023, ngành Công nghệ kỹ thuật điện tử – viễn thông (CN9) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật điện tử – viễn thông (mã xét tuyển CN9) là 25.15 điểm (thang điểm 30).
key_facts:
- Công nghệ kỹ thuật điện tử – viễn thông
- CN9
- '25.15'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 23 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN9
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ kỹ thuật điện tử – viễn thông (mã xét tuyển CN9): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 25.15 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ kỹ thuật điện tử – viễn thông (mã xét tuyển CN9): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 25.15 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0018 -->
### GEN_TEM_0018 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Năm 2023, ngành Công nghệ kỹ thuật cơ điện tử (CN6) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật cơ điện tử (mã xét tuyển CN6) là 25 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0018
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Năm 2023, ngành Công nghệ kỹ thuật cơ điện tử (CN6) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật cơ điện tử (mã xét tuyển CN6) là 25 điểm (thang điểm 30).
key_facts:
- Công nghệ kỹ thuật cơ điện tử
- CN6
- '25'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 23 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN6
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ kỹ thuật cơ điện tử (mã xét tuyển CN6): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 25 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ kỹ thuật cơ điện tử (mã xét tuyển CN6): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 25 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0019 -->
### GEN_TEM_0019 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) năm 2023 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15) là 26.25 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0019
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) năm 2023 của UET là bao nhiêu?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15) là 26.25 điểm (thang điểm 30).
key_facts:
- Mạng máy tính và truyền thông dữ liệu
- CN15
- '26.25'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 24 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN15
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 26.25 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 26.25 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0020 -->
### GEN_TEM_0020 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Năm 2023, ngành Kỹ thuật Robot (CN17) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật Robot (mã xét tuyển CN17) là 25.35 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0020
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Năm 2023, ngành Kỹ thuật Robot (CN17) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật Robot (mã xét tuyển CN17) là 25.35 điểm (thang điểm 30).
key_facts:
- Kỹ thuật Robot
- CN17
- '25.35'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 23 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN17
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Kỹ thuật Robot (mã xét tuyển CN17): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 25.35 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Kỹ thuật Robot (mã xét tuyển CN17): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 25.35 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0021 -->
### GEN_TEM_0021 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ nông nghiệp (mã CN10) năm 2023 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ nông nghiệp (mã xét tuyển CN10) là 22 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0021
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ nông nghiệp (mã CN10) năm 2023 của UET là bao nhiêu?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ nông nghiệp (mã xét tuyển CN10) là 22 điểm (thang điểm 30).
key_facts:
- Công nghệ nông nghiệp
- CN10
- '22'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2024 là 22,50 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN10
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ nông nghiệp (mã xét tuyển CN10): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 22 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ nông nghiệp (mã xét tuyển CN10): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 22 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0022 -->
### GEN_TEM_0022 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ thông tin định hướng thị trường Nhật Bản (mã CN16) năm 2023 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ thông tin định hướng thị trường Nhật Bản (mã xét tuyển CN16) là 27.5 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0022
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ thông tin định hướng thị trường Nhật Bản (mã CN16) năm 2023 của UET là bao nhiêu?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ thông tin định hướng thị trường Nhật Bản (mã xét tuyển CN16) là 27.5 điểm (thang điểm 30).
key_facts:
- Công nghệ thông tin định hướng thị trường Nhật Bản
- CN16
- '27.5'
outdated_trap_answer: Nhầm điểm chuẩn của ngành khác trong kỳ tuyển sinh năm 2023.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN16
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ thông tin định hướng thị trường Nhật Bản (mã xét tuyển CN16): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 27.5 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ thông tin định hướng thị trường Nhật Bản (mã xét tuyển CN16): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 27.5 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0023 -->
### GEN_TEM_0023 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Năm 2023, ngành Công nghệ kỹ thuật xây dựng (CN5) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5) là 23.1 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0023
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Năm 2023, ngành Công nghệ kỹ thuật xây dựng (CN5) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5) là 23.1 điểm (thang điểm 30).
key_facts:
- Công nghệ kỹ thuật xây dựng
- CN5
- '23.1'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 22 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN5
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 23.1 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 23.1 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0024 -->
### GEN_TEM_0024 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Khoa học máy tính (CN8) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Khoa học máy tính (mã CN8) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0024
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Khoa học máy tính (CN8) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Khoa học máy tính (mã CN8) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Khoa học máy tính
- CN8
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Khoa học máy tính (CN8).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Khoa học máy tính (CN8) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Khoa học máy tính (mã CN8) năm học 2024-2025] Ngành Khoa học máy tính (mã tuyển sinh CN8) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Khoa học máy tính (mã CN8) năm học 2024-2025] Ngành Khoa học máy tính (mã tuyển sinh CN8) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0001 -->
### GEN_SUP_0001 · superseded_rule · hoc_phi · 2024
**Câu hỏi:** Trước khi bước sang năm học 2025-2026, mức học phí năm học 2024-2025 của ngành Trí tuệ nhân tạo (CN12) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2025-2026?

**Đáp án chuẩn:** Ở năm học 2024-2025, mức học phí ngành Trí tuệ nhân tạo (CN12) là 32.000.000 đồng/năm học; sang năm học 2025-2026, mức thu đã thay đổi thành 34.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0001
category: superseded_rule
topic: hoc_phi
target_year: 2024
question: Trước khi bước sang năm học 2025-2026, mức học phí năm học 2024-2025 của ngành Trí tuệ nhân tạo (CN12) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2025-2026?
ground_truth_answer: Ở năm học 2024-2025, mức học phí ngành Trí tuệ nhân tạo (CN12) là 32.000.000 đồng/năm học; sang năm học 2025-2026, mức thu đã thay đổi thành 34.000.000 đồng/năm học.
key_facts:
- Trí tuệ nhân tạo
- 32.000.000 đồng/năm học
- 34.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 32.000.000 đồng/năm học của năm 2024-2025 vẫn giữ nguyên trong năm 2025-2026.
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Đối chiếu học phí Trí tuệ nhân tạo (CN12) 2024-2025 -> 2025-2026
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Trí tuệ nhân tạo (mã CN12) năm học 2024-2025] Ngành Trí tuệ nhân tạo (mã tuyển sinh CN12) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ. | [Tổng hợp học phí ngành Trí tuệ nhân tạo (mã CN12) năm học 2025-2026] Ngành Trí tuệ nhân tạo (mã tuyển sinh CN12) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  - uet-2022-dinh-muc-hoc-phi-dao-tao-dai-hoc-2022-aafa0d8e79
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  rag_answer: 'Theo quy định cũ trước đây năm học 2024-2025 (đã bị thay thế): [Tổng hợp học phí ngành Trí tuệ nhân tạo (mã CN12) năm học 2024-2025] Ngành Trí tuệ nhân tạo (mã tuyển sinh CN12) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ. | Mứ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0025 -->
### GEN_TEM_0025 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Vật lý kỹ thuật (CN3) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Vật lý kỹ thuật (mã CN3) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0025
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Vật lý kỹ thuật (CN3) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Vật lý kỹ thuật (mã CN3) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Vật lý kỹ thuật
- CN3
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Vật lý kỹ thuật (CN3).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Vật lý kỹ thuật (CN3) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Vật lý kỹ thuật (mã CN3) năm học 2024-2025] Ngành Vật lý kỹ thuật (mã tuyển sinh CN3) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Vật lý kỹ thuật (mã CN3) năm học 2024-2025] Ngành Vật lý kỹ thuật (mã tuyển sinh CN3) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0026 -->
### GEN_TEM_0026 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Các thuật toán đồ thị và ứng dụng với mã học phần CTE3142 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Các thuật toán đồ thị và ứng dụng (mã học phần CTE3142) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0026
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Các thuật toán đồ thị và ứng dụng với mã học phần CTE3142 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Các thuật toán đồ thị và ứng dụng (mã học phần CTE3142) có khối lượng 2 tín chỉ.
key_facts:
- CTE3142
- Các thuật toán đồ thị và ứng dụng
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE3142 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE3142 - Các thuật toán đồ thị và ứng dụng)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Thiết kế công nghiệp và đồ họa] Danh sách đầy đủ (20 học phần) các môn học tự chọn và bổ trợ ngành Thiết kế công nghiệp và đồ họa (QH-2024): Các học phần tự chọn chuyên ngành (20 môn): Vật liệu tiên tiến (CTE2061, 2 TC), Toán trong Thiết kế công nghiệp và kĩ thuật (CTE2062, 2 TC), Lập trình nâng cao (INT2215, 2 TC), Vẽ tĩnh vật (CTE2063, 2 TC), Phương pháp số (CTE3032, 2 TC), Phong thủy trong thiết kế (CTE3106, 2 TC), Các chuyên đề trong Thiết kế Công nghiệp và đồ họa (CTE3107, 2 TC), Vẽ tượng thạch cao (CTE3108, 2 TC), Cơ học vật rắn trong Kỹ thuật (CTE2024, 3 TC), Logistics (CTE3136, 2 TC), Nghiên cứu và phát triển sản phầm (CTE3137, 2 TC), Công nghệ CAD/CAM (CTE3138, 3 TC), Thiết kế trong In 3D (CTE3139, 2 TC), Thiết kế giao diện và trải nghiệm người dùng (CTE3140, 3 TC), Các thuật toán đồ thị và ứng dụng (CTE3142, 2 TC), Vẽ ký họa (CTE3143, 2 TC), Nghệ thuật thị giác trong thiết kế 3: Nghệ thuật sắp đặt (CTE3145, 3 TC), Thiết kế thực
  tế ảo (CTE3146, 3 TC), Tiếng Anh bổ trợ (INT2001, 4 TC), Thực tập doanh nghiệp (CTE4033, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Các thuật toán đồ thị và ứng dụng (CTE3142, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0027 -->
### GEN_TEM_0027 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ thông tin (CN1) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Công nghệ thông tin (mã CN1) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0027
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ thông tin (CN1) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Công nghệ thông tin (mã CN1) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Công nghệ thông tin
- CN1
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Công nghệ thông tin (CN1).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Công nghệ thông tin (CN1) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Công nghệ thông tin (mã CN1) năm học 2024-2025] Ngành Công nghệ thông tin (mã tuyển sinh CN1) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: rag_gap
  key_fact_score: 0.3333
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí khóa QH-2024 CNTT, AI năm học 2024-2025] Theo định mức học phí đại học năm học 2024-2025 (Điều 3), sinh viên khóa mới tuyển sinh năm 2024 (khóa QH-2024) các ngành Công nghệ thông tin (CNTT), Trí tuệ nhân tạo (AI) học lần đầu đóng mức 32.000.000 đồng/năm học, tương đương xấp xỉ 870.000 đồng/t'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0028 -->
### GEN_TEM_0028 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Thiết kế thương hiệu với mã học phần CTE3121 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Thiết kế thương hiệu (mã học phần CTE3121) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0028
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Thiết kế thương hiệu với mã học phần CTE3121 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Thiết kế thương hiệu (mã học phần CTE3121) có khối lượng 2 tín chỉ.
key_facts:
- CTE3121
- Thiết kế thương hiệu
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE3121 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE3121 - Thiết kế thương hiệu)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Khung chương trình đào tạo] 53 | CTE3121 | Thiết kế thương hiệu *Branding Design* | 2 | 20 | 20 | 60'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Thiết kế thương hiệu (CTE3121, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0029 -->
### GEN_TEM_0029 · temporal_specific · ctdt · 2024
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2024 tại UET, học phần HDC1001 (Kỹ năng bổ trợ) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Kỹ năng bổ trợ (mã học phần HDC1001) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0029
category: temporal_specific
topic: ctdt
target_year: 2024
question: Trong chương trình đào tạo khóa QH-2024 tại UET, học phần HDC1001 (Kỹ năng bổ trợ) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Kỹ năng bổ trợ (mã học phần HDC1001) có khối lượng 3 tín chỉ.
key_facts:
- HDC1001
- Kỹ năng bổ trợ
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần HDC1001 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (HDC1001 - Kỹ năng bổ trợ)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Khung chương trình đào tạo] 9 | HDC1001 | Kỹ năng bổ trợ *Soft skill* | 3 | 30 | 30 | 90'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Kỹ năng bổ trợ (HDC1001, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0030 -->
### GEN_TEM_0030 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Tư duy thiết kế và Công thái học với mã học phần CTE3101 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Tư duy thiết kế và Công thái học (mã học phần CTE3101) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0030
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Tư duy thiết kế và Công thái học với mã học phần CTE3101 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Tư duy thiết kế và Công thái học (mã học phần CTE3101) có khối lượng 3 tín chỉ.
key_facts:
- CTE3101
- Tư duy thiết kế và Công thái học
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE3101 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE3101 - Tư duy thiết kế và Công thái học)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Khung chương trình đào tạo] 29 | CTE3101 | Tư duy thiết kế và Công thái học *Design Thinking & Ergonomic* | 3 | 30 | 30 | 90'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Tư duy thiết kế và Công thái học (CTE3101, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0031 -->
### GEN_TEM_0031 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Vật liệu tiên tiến với mã học phần CTE2061 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Vật liệu tiên tiến (mã học phần CTE2061) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0031
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Vật liệu tiên tiến với mã học phần CTE2061 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Vật liệu tiên tiến (mã học phần CTE2061) có khối lượng 2 tín chỉ.
key_facts:
- CTE2061
- Vật liệu tiên tiến
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE2061 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE2061 - Vật liệu tiên tiến)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Thiết kế công nghiệp và đồ họa] Danh sách đầy đủ (20 học phần) các môn học tự chọn và bổ trợ ngành Thiết kế công nghiệp và đồ họa (QH-2024): Các học phần tự chọn chuyên ngành (20 môn): Vật liệu tiên tiến (CTE2061, 2 TC), Toán trong Thiết kế công nghiệp và kĩ thuật (CTE2062, 2 TC), Lập trình nâng cao (INT2215, 2 TC), Vẽ tĩnh vật (CTE2063, 2 TC), Phương pháp số (CTE3032, 2 TC), Phong thủy trong thiết kế (CTE3106, 2 TC), Các chuyên đề trong Thiết kế Công nghiệp và đồ họa (CTE3107, 2 TC), Vẽ tượng thạch cao (CTE3108, 2 TC), Cơ học vật rắn trong Kỹ thuật (CTE2024, 3 TC), Logistics (CTE3136, 2 TC), Nghiên cứu và phát triển sản phầm (CTE3137, 2 TC), Công nghệ CAD/CAM (CTE3138, 3 TC), Thiết kế trong In 3D (CTE3139, 2 TC), Thiết kế giao diện và trải nghiệm người dùng (CTE3140, 3 TC), Các thuật toán đồ thị và ứng dụng (CTE3142, 2 TC), Vẽ ký họa (CTE3143, 2 TC), Nghệ thuật thị giác trong thiết kế 3: Nghệ thuật sắp đặt (CTE3145, 3 TC), Thiết kế thực
  tế ảo (CTE3146, 3 TC), Tiếng Anh bổ trợ (INT2001, 4 TC), Thực tập doanh nghiệp (CTE4033, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Vật liệu tiên tiến (CTE2061, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0032 -->
### GEN_TEM_0032 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Học phí đại học chính quy ngành Hệ thống thông tin (mã CN14) trong năm học 2024-2025 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Hệ thống thông tin (mã CN14) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0032
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Học phí đại học chính quy ngành Hệ thống thông tin (mã CN14) trong năm học 2024-2025 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Hệ thống thông tin (mã CN14) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Hệ thống thông tin
- CN14
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Hệ thống thông tin (CN14).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Hệ thống thông tin (CN14) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2024-2025] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2024-2025] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khó'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0033 -->
### GEN_TEM_0033 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Logistics với mã học phần CTE3136 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Logistics (mã học phần CTE3136) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0033
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Logistics với mã học phần CTE3136 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Logistics (mã học phần CTE3136) có khối lượng 2 tín chỉ.
key_facts:
- CTE3136
- Logistics
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE3136 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE3136 - Logistics)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Thiết kế công nghiệp và đồ họa] Danh sách đầy đủ (20 học phần) các môn học tự chọn và bổ trợ ngành Thiết kế công nghiệp và đồ họa (QH-2024): Các học phần tự chọn chuyên ngành (20 môn): Vật liệu tiên tiến (CTE2061, 2 TC), Toán trong Thiết kế công nghiệp và kĩ thuật (CTE2062, 2 TC), Lập trình nâng cao (INT2215, 2 TC), Vẽ tĩnh vật (CTE2063, 2 TC), Phương pháp số (CTE3032, 2 TC), Phong thủy trong thiết kế (CTE3106, 2 TC), Các chuyên đề trong Thiết kế Công nghiệp và đồ họa (CTE3107, 2 TC), Vẽ tượng thạch cao (CTE3108, 2 TC), Cơ học vật rắn trong Kỹ thuật (CTE2024, 3 TC), Logistics (CTE3136, 2 TC), Nghiên cứu và phát triển sản phầm (CTE3137, 2 TC), Công nghệ CAD/CAM (CTE3138, 3 TC), Thiết kế trong In 3D (CTE3139, 2 TC), Thiết kế giao diện và trải nghiệm người dùng (CTE3140, 3 TC), Các thuật toán đồ thị và ứng dụng (CTE3142, 2 TC), Vẽ ký họa (CTE3143, 2 TC), Nghệ thuật thị giác trong thiết kế 3: Nghệ thuật sắp đặt (CTE3145, 3 TC), Thiết kế thực
  tế ảo (CTE3146, 3 TC), Tiếng Anh bổ trợ (INT2001, 4 TC), Thực tập doanh nghiệp (CTE4033, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Logistics (CTE3136, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0034 -->
### GEN_TEM_0034 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Vẽ phối cảnh với mã học phần CTE3127 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Vẽ phối cảnh (mã học phần CTE3127) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0034
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Vẽ phối cảnh với mã học phần CTE3127 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Vẽ phối cảnh (mã học phần CTE3127) có khối lượng 2 tín chỉ.
key_facts:
- CTE3127
- Vẽ phối cảnh
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE3127 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE3127 - Vẽ phối cảnh)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Khung chương trình đào tạo] 64 | CTE3127 | Vẽ phối cảnh *Perspective* | 2 | 10 | 40 | 50'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Vẽ phối cảnh (CTE3127, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0035 -->
### GEN_TEM_0035 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT) đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT) là 2.700.000 đồng/tháng (Loại Xuất sắc) và 2.600.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0035
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT) đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT) là 2.700.000 đồng/tháng (Loại Xuất sắc) và 2.600.000 đồng/tháng (Loại Giỏi).
key_facts:
- 2.700.000 đồng/tháng
- 2.600.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT)) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT) | Loại Xuất sắc: 2.700.000 đồng/tháng | Loại Giỏi: 2.600.000 đồng/tháng | Loại Khá: 2.500.000 đồng/tháng'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2022 (ngành CNKTXD, ngành CNHKVT) | Loại Xuất sắc: 2.700.000 đồng/tháng | Loại Giỏi: 2.600.000 đồng/tháng | Loại Khá: 2.500.000 đồng/tháng ; Chuẩn, khóa QH-2022 (ngành CNNN) | Loại Xuất sắ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0001 -->
### GEN_ACT_0001 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.MAT1053 (Đại số tuyến tính cho kỹ thuật) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Đại số tuyến tính cho kỹ thuật (mã học phần UET.MAT1053) có khối lượng 5 tín chỉ.

```yaml
id: GEN_ACT_0001
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.MAT1053 (Đại số tuyến tính cho kỹ thuật) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Đại số tuyến tính cho kỹ thuật (mã học phần UET.MAT1053) có khối lượng 5 tín chỉ.
key_facts:
- UET.MAT1053
- Đại số tuyến tính cho kỹ thuật
- '5'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.MAT1053 (không phải 5 tín chỉ).
source_doc_id: uet-curriculum-agricultural-technology-QH-2025-plus
source_clause: Danh mục học phần (UET.MAT1053 - Đại số tuyến tính cho kỹ thuật)
source_sha256: 1451e73a03d2a0a569a3622a46a29088f2d9158755091fe67d70b4f13e5d436f
evidence_quote: '[Khung chương trình đào tạo] 11 | UET.MAT1053 | Đại số tuyến tính cho kỹ thuật Linear Algebra for Engineers | 5 | 45 | 60 | 145'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2026-plus
  - uet-curriculum-materials-engineering-QH-2026-plus
  - uet-curriculum-mechatronics-engineering-QH-2026-plus
  - uet-curriculum-space-engineering-QH-2026-plus
  - uet-curriculum-agricultural-technology-QH-2025-plus
  - uet-curriculum-artificial-intelligence-QH-2025-plus
  - uet-curriculum-biotechnology-QH-2025-plus
  - uet-curriculum-civil-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Đại số tuyến tính cho kỹ thuật (UET.MAT1053, 5 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0002 -->
### GEN_ACT_0002 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.ENE2068 (Hệ thống điện và mạng lưới) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Hệ thống điện và mạng lưới (mã học phần UET.ENE2068) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0002
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.ENE2068 (Hệ thống điện và mạng lưới) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Hệ thống điện và mạng lưới (mã học phần UET.ENE2068) có khối lượng 3 tín chỉ.
key_facts:
- UET.ENE2068
- Hệ thống điện và mạng lưới
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.ENE2068 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-energy-engineering-QH-2025-plus
source_clause: Danh mục học phần (UET.ENE2068 - Hệ thống điện và mạng lưới)
source_sha256: 128cfa0f056491f6655e1f179a04b10408bed82d127aecd24c100fca21689e77
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: UET.ENE2068 | Học phần: Hệ thống điện và mạng lưới Electric System Planning with Emerging Generation Technologies | Số tín chỉ: 3 tín chỉ | Số giờ học tập: 45 | 105 | UET.ENP2076'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-energy-engineering-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Hệ thống điện và mạng lưới (UET.ENE2068, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0036 -->
### GEN_TEM_0036 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm Chuẩn, khóa QH-2023, 2024, 2025 là bao nhiêu đồng một tháng?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2023, 2024, 2025 là 3.600.000 đồng/tháng (Loại Xuất sắc) và 3.500.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0036
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm Chuẩn, khóa QH-2023, 2024, 2025 là bao nhiêu đồng một tháng?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2023, 2024, 2025 là 3.600.000 đồng/tháng (Loại Xuất sắc) và 3.500.000 đồng/tháng (Loại Giỏi).
key_facts:
- 3.600.000 đồng/tháng
- 3.500.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (Chuẩn, khóa QH-2023, 2024, 2025) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2023, 2024, 2025 (khóa QH-2024) (khóa QH-2025) | Loại Xuất sắc: 3.600.000 đồng/tháng | Loại Giỏi: 3.500.000 đồng/tháng | Loại Khá: 3.400.000 đồng/tháng'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2023, 2024, 2025 (khóa QH-2024) (khóa QH-2025) | Loại Xuất sắc: 3.600.000 đồng/tháng | Loại Giỏi: 3.500.000 đồng/tháng | Loại Khá: 3.400.000 đồng/tháng ; ĐMKTKT, khóa QH-2023, 2024, 2025 ('
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0003 -->
### GEN_ACT_0003 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.EM3202 (Kết cấu tấm và vỏ) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Kết cấu tấm và vỏ (mã học phần UET.EM3202) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0003
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.EM3202 (Kết cấu tấm và vỏ) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Kết cấu tấm và vỏ (mã học phần UET.EM3202) có khối lượng 3 tín chỉ.
key_facts:
- UET.EM3202
- Kết cấu tấm và vỏ
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.EM3202 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-engineering-mechanics-QH-2025-plus
source_clause: Danh mục học phần (UET.EM3202 - Kết cấu tấm và vỏ)
source_sha256: cb9b64d9e51896be51f9048ebca18c3d203f7c01ec2fcaf4bdf16aa2ee0ad2ce
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Cơ kỹ thuật] Danh sách đầy đủ (12 học phần) các môn học tự chọn và bổ trợ ngành Cơ kỹ thuật (QH-2025-plus): Các học phần tự chọn chuyên ngành (12 môn): Dòng chảy nhiều (UET.EM3195, 3 TC), Kết cấu thiết bị (UET.EM3200, 3 TC), Cơ học môi trường liên tục (UET.EM3203, 3 TC), Truyền thông không (UET.EM3205, 3 TC), Cảm biến và cơ cấu chấp hành (UET.MTE3320, 3 TC), Vi xử lý và vi điều khiển (UET.CEA3092, 3 TC), Thủy động lực học môi trường biển (UET.EM3196, 3 TC), Điều khiển kết cấu (UET.EM3198, 3 TC), Công trình biển và độ tin cậy (UET.EM3199, 3 TC), Ổn định của kết cấu (UET.EM3201, 3 TC), Kết cấu tấm và vỏ (UET.EM3202, 3 TC), Robot công nghiệp (UET.MTE3329, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-engineering-mechanics-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Kết cấu tấm và vỏ (UET.EM3202, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0004 -->
### GEN_ACT_0004 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Ổn định của kết cấu với mã học phần UET.EM3201 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Ổn định của kết cấu (mã học phần UET.EM3201) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0004
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Ổn định của kết cấu với mã học phần UET.EM3201 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Ổn định của kết cấu (mã học phần UET.EM3201) có khối lượng 3 tín chỉ.
key_facts:
- UET.EM3201
- Ổn định của kết cấu
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.EM3201 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-engineering-mechanics-QH-2025-plus
source_clause: Danh mục học phần (UET.EM3201 - Ổn định của kết cấu)
source_sha256: cb9b64d9e51896be51f9048ebca18c3d203f7c01ec2fcaf4bdf16aa2ee0ad2ce
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Cơ kỹ thuật] Danh sách đầy đủ (12 học phần) các môn học tự chọn và bổ trợ ngành Cơ kỹ thuật (QH-2025-plus): Các học phần tự chọn chuyên ngành (12 môn): Dòng chảy nhiều (UET.EM3195, 3 TC), Kết cấu thiết bị (UET.EM3200, 3 TC), Cơ học môi trường liên tục (UET.EM3203, 3 TC), Truyền thông không (UET.EM3205, 3 TC), Cảm biến và cơ cấu chấp hành (UET.MTE3320, 3 TC), Vi xử lý và vi điều khiển (UET.CEA3092, 3 TC), Thủy động lực học môi trường biển (UET.EM3196, 3 TC), Điều khiển kết cấu (UET.EM3198, 3 TC), Công trình biển và độ tin cậy (UET.EM3199, 3 TC), Ổn định của kết cấu (UET.EM3201, 3 TC), Kết cấu tấm và vỏ (UET.EM3202, 3 TC), Robot công nghiệp (UET.MTE3329, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-engineering-mechanics-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Ổn định của kết cấu (UET.EM3201, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0005 -->
### GEN_ACT_0005 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.ECE2056 (Kỹ thuật điện) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Kỹ thuật điện (mã học phần UET.ECE2056) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0005
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.ECE2056 (Kỹ thuật điện) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Kỹ thuật điện (mã học phần UET.ECE2056) có khối lượng 3 tín chỉ.
key_facts:
- UET.ECE2056
- Kỹ thuật điện
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.ECE2056 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-materials-engineering-QH-2025
source_clause: Danh mục học phần (UET.ECE2056 - Kỹ thuật điện)
source_sha256: 62cbcddf1c4af6fbd37e453bb955b22ffb09573dbaa92a727472f4fb62efbe3c
evidence_quote: '[Tổng hợp các môn học / học phần ngành Công nghệ vật liệu (CT Công nghệ vật liệu và Vi điện tử)] Chương trình đào tạo ngành Công nghệ vật liệu (CT Công nghệ vật liệu và Vi điện tử) (QH-2025) gồm các môn học / học phần chuyên ngành tiêu biểu: Tư duy tính toán (UET.COM1050, 5 TC), Đồ họa khoa học và xử lý hình ảnh (UET.ENP2074, 3 TC), Hóa học vật liệu đại cương (UET.ENP2075, 3 TC), Vật lý lượng tử (UET.ENP2077, 3 TC), Khoa học vật liệu đại cương (UET.ENP2078, 3 TC), Mô hình hóa và mô phỏng trong Vật lý (UET.ENP2080, 3 TC), Các phương pháp toán lý (UET.ENP2081, 3 TC), Kỹ thuật điện (UET.ECE2056, 3 TC), Hệ thống cảm biến (UET.ENP2073, 3 TC), Thí nghiệm điện-từ ứng dụng (UET.ENP2076, 3 TC), Vật lý bán dẫn và linh kiện (UET.ENP2079, 3 TC), Tổng hợp và chế tạo vật liệu (UET.MME2102, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-materials-engineering-QH-2026-plus
  - uet-curriculum-materials-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Kỹ thuật điện (UET.ECE2056, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0006 -->
### GEN_ACT_0006 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Thủy văn với mã học phần UET.CIE2032 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Thủy văn (mã học phần UET.CIE2032) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0006
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Thủy văn với mã học phần UET.CIE2032 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Thủy văn (mã học phần UET.CIE2032) có khối lượng 3 tín chỉ.
key_facts:
- UET.CIE2032
- Thủy văn
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.CIE2032 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-civil-engineering-QH-2025
source_clause: Danh mục học phần (UET.CIE2032 - Thủy văn)
source_sha256: 2b618d427a57fc710d783c440ec2fa3453ff01f00c185acac24f21307ff7bd2f
evidence_quote: '[Khung chương trình đào tạo] 33 | UET.CIE2032 | Thủy văn Terrestrial Hydrology | 3 | 30 | 15 | 105'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2026-plus
  - uet-curriculum-civil-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Thủy văn (UET.CIE2032, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0007 -->
### GEN_ACT_0007 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Thiết kế tương tác với mã học phần UET.IGD3235 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Thiết kế tương tác (mã học phần UET.IGD3235) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0007
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Thiết kế tương tác với mã học phần UET.IGD3235 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Thiết kế tương tác (mã học phần UET.IGD3235) có khối lượng 3 tín chỉ.
key_facts:
- UET.IGD3235
- Thiết kế tương tác
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.IGD3235 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2025-plus
source_clause: Danh mục học phần (UET.IGD3235 - Thiết kế tương tác)
source_sha256: 931f93b84ec3ebc79859de32dcbc050fa44bbf7cfe82d75e305ae08d07b48576
evidence_quote: '[Khung chương trình đào tạo] 34 | UET.IGD3235 | Thiết kế tương tác Interaction Design | 3 | 30 | 30 | 90'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Thiết kế tương tác (UET.IGD3235, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0037 -->
### GEN_TEM_0037 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Học phí đại học chính quy ngành Công nghệ hàng không vũ trụ (mã CN7) trong năm học 2025-2026 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Công nghệ hàng không vũ trụ (mã CN7) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.

```yaml
id: GEN_TEM_0037
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Học phí đại học chính quy ngành Công nghệ hàng không vũ trụ (mã CN7) trong năm học 2025-2026 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Công nghệ hàng không vũ trụ (mã CN7) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.
key_facts:
- Công nghệ hàng không vũ trụ
- CN7
- 40.000.000 đồng/năm học
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm với mức 44.000.000 đồng/năm học của năm học 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Công nghệ hàng không vũ trụ (CN7) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ hàng không vũ trụ (mã CN7) năm học 2025-2026] Ngành Công nghệ hàng không vũ trụ (mã tuyển sinh CN7) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 2.500.000 đồng/tháng (677.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ hàng không vũ trụ (mã CN7) năm học 2025-2026] Ngành Công nghệ hàng không vũ trụ (mã tuyển sinh CN7) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0008 -->
### GEN_ACT_0008 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Đồ án kỹ thuật năng lượng 1 với mã học phần UET.ENE2070 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Đồ án kỹ thuật năng lượng 1 (mã học phần UET.ENE2070) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0008
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Đồ án kỹ thuật năng lượng 1 với mã học phần UET.ENE2070 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Đồ án kỹ thuật năng lượng 1 (mã học phần UET.ENE2070) có khối lượng 3 tín chỉ.
key_facts:
- UET.ENE2070
- Đồ án kỹ thuật năng lượng 1
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.ENE2070 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-energy-engineering-QH-2025-plus
source_clause: Danh mục học phần (UET.ENE2070 - Đồ án kỹ thuật năng lượng 1)
source_sha256: 128cfa0f056491f6655e1f179a04b10408bed82d127aecd24c100fca21689e77
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: UET.ENE2070 | Học phần: Đồ án kỹ thuật năng lượng 1 Engineering and Sustainable Development 1 | Số tín chỉ: 3 tín chỉ | * | UET.ENE2066'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-energy-engineering-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Đồ án kỹ thuật năng lượng 1 (UET.ENE2070, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0009 -->
### GEN_ACT_0009 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.CIE1055 (Giải tích tenxơ ứng dụng trong kỹ thuật) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Giải tích tenxơ ứng dụng trong kỹ thuật (mã học phần UET.CIE1055) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0009
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.CIE1055 (Giải tích tenxơ ứng dụng trong kỹ thuật) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Giải tích tenxơ ứng dụng trong kỹ thuật (mã học phần UET.CIE1055) có khối lượng 3 tín chỉ.
key_facts:
- UET.CIE1055
- Giải tích tenxơ ứng dụng trong kỹ thuật
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.CIE1055 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-civil-engineering-QH-2025
source_clause: Danh mục học phần (UET.CIE1055 - Giải tích tenxơ ứng dụng trong kỹ thuật)
source_sha256: 2b618d427a57fc710d783c440ec2fa3453ff01f00c185acac24f21307ff7bd2f
evidence_quote: '[Tổng hợp các môn học / học phần ngành Công nghệ kỹ thuật xây dựng] Chương trình đào tạo ngành Công nghệ kỹ thuật xây dựng (QH-2025) gồm các môn học / học phần chuyên ngành tiêu biểu: Tư duy tính toán (UET.COM1050, 5 TC), Giải tích tenxơ ứng dụng trong kỹ thuật (UET.CIE1055, 3 TC), Lý thuyết đàn hồi (UET.CIE1056, 3 TC), Hình họa – Vẽ kỹ thuật (UET.CIE2026, 3 TC), Phát triển bền vững trong xây dựng và giao thông (UET.CIE2041, 3 TC), Trắc địa (UET.CIE2040, 3 TC), Sức bền vật liệu (UET.CIE2028, 3 TC), Vật liệu xây dựng (UET.CIE2039, 3 TC), Thực tập kỹ thuật 1 (UET.CIE4017, 2 TC), Địa chất công trình (UET.CIE2027, 3 TC), Cơ học kết cấu (UET.CIE2029, 3 TC), Thủy lực công trình (UET.CIE2031, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2026-plus
  - uet-curriculum-civil-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Giải tích tenxơ ứng dụng trong kỹ thuật (UET.CIE1055, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0038 -->
### GEN_TEM_0038 · temporal_specific · ctdt · 2026
**Câu hỏi:** Khung chương trình đào tạo ngành Kỹ thuật vật liệu khóa QH-2026 có bao nhiêu học phần tự chọn và bổ trợ tiêu biểu?

**Đáp án chuẩn:** Chương trình đào tạo ngành Kỹ thuật vật liệu (QH-2026) có danh sách đầy đủ 14 học phần tự chọn và bổ trợ, bao gồm các mã học phần tiêu biểu như UET.MME3313, UET.MME3315.

```yaml
id: GEN_TEM_0038
category: temporal_specific
topic: ctdt
target_year: 2026
question: Khung chương trình đào tạo ngành Kỹ thuật vật liệu khóa QH-2026 có bao nhiêu học phần tự chọn và bổ trợ tiêu biểu?
ground_truth_answer: Chương trình đào tạo ngành Kỹ thuật vật liệu (QH-2026) có danh sách đầy đủ 14 học phần tự chọn và bổ trợ, bao gồm các mã học phần tiêu biểu như UET.MME3313, UET.MME3315.
key_facts:
- Kỹ thuật vật liệu
- 14 học phần
- UET.MME3313
- UET.MME3315
outdated_trap_answer: Chỉ liệt kê thiếu một vài môn từ thời khóa biểu 1 kỳ thay vì toàn bộ danh mục tự chọn.
source_doc_id: uet-curriculum-materials-engineering-QH-2026-plus
source_clause: Khối học phần tự chọn & bổ trợ (QH-2026-plus)
source_sha256: b6c0dccba2e63d5cd8711d017d6a06fc70d9a707ea03e1c68cccf9944bb43aa3
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Kỹ thuật vật liệu] Danh sách đầy đủ (14 học phần) các môn học tự chọn và bổ trợ ngành Kỹ thuật vật liệu (QH-2026-plus): Các học phần tự chọn chuyên ngành (14 môn): *Định hướng Kỹ thuật vật liệu* Vật liệu sóng điện từ: Nguyên lý và ứng dụng (UET.MME3313, 3 TC), Vật liệu ứng dụng trong vi điện tử (UET.MME3315, 3 TC), Công nghệ và kỹ thuật (UET.ENP3224, 3 TC), Các phương pháp tính trong Vật lý (UET.ENP3311, 3 TC), Vật liệu và linh kiện dẻo (UET.MME3299, 3 TC), Thực tập chuyên đề công nghệ vật liệu (UET.MME3314, 3 TC), Đồ án vật liệu ứng dụng trong vi điện tử (UET.MME3316, 3 TC), Vật liệu trong các môi trường đặc biệt (UET.MME3317, 3 TC), *Định hướng Kỹ thuật vi điện tử* Kỹ thuật (UET.MME3308, 3 TC), Thực tập chuyên đề công nghệ chế tạo vi điện tử (UET.MME3307, 3 TC), Đồ án kỹ thuật (UET.MME3309, 3 TC), Thiết kế và mô phỏng vi mạch điện tử (UET.MME3310, 3 TC), Kiểm soát quá trình chế tạo vi điện tử (UET.MME3311, 3 TC), Các vấn đề về cơ và
  nhiệt trong đóng gói chip bán dẫn (UET.MME3312, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-materials-engineering-QH-2026-plus
  rag_answer: 'Năm học 2026-2027: [Tổng hợp các môn học tự chọn ngành Kỹ thuật vật liệu] Danh sách đầy đủ (14 học phần) các môn học tự chọn và bổ trợ ngành Kỹ thuật vật liệu (QH-2026-plus): Các học phần tự chọn chuyên ngành (14 môn): *Định hướng Kỹ thuật vật liệu* Vật liệu sóng điện từ: Nguyên lý và ứng dụng (UET.MME3313, 3 TC), Vật liệu ứng dụng trong vi điện tử (UET.MME3'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0039 -->
### GEN_TEM_0039 · temporal_specific · lich_hoc · 2026
**Câu hỏi:** Theo kế hoạch học tập năm học 2026-2027 của UET, Học kỳ phụ diễn ra từ ngày nào đến ngày nào?

**Đáp án chuẩn:** Trong năm học 2026-2027, Học kỳ phụ bắt đầu từ ngày 05/07/2027 đến ngày 29/08/2027.

```yaml
id: GEN_TEM_0039
category: temporal_specific
topic: lich_hoc
target_year: 2026
question: Theo kế hoạch học tập năm học 2026-2027 của UET, Học kỳ phụ diễn ra từ ngày nào đến ngày nào?
ground_truth_answer: Trong năm học 2026-2027, Học kỳ phụ bắt đầu từ ngày 05/07/2027 đến ngày 29/08/2027.
key_facts:
- 05/07/2027
- 29/08/2027
outdated_trap_answer: Trả lời nhầm tuần thi cuối hoặc mốc ngày Học kỳ phụ của năm học khác thay vì 05/07/2027 - 29/08/2027.
source_doc_id: uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
source_clause: Kế hoạch Học kỳ phụ năm học 2026-2027
source_sha256: 5bfa3bef29029ff4e2ed4a81d8a05aaaa7d4e6a698655a032678d8c64478d2ec
evidence_quote: '[Tổng hợp Học kỳ phụ năm học 2026-2027] Học kỳ phụ năm học 2026-2027 diễn ra từ ngày 05/07/2027 đến ngày 29/08/2027, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp Học kỳ phụ năm học 2026-2027] Học kỳ phụ năm học 2026-2027 diễn ra từ ngày 05/07/2027 đến ngày 29/08/2027, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0040 -->
### GEN_TEM_0040 · temporal_specific · diem_chuan · 2026
**Câu hỏi:** Năm 2026, ngành Trí tuệ nhân tạo (CN12) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Trí tuệ nhân tạo (mã xét tuyển CN12) là 26,26 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0040
category: temporal_specific
topic: diem_chuan
target_year: 2026
question: Năm 2026, ngành Trí tuệ nhân tạo (CN12) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Trí tuệ nhân tạo (mã xét tuyển CN12) là 26,26 điểm (thang điểm 30).
key_facts:
- Trí tuệ nhân tạo
- CN12
- 26,26
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 27.75 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2026
source_clause: Bảng điểm trúng tuyển năm 2026, mã CN12
source_sha256: d189b953e7fab7c459167a7d21d0a7c4c28eea5ef128e82af0e42a9695b3d0f6
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Trí tuệ nhân tạo (mã xét tuyển CN12): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 26,26 điểm (tiêu chí phụ: NV<=3) (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2026
  rag_answer: 'Năm học 2026-2027: [Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Trí tuệ nhân tạo (mã xét tuyển CN12): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 26,26 điểm (tiêu chí phụ: NV<=3) (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0041 -->
### GEN_TEM_0041 · temporal_specific · ctdt · 2026
**Câu hỏi:** Chương trình đào tạo bậc đại học ngành Kỹ thuật Cơ điện tử áp dụng cho khóa QH-2026 gồm tổng cộng bao nhiêu tín chỉ?

**Đáp án chuẩn:** Chương trình đào tạo ngành Kỹ thuật Cơ điện tử (QH-2026 trở đi) gồm tổng số 135 tín chỉ.

```yaml
id: GEN_TEM_0041
category: temporal_specific
topic: ctdt
target_year: 2026
question: Chương trình đào tạo bậc đại học ngành Kỹ thuật Cơ điện tử áp dụng cho khóa QH-2026 gồm tổng cộng bao nhiêu tín chỉ?
ground_truth_answer: Chương trình đào tạo ngành Kỹ thuật Cơ điện tử (QH-2026 trở đi) gồm tổng số 135 tín chỉ.
key_facts:
- Kỹ thuật Cơ điện tử
- 135 tín chỉ
outdated_trap_answer: Nhầm số tín chỉ của khóa tuyển sinh khác không áp dụng cho QH-2026.
source_doc_id: uet-curriculum-mechatronics-engineering-QH-2026-plus
source_clause: Tổng hợp Chương trình đào tạo (QH-2026 trở đi)
source_sha256: c18093454cb4c504ec896b57823e48a7c27156c87ee05b2628dc26e03ac32920
evidence_quote: '[Tổng hợp Chương trình đào tạo] Chương trình đào tạo ngành Kỹ thuật Cơ điện tử (QH-2026 trở đi) gồm tổng số 135 tín chỉ.'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-mechatronics-engineering-QH-2026-plus
  rag_answer: 'Năm học 2026-2027: [Tổng hợp Chương trình đào tạo] Chương trình đào tạo ngành Kỹ thuật Cơ điện tử (QH-2026 trở đi) gồm tổng số 135 tín chỉ. [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0042 -->
### GEN_TEM_0042 · temporal_specific · diem_chuan · 2026
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Kỹ thuật điện tử – viễn thông (mã CN9) năm 2026 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật điện tử – viễn thông (mã xét tuyển CN9) là 26,29 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0042
category: temporal_specific
topic: diem_chuan
target_year: 2026
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Kỹ thuật điện tử – viễn thông (mã CN9) năm 2026 của UET là bao nhiêu?
ground_truth_answer: Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật điện tử – viễn thông (mã xét tuyển CN9) là 26,29 điểm (thang điểm 30).
key_facts:
- Kỹ thuật điện tử – viễn thông
- CN9
- 26,29
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 26.63 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2026
source_clause: Bảng điểm trúng tuyển năm 2026, mã CN9
source_sha256: d189b953e7fab7c459167a7d21d0a7c4c28eea5ef128e82af0e42a9695b3d0f6
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Kỹ thuật điện tử – viễn thông (mã xét tuyển CN9): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 26,29 điểm (tiêu chí phụ: NV<=2) (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2026
  rag_answer: 'Năm học 2026-2027: [Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Kỹ thuật điện tử – viễn thông (mã xét tuyển CN9): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 26,29 điểm (tiêu chí phụ: NV<=2) (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0043 -->
### GEN_TEM_0043 · temporal_specific · lich_hoc · 2026
**Câu hỏi:** Thời gian bắt đầu và kết thúc của Học kỳ II năm học 2026-2027 tại Trường Đại học Công nghệ là ngày nào?

**Đáp án chuẩn:** Trong năm học 2026-2027, Học kỳ II bắt đầu từ ngày 15/02/2027 đến ngày 04/07/2027.

```yaml
id: GEN_TEM_0043
category: temporal_specific
topic: lich_hoc
target_year: 2026
question: Thời gian bắt đầu và kết thúc của Học kỳ II năm học 2026-2027 tại Trường Đại học Công nghệ là ngày nào?
ground_truth_answer: Trong năm học 2026-2027, Học kỳ II bắt đầu từ ngày 15/02/2027 đến ngày 04/07/2027.
key_facts:
- 15/02/2027
- 04/07/2027
outdated_trap_answer: Nhầm mốc ngày bắt đầu/kết thúc Học kỳ II của năm học khác không phải 2026-2027.
source_doc_id: uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
source_clause: Kế hoạch thời gian Học kỳ II năm học 2026-2027
source_sha256: 5bfa3bef29029ff4e2ed4a81d8a05aaaa7d4e6a698655a032678d8c64478d2ec
evidence_quote: '[Tổng hợp Học kỳ II 2026-2027] Học kỳ II 2026-2027 chính thức bắt đầu từ ngày 15/02/2027 và kết thúc vào ngày 04/07/2027 (kéo dài 21 tuần).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp Học kỳ II 2026-2027] Học kỳ II 2026-2027 chính thức bắt đầu từ ngày 15/02/2027 và kết thúc vào ngày 04/07/2027 (kéo dài 21 tuần). ; [Tổng hợp Học kỳ I 2026-2027] Học kỳ I 2026-2027 chính thức bắt đầu từ ngày 03/09/2026 và kết thúc vào ngày 14/02/2027 (kéo dài 24 tuần).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0044 -->
### GEN_TEM_0044 · temporal_specific · diem_chuan · 2026
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Khoa học dữ liệu (mã CN20) năm 2026 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Khoa học dữ liệu (mã xét tuyển CN20) là 26,85 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0044
category: temporal_specific
topic: diem_chuan
target_year: 2026
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Khoa học dữ liệu (mã CN20) năm 2026 của UET là bao nhiêu?
ground_truth_answer: Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Khoa học dữ liệu (mã xét tuyển CN20) là 26,85 điểm (thang điểm 30).
key_facts:
- Khoa học dữ liệu
- CN20
- 26,85
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 27.38 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2026
source_clause: Bảng điểm trúng tuyển năm 2026, mã CN20
source_sha256: d189b953e7fab7c459167a7d21d0a7c4c28eea5ef128e82af0e42a9695b3d0f6
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Khoa học dữ liệu (mã xét tuyển CN20): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 26,85 điểm (tiêu chí phụ: NV<=2) (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2026
  rag_answer: 'Năm học 2026-2027: [Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Khoa học dữ liệu (mã xét tuyển CN20): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 26,85 điểm (tiêu chí phụ: NV<=2) (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0010 -->
### GEN_ACT_0010 · active_rule · hoc_phi · 2026
**Câu hỏi:** Mức học phí đại học chính quy ngành Vật lý kỹ thuật (mã CN3) áp dụng cho năm học 2026-2027 hiện nay là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Vật lý kỹ thuật (mã CN3) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0010
category: active_rule
topic: hoc_phi
target_year: 2026
question: Mức học phí đại học chính quy ngành Vật lý kỹ thuật (mã CN3) áp dụng cho năm học 2026-2027 hiện nay là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Vật lý kỹ thuật (mã CN3) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Vật lý kỹ thuật
- CN3
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Vật lý kỹ thuật (CN3) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Vật lý kỹ thuật (mã CN3) năm học 2026-2027] Ngành Vật lý kỹ thuật (mã tuyển sinh CN3) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Vật lý kỹ thuật (mã CN3) năm học 2026-2027] Ngành Vật lý kỹ thuật (mã tuyển sinh CN3) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0011 -->
### GEN_ACT_0011 · active_rule · ctdt · 2026
**Câu hỏi:** Chương trình đào tạo ngành Kỹ thuật xây dựng của Trường Đại học Công nghệ có mã số ngành đào tạo là bao nhiêu?

**Đáp án chuẩn:** Chương trình đào tạo ngành Kỹ thuật xây dựng tại UET có mã ngành đào tạo là 7580201 (danh hiệu tốt nghiệp: Kỹ sư).

```yaml
id: GEN_ACT_0011
category: active_rule
topic: ctdt
target_year: 2026
question: Chương trình đào tạo ngành Kỹ thuật xây dựng của Trường Đại học Công nghệ có mã số ngành đào tạo là bao nhiêu?
ground_truth_answer: 'Chương trình đào tạo ngành Kỹ thuật xây dựng tại UET có mã ngành đào tạo là 7580201 (danh hiệu tốt nghiệp: Kỹ sư).'
key_facts:
- Kỹ thuật xây dựng
- '7580201'
outdated_trap_answer: Nhầm mã ngành đào tạo 7 chữ số với ngành khác trong cùng khoa.
source_doc_id: uet-curriculum-civil-engineering-QH-2026-plus
source_clause: Giới thiệu chung CTĐT ngành Kỹ thuật xây dựng (QH-2026-plus)
source_sha256: c90d542e5caa8f0f9ad1ce426d1a9e230faabb11874708b375bdecdd7691a4c4
evidence_quote: '[Tổng quan Chương trình đào tạo] Chương trình đào tạo ngành Kỹ thuật xây dựng (QH-2026-plus) (Mã ngành: 7580201 | Danh hiệu: Kỹ sư | Thời gian đào tạo: 4,5 năm | Đơn vị: Khoa Công nghệ Xây dựng – Giao thông): Mục tiêu chung của chương trình đào tạo Kỹ thuật xây dựng của Trường Đại học Công nghệ – Đại học Quốc gia Hà Nội là đào tạo Kỹ sư chất lượng cao có kiến thức và kỹ năng về lĩnh vực xây dựng giao thông, có phẩm chất chính trị, đạo đức nghề nghiệp, khả năng tự phát triển nghề nghiệp và học tập suốt đời, tiếp cận các chuẩn mực giáo dục đại học Quốc tế, đóng góp tích cực vào sự phát triển nền kinh tế và xã hội tri thức của đất nước thông qua việc trang bị kiến thức, kỹ năng chính của chương trình đào tạo Kỹ thuật xây dựng, tư duy công nghệ, năng lực ứng dụng trí tuệ nhân tạo, tinh thần khởi nghiệp, đổi mới sáng tạo cho người học.'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2026-plus
  rag_answer: 'Năm học 2026-2027: [Tổng quan Chương trình đào tạo] Chương trình đào tạo ngành Kỹ thuật xây dựng (QH-2026-plus) (Mã ngành: 7580201 | Danh hiệu: Kỹ sư | Thời gian đào tạo: 4,5 năm | Đơn vị: Khoa Công nghệ Xây dựng – Giao thông): Mục tiêu chung của chương trình đào tạo Kỹ thuật xây dựng của Trường Đại học Công nghệ – Đại học Quốc gia Hà Nội là đào tạo Kỹ sư ch'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0045 -->
### GEN_TEM_0045 · temporal_specific · quy_che_nckh · 2026
**Câu hỏi:** Văn bản 'XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP' áp dụng cho năm học 2026-2027 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP' (năm học 2026-2027) được ban hành kèm theo số hiệu 1931/QĐ-ĐHCN ngày 07/08/2026.

```yaml
id: GEN_TEM_0045
category: temporal_specific
topic: quy_che_nckh
target_year: 2026
question: Văn bản 'XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP' áp dụng cho năm học 2026-2027 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
ground_truth_answer: Văn bản 'XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP' (năm học 2026-2027) được ban hành kèm theo số hiệu 1931/QĐ-ĐHCN ngày 07/08/2026.
key_facts:
- 1931/QĐ-ĐHCN
- 07/08/2026
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 1931/QĐ-ĐHCN.
source_doc_id: uet-2026-quy-dinh-xet-hoc-bong-kkht-2026-17a091722e
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: e1ec32e90a93b940dab8c73dc90c5f50d1f16f2b3e00b701d42af0eda312dfaf
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 1931/QĐ-ĐHCN ban hành ngày 07/08/2026, 7/8/2026. Điều 9. Hiệu lực thi hành Quy định này có hiệu lực thi hành kể từ ngày ký, áp dụng từ học kỳ I năm học 2026-2027 (xét kết quả học tập của học kỳ II năm học 2025-2026), và thay thế cho các văn bản được ban hành trước đó'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-xet-hoc-bong-kkht-2026-17a091722e
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 1931/QĐ-ĐHCN ban hành ngày 07/08/2026, 7/8/2026. Điều 9. Hiệu lực thi hành Quy định này có hiệu lực thi hành kể từ ngày ký, áp dụng từ học kỳ I năm học 2026-2027 (xét kết quả học tập của học kỳ II năm học 2025-2026), và thay thế cho các'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0012 -->
### GEN_ACT_0012 · active_rule · hoc_phi · 2026
**Câu hỏi:** Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Mạng máy tính và truyền thông dữ liệu (CN15) đóng mức học phí một năm và một tháng là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0012
category: active_rule
topic: hoc_phi
target_year: 2026
question: Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Mạng máy tính và truyền thông dữ liệu (CN15) đóng mức học phí một năm và một tháng là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Mạng máy tính và truyền thông dữ liệu
- CN15
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Mạng máy tính và truyền thông dữ liệu (CN15) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) năm học 2026-2027] Ngành Mạng máy tính và truyền thông dữ liệu (mã tuyển sinh CN15) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) năm học 2026-2027] Ngành Mạng máy tính và truyền thông dữ liệu (mã tuyển sinh CN15) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0002 -->
### GEN_SUP_0002 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Hệ thống thông tin (CN14) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Hệ thống thông tin (CN14) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0002
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Hệ thống thông tin (CN14) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Hệ thống thông tin (CN14) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Hệ thống thông tin
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Hệ thống thông tin (CN14) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2025-2026] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2026-2027] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2025-2026] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHC'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0003 -->
### GEN_SUP_0003 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Khoa học máy tính (CN8) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Khoa học máy tính (CN8) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0003
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Khoa học máy tính (CN8) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Khoa học máy tính (CN8) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Khoa học máy tính
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Khoa học máy tính (CN8) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Khoa học máy tính (mã CN8) năm học 2025-2026] Ngành Khoa học máy tính (mã tuyển sinh CN8) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Khoa học máy tính (mã CN8) năm học 2026-2027] Ngành Khoa học máy tính (mã tuyển sinh CN8) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Khoa học máy tính (mã CN8) năm học 2025-2026] Ngành Khoa học máy tính (mã tuyển sinh CN8) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). '
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0046 -->
### GEN_TEM_0046 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Công nghệ kỹ thuật cơ điện tử (CN6) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.

```yaml
id: GEN_TEM_0046
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Công nghệ kỹ thuật cơ điện tử (CN6) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.
key_facts:
- Công nghệ kỹ thuật cơ điện tử
- CN6
- 40.000.000 đồng/năm học
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm với mức 44.000.000 đồng/năm học của năm học 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Công nghệ kỹ thuật cơ điện tử (CN6) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) năm học 2025-2026] Ngành Công nghệ kỹ thuật cơ điện tử (mã tuyển sinh CN6) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) năm học 2025-2026] Ngành Công nghệ kỹ thuật cơ điện tử (mã tuyển sinh CN6) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0004 -->
### GEN_SUP_0004 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Kỹ thuật năng lượng (CN13) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Kỹ thuật năng lượng (CN13) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0004
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Kỹ thuật năng lượng (CN13) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Kỹ thuật năng lượng (CN13) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Kỹ thuật năng lượng
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Kỹ thuật năng lượng (CN13) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2025-2026] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2026-2027] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2025-2026] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-Đ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0013 -->
### GEN_ACT_0013 · active_rule · hoc_phi · 2026
**Câu hỏi:** Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Kỹ thuật Robot (CN17) đóng mức học phí một năm và một tháng là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Kỹ thuật Robot (mã CN17) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0013
category: active_rule
topic: hoc_phi
target_year: 2026
question: Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Kỹ thuật Robot (CN17) đóng mức học phí một năm và một tháng là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Kỹ thuật Robot (mã CN17) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Kỹ thuật Robot
- CN17
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Kỹ thuật Robot (CN17) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật Robot (mã CN17) năm học 2026-2027] Ngành Kỹ thuật Robot (mã tuyển sinh CN17) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Kỹ thuật Robot (mã CN17) năm học 2026-2027] Ngành Kỹ thuật Robot (mã tuyển sinh CN17) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0047 -->
### GEN_TEM_0047 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Kỹ thuật năng lượng (CN13) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Kỹ thuật năng lượng (mã CN13) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0047
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Kỹ thuật năng lượng (CN13) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Kỹ thuật năng lượng (mã CN13) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Kỹ thuật năng lượng
- CN13
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Kỹ thuật năng lượng (CN13).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Kỹ thuật năng lượng (CN13) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2024-2025] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2024-2025] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với k'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0048 -->
### GEN_TEM_0048 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Kỹ thuật điều khiển và tự động hóa (CN11) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Kỹ thuật điều khiển và tự động hóa (mã CN11) có mức học phí 32.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0048
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Kỹ thuật điều khiển và tự động hóa (CN11) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Kỹ thuật điều khiển và tự động hóa (mã CN11) có mức học phí 32.000.000 đồng/năm học.
key_facts:
- Kỹ thuật điều khiển và tự động hóa
- CN11
- 32.000.000 đồng/năm học
outdated_trap_answer: Nhầm với mức 34.000.000 đồng/năm học của năm học 2025-2026.
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Kỹ thuật điều khiển và tự động hóa (CN11) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật điều khiển và tự động hóa (mã CN11) năm học 2024-2025] Ngành Kỹ thuật điều khiển và tự động hóa (mã tuyển sinh CN11) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Kỹ thuật điều khiển và tự động hóa (mã CN11) năm học 2024-2025] Ngành Kỹ thuật điều khiển và tự động hóa (mã tuyển sinh CN11) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 765'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0049 -->
### GEN_TEM_0049 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Học phí đại học chính quy ngành Công nghệ nông nghiệp (mã CN10) trong năm học 2024-2025 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Công nghệ nông nghiệp (mã CN10) có mức học phí 32.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0049
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Học phí đại học chính quy ngành Công nghệ nông nghiệp (mã CN10) trong năm học 2024-2025 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Công nghệ nông nghiệp (mã CN10) có mức học phí 32.000.000 đồng/năm học.
key_facts:
- Công nghệ nông nghiệp
- CN10
- 32.000.000 đồng/năm học
outdated_trap_answer: Nhầm với mức 34.000.000 đồng/năm học của năm học 2025-2026.
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Công nghệ nông nghiệp (CN10) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2024-2025] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 510.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2024-2025] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 510.000 đồng/tín chỉ.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0005 -->
### GEN_SUP_0005 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Mức học phí đại học chính quy ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) ở năm học 2025-2026 là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (CN9) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0005
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Mức học phí đại học chính quy ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) ở năm học 2025-2026 là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (CN9) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Công nghệ kỹ thuật điện tử - viễn thông
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Công nghệ kỹ thuật điện tử - viễn thông (CN9) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) năm học 2025-2026] Ngành Công nghệ kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Kỹ thuật điện tử - viễn thông (mã CN9) năm học 2026-2027] Ngành Kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) năm học 2025-2026] Ngành Công nghệ kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0014 -->
### GEN_ACT_0014 · active_rule · hoc_phi · 2026
**Câu hỏi:** Mức học phí đại học chính quy ngành Kỹ thuật điện tử - viễn thông (mã CN9) áp dụng cho năm học 2026-2027 hiện nay là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Kỹ thuật điện tử - viễn thông (mã CN9) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0014
category: active_rule
topic: hoc_phi
target_year: 2026
question: Mức học phí đại học chính quy ngành Kỹ thuật điện tử - viễn thông (mã CN9) áp dụng cho năm học 2026-2027 hiện nay là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Kỹ thuật điện tử - viễn thông (mã CN9) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Kỹ thuật điện tử - viễn thông
- CN9
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Kỹ thuật điện tử - viễn thông (CN9) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật điện tử - viễn thông (mã CN9) năm học 2026-2027] Ngành Kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Kỹ thuật điện tử - viễn thông (mã CN9) năm học 2026-2027] Ngành Kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 23'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0050 -->
### GEN_TEM_0050 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Trí tuệ nhân tạo (CN12) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Trí tuệ nhân tạo (mã CN12) có mức học phí 34.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0050
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Trí tuệ nhân tạo (CN12) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Trí tuệ nhân tạo (mã CN12) có mức học phí 34.000.000 đồng/năm học.
key_facts:
- Trí tuệ nhân tạo
- CN12
- 34.000.000 đồng/năm học
outdated_trap_answer: Mức năm học 2024-2025 là 32.000.000 đồng/năm học (đã cũ, không phải mức năm 2025-2026).
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Trí tuệ nhân tạo (CN12) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Trí tuệ nhân tạo (mã CN12) năm học 2025-2026] Ngành Trí tuệ nhân tạo (mã tuyển sinh CN12) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Trí tuệ nhân tạo (mã CN12) năm học 2025-2026] Ngành Trí tuệ nhân tạo (mã tuyển sinh CN12) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0015 -->
### GEN_ACT_0015 · active_rule · hoc_phi · 2026
**Câu hỏi:** Mức học phí đại học chính quy ngành Hệ thống thông tin (mã CN14) áp dụng cho năm học 2026-2027 hiện nay là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Hệ thống thông tin (mã CN14) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0015
category: active_rule
topic: hoc_phi
target_year: 2026
question: Mức học phí đại học chính quy ngành Hệ thống thông tin (mã CN14) áp dụng cho năm học 2026-2027 hiện nay là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Hệ thống thông tin (mã CN14) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Hệ thống thông tin
- CN14
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Hệ thống thông tin (CN14) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2026-2027] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2026-2027] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0051 -->
### GEN_TEM_0051 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Cơ kỹ thuật (CN4) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Cơ kỹ thuật (mã CN4) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0051
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Cơ kỹ thuật (CN4) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Cơ kỹ thuật (mã CN4) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Cơ kỹ thuật
- CN4
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Cơ kỹ thuật (CN4).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Cơ kỹ thuật (CN4) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Cơ kỹ thuật (mã CN4) năm học 2024-2025] Ngành Cơ kỹ thuật (mã tuyển sinh CN4) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Cơ kỹ thuật (mã CN4) năm học 2024-2025] Ngành Cơ kỹ thuật (mã tuyển sinh CN4) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ '
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0006 -->
### GEN_SUP_0006 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Mức học phí đại học chính quy ngành Công nghệ thông tin (mã CN1) ở năm học 2025-2026 là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Công nghệ thông tin (CN1) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0006
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Mức học phí đại học chính quy ngành Công nghệ thông tin (mã CN1) ở năm học 2025-2026 là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Công nghệ thông tin (CN1) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Công nghệ thông tin
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Công nghệ thông tin (CN1) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ thông tin (mã CN1) năm học 2025-2026] Ngành Công nghệ thông tin (mã tuyển sinh CN1) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Công nghệ thông tin (mã CN1) năm học 2026-2027] Ngành Công nghệ thông tin (mã tuyển sinh CN1) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Công nghệ thông tin (mã CN1) năm học 2025-2026] Ngành Công nghệ thông tin (mã tuyển sinh CN1) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHC'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0052 -->
### GEN_TEM_0052 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Hệ thống thông tin (CN14) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Hệ thống thông tin (mã CN14) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.

```yaml
id: GEN_TEM_0052
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Hệ thống thông tin (CN14) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Hệ thống thông tin (mã CN14) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.
key_facts:
- Hệ thống thông tin
- CN14
- 40.000.000 đồng/năm học
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm với mức 44.000.000 đồng/năm học của năm học 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Hệ thống thông tin (CN14) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2025-2026] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Hệ thống thông tin (mã CN14) năm học 2025-2026] Ngành Hệ thống thông tin (mã tuyển sinh CN14) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với k'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0053 -->
### GEN_TEM_0053 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Học phí đại học chính quy ngành Kỹ thuật năng lượng (mã CN13) trong năm học 2025-2026 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Kỹ thuật năng lượng (mã CN13) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.

```yaml
id: GEN_TEM_0053
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Học phí đại học chính quy ngành Kỹ thuật năng lượng (mã CN13) trong năm học 2025-2026 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Kỹ thuật năng lượng (mã CN13) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.
key_facts:
- Kỹ thuật năng lượng
- CN13
- 40.000.000 đồng/năm học
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm với mức 44.000.000 đồng/năm học của năm học 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Kỹ thuật năng lượng (CN13) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2025-2026] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2025-2026] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0054 -->
### GEN_TEM_0054 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ kỹ thuật điện tử - viễn thông (CN9) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0054
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ kỹ thuật điện tử - viễn thông (CN9) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Công nghệ kỹ thuật điện tử - viễn thông
- CN9
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Công nghệ kỹ thuật điện tử - viễn thông (CN9).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (CN9) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) năm học 2024-2025] Ngành Công nghệ kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ kỹ thuật điện tử - viễn thông (mã CN9) năm học 2024-2025] Ngành Công nghệ kỹ thuật điện tử - viễn thông (mã tuyển sinh CN9) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín '
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0055 -->
### GEN_TEM_0055 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Học phí đại học chính quy ngành Công nghệ kỹ thuật sinh học (mã CN21) trong năm học 2025-2026 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Công nghệ kỹ thuật sinh học (mã CN21) có mức học phí 34.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0055
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Học phí đại học chính quy ngành Công nghệ kỹ thuật sinh học (mã CN21) trong năm học 2025-2026 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Công nghệ kỹ thuật sinh học (mã CN21) có mức học phí 34.000.000 đồng/năm học.
key_facts:
- Công nghệ kỹ thuật sinh học
- CN21
- 34.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Công nghệ kỹ thuật sinh học (CN21).
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Công nghệ kỹ thuật sinh học (CN21) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật sinh học (mã CN21) năm học 2025-2026] Ngành Công nghệ kỹ thuật sinh học (mã tuyển sinh CN21) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ kỹ thuật sinh học (mã CN21) năm học 2025-2026] Ngành Công nghệ kỹ thuật sinh học (mã tuyển sinh CN21) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0007 -->
### GEN_SUP_0007 · superseded_rule · hoc_phi · 2024
**Câu hỏi:** Trước khi bước sang năm học 2025-2026, mức học phí năm học 2024-2025 của ngành Công nghệ nông nghiệp (CN10) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2025-2026?

**Đáp án chuẩn:** Ở năm học 2024-2025, mức học phí ngành Công nghệ nông nghiệp (CN10) là 32.000.000 đồng/năm học; sang năm học 2025-2026, mức thu đã thay đổi thành 34.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0007
category: superseded_rule
topic: hoc_phi
target_year: 2024
question: Trước khi bước sang năm học 2025-2026, mức học phí năm học 2024-2025 của ngành Công nghệ nông nghiệp (CN10) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2025-2026?
ground_truth_answer: Ở năm học 2024-2025, mức học phí ngành Công nghệ nông nghiệp (CN10) là 32.000.000 đồng/năm học; sang năm học 2025-2026, mức thu đã thay đổi thành 34.000.000 đồng/năm học.
key_facts:
- Công nghệ nông nghiệp
- 32.000.000 đồng/năm học
- 34.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 32.000.000 đồng/năm học của năm 2024-2025 vẫn giữ nguyên trong năm 2025-2026.
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Đối chiếu học phí Công nghệ nông nghiệp (CN10) 2024-2025 -> 2025-2026
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2024-2025] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 510.000 đồng/tín chỉ. | [Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2025-2026] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 2.000.000 đồng/tháng (545.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  - uet-2022-dinh-muc-hoc-phi-dao-tao-dai-hoc-2022-aafa0d8e79
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  rag_answer: 'Theo quy định cũ trước đây năm học 2024-2025 (đã bị thay thế): [Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2024-2025] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2024-2025 là 32.000.000 đồng/năm học (học lại/cải thiện: 869.000 đồng/tín chỉ). Đối với khóa cũ QH-2022 hệ chuẩn: 510.000 đồng/tín'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0056 -->
### GEN_TEM_0056 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Theo quy định học phí năm học 2025-2026 của UET, sinh viên CTĐT chất lượng cao theo Thông tư 23 học lần đầu đóng bao nhiêu tiền một tháng và mỗi tín chỉ?

**Đáp án chuẩn:** Trong năm học 2025-2026, mức học phí học lần đầu của CTĐT chất lượng cao theo Thông tư 23 là 3.500.000 đồng/tháng (tương đương 800.000 đồng/tín chỉ).

```yaml
id: GEN_TEM_0056
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Theo quy định học phí năm học 2025-2026 của UET, sinh viên CTĐT chất lượng cao theo Thông tư 23 học lần đầu đóng bao nhiêu tiền một tháng và mỗi tín chỉ?
ground_truth_answer: Trong năm học 2025-2026, mức học phí học lần đầu của CTĐT chất lượng cao theo Thông tư 23 là 3.500.000 đồng/tháng (tương đương 800.000 đồng/tín chỉ).
key_facts:
- 3.500.000 đồng/tháng
- 800.000 đồng/tín chỉ
- Thông tư 23
outdated_trap_answer: Lấy nhầm định mức năm học 2026-2027 thay vì mức năm học 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Bảng định mức học phí đại học (CTĐT chất lượng cao theo Thông tư 23) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[ĐẠI HỌC | A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC] Các CTĐT tuyển sinh năm 2022 (QH-2022) (khóa QH-2022) | Các CTĐT chất lượng cao theo Thông tư 23 (CLC TT23) | Theo tháng: 3.500.000 đồng/tháng | Theo tín chỉ: 800.000 đồng/tín chỉ | Học lại, cải thiện điểm, tự chọn tự do, bằng kép (theo số tín chỉ đăng ký thực tế): 800.000 đồng/tín chỉ | Theo tín chỉ: 800.000 đồng/tín chỉ'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [ĐẠI HỌC | A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC] Các CTĐT tuyển sinh năm 2022 (QH-2022) (khóa QH-2022) | Các CTĐT chất lượng cao theo Thông tư 23 (CLC TT23) | Theo tháng: 3.500.000 đồng/tháng | Theo tín chỉ: 800.000 đồng/tín chỉ | Học lại, cải thiện điểm, tự chọn tự do, bằng kép (theo số tín chỉ đăng ký th'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0016 -->
### GEN_ACT_0016 · active_rule · hoc_phi · 2026
**Câu hỏi:** Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Cơ kỹ thuật (CN4) đóng mức học phí một năm và một tháng là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Cơ kỹ thuật (mã CN4) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0016
category: active_rule
topic: hoc_phi
target_year: 2026
question: Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Cơ kỹ thuật (CN4) đóng mức học phí một năm và một tháng là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Cơ kỹ thuật (mã CN4) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Cơ kỹ thuật
- CN4
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Cơ kỹ thuật (CN4) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Cơ kỹ thuật (mã CN4) năm học 2026-2027] Ngành Cơ kỹ thuật (mã tuyển sinh CN4) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Cơ kỹ thuật (mã CN4) năm học 2026-2027] Ngành Cơ kỹ thuật (mã tuyển sinh CN4) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0057 -->
### GEN_TEM_0057 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Công nghệ nông nghiệp (CN10) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Công nghệ nông nghiệp (mã CN10) có mức học phí 34.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0057
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Công nghệ nông nghiệp (CN10) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Công nghệ nông nghiệp (mã CN10) có mức học phí 34.000.000 đồng/năm học.
key_facts:
- Công nghệ nông nghiệp
- CN10
- 34.000.000 đồng/năm học
outdated_trap_answer: Mức năm học 2024-2025 là 32.000.000 đồng/năm học (đã cũ, không phải mức năm 2025-2026).
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Công nghệ nông nghiệp (CN10) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2025-2026] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 2.000.000 đồng/tháng (545.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ nông nghiệp (mã CN10) năm học 2025-2026] Ngành Công nghệ nông nghiệp (mã tuyển sinh CN10) thuộc nhóm CTĐT chuẩn: mức học phí năm học 2025-2026 là 34.000.000 đồng/năm học. Đối với khóa cũ QH-2022 hệ chuẩn: 2.000.000 đồng/tháng (545.000 đồng/tín chỉ).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0058 -->
### GEN_TEM_0058 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Theo quy định học phí năm học 2025-2026 của UET, sinh viên CTĐT chuẩn khóa QH-2022 các ngành còn lại học lần đầu đóng bao nhiêu tiền một tháng và mỗi tín chỉ?

**Đáp án chuẩn:** Trong năm học 2025-2026, mức học phí học lần đầu của CTĐT chuẩn khóa QH-2022 các ngành còn lại là 3.000.000 đồng/tháng (tương đương 816.000 đồng/tín chỉ).

```yaml
id: GEN_TEM_0058
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Theo quy định học phí năm học 2025-2026 của UET, sinh viên CTĐT chuẩn khóa QH-2022 các ngành còn lại học lần đầu đóng bao nhiêu tiền một tháng và mỗi tín chỉ?
ground_truth_answer: Trong năm học 2025-2026, mức học phí học lần đầu của CTĐT chuẩn khóa QH-2022 các ngành còn lại là 3.000.000 đồng/tháng (tương đương 816.000 đồng/tín chỉ).
key_facts:
- 3.000.000 đồng/tháng
- 816.000 đồng/tín chỉ
- QH-2022
outdated_trap_answer: Lấy nhầm định mức năm học 2026-2027 thay vì mức năm học 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Bảng định mức học phí đại học (CTĐT chuẩn khóa QH-2022 các ngành còn lại) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[ĐẠI HỌC | A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC] Các CTĐT tuyển sinh năm 2022 (QH-2022) (khóa QH-2022) | Các ngành còn lại (các ngành còn lại / khác) | Theo tháng: 3.000.000 đồng/tháng | Theo tín chỉ: 816.000 đồng/tín chỉ | Học lại, cải thiện điểm, tự chọn tự do, bằng kép (theo số tín chỉ đăng ký thực tế): 816.000 đồng/tín chỉ | Theo tín chỉ: 816.000 đồng/tín chỉ (các ngành còn lại / khác)'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [ĐẠI HỌC | A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC] Các CTĐT tuyển sinh năm 2022 (QH-2022) (khóa QH-2022) | Các ngành còn lại (các ngành còn lại / khác) | Theo tháng: 3.000.000 đồng/tháng | Theo tín chỉ: 816.000 đồng/tín chỉ | Học lại, cải thiện điểm, tự chọn tự do, bằng kép (theo số tín chỉ đăng ký thực tế):'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0059 -->
### GEN_TEM_0059 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Học phí đại học chính quy ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) trong năm học 2024-2025 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0059
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Học phí đại học chính quy ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) trong năm học 2024-2025 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Công nghệ kỹ thuật cơ điện tử
- CN6
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Công nghệ kỹ thuật cơ điện tử (CN6).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Công nghệ kỹ thuật cơ điện tử (CN6) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) năm học 2024-2025] Ngành Công nghệ kỹ thuật cơ điện tử (mã tuyển sinh CN6) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 765.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ kỹ thuật cơ điện tử (mã CN6) năm học 2024-2025] Ngành Công nghệ kỹ thuật cơ điện tử (mã tuyển sinh CN6) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0008 -->
### GEN_SUP_0008 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Công nghệ kỹ thuật xây dựng (CN5) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Công nghệ kỹ thuật xây dựng (CN5) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0008
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Trước khi bước sang năm học 2026-2027, mức học phí năm học 2025-2026 của ngành Công nghệ kỹ thuật xây dựng (CN5) là bao nhiêu và đã thay đổi thành mức nào trong năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Công nghệ kỹ thuật xây dựng (CN5) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Công nghệ kỹ thuật xây dựng
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Công nghệ kỹ thuật xây dựng (CN5) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật xây dựng (mã CN5) năm học 2025-2026] Ngành Công nghệ kỹ thuật xây dựng (mã tuyển sinh CN5) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 2.500.000 đồng/tháng (677.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Kỹ thuật xây dựng (mã CN5) năm học 2026-2027] Ngành Kỹ thuật xây dựng (mã tuyển sinh CN5) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 2.700.000 đồng/tháng (731.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Công nghệ kỹ thuật xây dựng (mã CN5) năm học 2025-2026] Ngành Công nghệ kỹ thuật xây dựng (mã tuyển sinh CN5) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ the'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0060 -->
### GEN_TEM_0060 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Công nghệ thông tin (CN1) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Công nghệ thông tin (mã CN1) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.

```yaml
id: GEN_TEM_0060
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Năm tuyển sinh 2025 (năm học 2025-2026), mức học phí dự kiến đối với ngành Công nghệ thông tin (CN1) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Công nghệ thông tin (mã CN1) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.
key_facts:
- Công nghệ thông tin
- CN1
- 40.000.000 đồng/năm học
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm với mức 44.000.000 đồng/năm học của năm học 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Công nghệ thông tin (CN1) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Công nghệ thông tin (mã CN1) năm học 2025-2026] Ngành Công nghệ thông tin (mã tuyển sinh CN1) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ thông tin (mã CN1) năm học 2025-2026] Ngành Công nghệ thông tin (mã tuyển sinh CN1) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với k'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0061 -->
### GEN_TEM_0061 · temporal_specific · hoc_phi · 2024
**Câu hỏi:** Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ kỹ thuật xây dựng (CN5) là bao nhiêu một năm?

**Đáp án chuẩn:** Theo quy định năm học 2024-2025, ngành Công nghệ kỹ thuật xây dựng (mã CN5) có mức học phí 40.000.000 đồng/năm học.

```yaml
id: GEN_TEM_0061
category: temporal_specific
topic: hoc_phi
target_year: 2024
question: Năm tuyển sinh 2024 (năm học 2024-2025), mức học phí dự kiến đối với ngành Công nghệ kỹ thuật xây dựng (CN5) là bao nhiêu một năm?
ground_truth_answer: Theo quy định năm học 2024-2025, ngành Công nghệ kỹ thuật xây dựng (mã CN5) có mức học phí 40.000.000 đồng/năm học.
key_facts:
- Công nghệ kỹ thuật xây dựng
- CN5
- 40.000.000 đồng/năm học
outdated_trap_answer: Nhầm mức thu của nhóm ngành khác không thuộc diện áp dụng cho Công nghệ kỹ thuật xây dựng (CN5).
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Tổng hợp học phí ngành Công nghệ kỹ thuật xây dựng (CN5) năm học 2024-2025
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Tổng hợp học phí ngành Công nghệ kỹ thuật xây dựng (mã CN5) năm học 2024-2025] Ngành Công nghệ kỹ thuật xây dựng (mã tuyển sinh CN5) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQGHN). Đối với khóa cũ QH-2022 hệ chuẩn: 634.000 đồng/tín chỉ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - de_an_ts_2024
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Công nghệ kỹ thuật xây dựng (mã CN5) năm học 2024-2025] Ngành Công nghệ kỹ thuật xây dựng (mã tuyển sinh CN5) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2024-2025 là 40.000.000 đồng/năm học (học lại/cải thiện 1.076.000 đồng/tín chỉ theo QĐ 3568/QĐ-ĐHQG'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0062 -->
### GEN_TEM_0062 · temporal_specific · hoc_phi · 2025
**Câu hỏi:** Học phí đại học chính quy ngành Vật lý kỹ thuật (mã CN3) trong năm học 2025-2026 được quy định ở mức bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2025-2026, ngành Vật lý kỹ thuật (mã CN3) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.

```yaml
id: GEN_TEM_0062
category: temporal_specific
topic: hoc_phi
target_year: 2025
question: Học phí đại học chính quy ngành Vật lý kỹ thuật (mã CN3) trong năm học 2025-2026 được quy định ở mức bao nhiêu?
ground_truth_answer: Theo quy định năm học 2025-2026, ngành Vật lý kỹ thuật (mã CN3) có mức học phí 40.000.000 đồng/năm học, 4.000.000 đồng/tháng.
key_facts:
- Vật lý kỹ thuật
- CN3
- 40.000.000 đồng/năm học
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm với mức 44.000.000 đồng/năm học của năm học 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Tổng hợp học phí ngành Vật lý kỹ thuật (CN3) năm học 2025-2026
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Vật lý kỹ thuật (mã CN3) năm học 2025-2026] Ngành Vật lý kỹ thuật (mã tuyển sinh CN3) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp học phí ngành Vật lý kỹ thuật (mã CN3) năm học 2025-2026] Ngành Vật lý kỹ thuật (mã tuyển sinh CN3) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ Q'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0017 -->
### GEN_ACT_0017 · active_rule · hoc_phi · 2026
**Câu hỏi:** Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Kỹ thuật năng lượng (CN13) đóng mức học phí một năm và một tháng là bao nhiêu?

**Đáp án chuẩn:** Theo quy định năm học 2026-2027, ngành Kỹ thuật năng lượng (mã CN13) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.

```yaml
id: GEN_ACT_0017
category: active_rule
topic: hoc_phi
target_year: 2026
question: Trong năm học 2026-2027, sinh viên tuyển sinh mới ngành Kỹ thuật năng lượng (CN13) đóng mức học phí một năm và một tháng là bao nhiêu?
ground_truth_answer: Theo quy định năm học 2026-2027, ngành Kỹ thuật năng lượng (mã CN13) có mức học phí 44.000.000 đồng/năm học, 4.400.000 đồng/tháng.
key_facts:
- Kỹ thuật năng lượng
- CN13
- 44.000.000 đồng/năm học
- 4.400.000 đồng/tháng
outdated_trap_answer: Mức năm học 2025-2026 là 40.000.000 đồng/năm học (đã cũ, không phải mức năm 2026-2027).
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Tổng hợp học phí ngành Kỹ thuật năng lượng (CN13) năm học 2026-2027
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2026-2027] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  - thong_tin_tuyen_sinh_2026
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp học phí ngành Kỹ thuật năng lượng (mã CN13) năm học 2026-2027] Ngành Kỹ thuật năng lượng (mã tuyển sinh CN13) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối v'
```
<!-- qa:end -->

<!-- qa:start id=GEN_SUP_0009 -->
### GEN_SUP_0009 · superseded_rule · hoc_phi · 2025
**Câu hỏi:** Mức học phí đại học chính quy ngành Kỹ thuật Robot (mã CN17) ở năm học 2025-2026 là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học 2026-2027?

**Đáp án chuẩn:** Ở năm học 2025-2026, mức học phí ngành Kỹ thuật Robot (CN17) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.

```yaml
id: GEN_SUP_0009
category: superseded_rule
topic: hoc_phi
target_year: 2025
question: Mức học phí đại học chính quy ngành Kỹ thuật Robot (mã CN17) ở năm học 2025-2026 là bao nhiêu trước khi được điều chỉnh sang mức mới của năm học 2026-2027?
ground_truth_answer: Ở năm học 2025-2026, mức học phí ngành Kỹ thuật Robot (CN17) là 40.000.000 đồng/năm học; sang năm học 2026-2027, mức thu đã thay đổi thành 44.000.000 đồng/năm học.
key_facts:
- Kỹ thuật Robot
- 40.000.000 đồng/năm học
- 44.000.000 đồng/năm học
outdated_trap_answer: Khẳng định mức cũ 40.000.000 đồng/năm học của năm 2025-2026 vẫn giữ nguyên trong năm 2026-2027.
source_doc_id: uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
source_clause: Đối chiếu học phí Kỹ thuật Robot (CN17) 2025-2026 -> 2026-2027
source_sha256: 377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c
evidence_quote: '[Tổng hợp học phí ngành Kỹ thuật Robot (mã CN17) năm học 2025-2026] Ngành Kỹ thuật Robot (mã tuyển sinh CN17) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.000.000 đồng/tháng (816.000 đồng/tín chỉ). | [Tổng hợp học phí ngành Kỹ thuật Robot (mã CN17) năm học 2026-2027] Ngành Kỹ thuật Robot (mã tuyển sinh CN17) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2026-2027 là 44.000.000 đồng/năm học (4.400.000 đồng/tháng; 1.188.000 đồng/tín chỉ theo QĐ 2377/QĐ-ĐHCN). Đối với khóa cũ QH-2022 hệ chuẩn: 3.200.000 đồng/tháng (860.000 đồng/tín chỉ).'
sha_tier: registered
review_status: candidate
paraphrased: false
paired_newer_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-thu-hoc-phi-2025-8c1e354bf2
  - thong_tin_tuyen_sinh_dai_hoc_2025
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Theo quy định cũ trước đây năm học 2025-2026 (đã bị thay thế): [Tổng hợp học phí ngành Kỹ thuật Robot (mã CN17) năm học 2025-2026] Ngành Kỹ thuật Robot (mã tuyển sinh CN17) thuộc nhóm CTĐT theo định mức kinh tế kỹ thuật (ĐMKTKT): mức học phí năm học 2025-2026 là 40.000.000 đồng/năm học (4.000.000 đồng/tháng; 1.079.000 đồng/tín chỉ theo QĐ 2080/QĐ-ĐHCN). Đối '
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0063 -->
### GEN_TEM_0063 · temporal_specific · diem_chuan · 2025
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ sinh học (mã CN21) năm 2025 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2025, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ sinh học (mã xét tuyển CN21) là 22.13 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0063
category: temporal_specific
topic: diem_chuan
target_year: 2025
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ sinh học (mã CN21) năm 2025 của UET là bao nhiêu?
ground_truth_answer: Năm 2025, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ sinh học (mã xét tuyển CN21) là 22.13 điểm (thang điểm 30).
key_facts:
- Công nghệ sinh học
- CN21
- '22.13'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2026 là 22,48 điểm.
source_doc_id: diem_trung_tuyen_2025
source_clause: Bảng điểm trúng tuyển năm 2025, mã CN21
source_sha256: 91dc6859837b39f916942af4918408723d8362f4b4b7e01acaa9c59735605370
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2025] Ngành Công nghệ sinh học (mã xét tuyển CN21): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2025 là 22.13 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - diem_trung_tuyen_2025
  rag_answer: 'Năm học 2025-2026: [Điểm chuẩn / Điểm trúng tuyển năm 2025] Ngành Công nghệ sinh học (mã xét tuyển CN21): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2025 là 22.13 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0064 -->
### GEN_TEM_0064 · temporal_specific · diem_chuan · 2022
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ Hàng không vũ trụ (mã CN7) năm 2022 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2022, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7) là 23 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0064
category: temporal_specific
topic: diem_chuan
target_year: 2022
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Công nghệ Hàng không vũ trụ (mã CN7) năm 2022 của UET là bao nhiêu?
ground_truth_answer: Năm 2022, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7) là 23 điểm (thang điểm 30).
key_facts:
- Công nghệ Hàng không vũ trụ
- CN7
- '23'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2023 là 24.1 điểm.
source_doc_id: diem_trung_tuyen_2022
source_clause: Bảng điểm trúng tuyển năm 2022, mã CN7
source_sha256: 5e098c970d3e9d80db448070ce8ee86ddd9beca1d28cc531af174bacf2a55bf8
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2022] Ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7): THPT 23 điểm, ĐGNL (HSA) 21.5 điểm, SAT 26.5 điểm, IELTS 22 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - diem_trung_tuyen_2022
  rag_answer: 'Năm học 2022-2023: [Điểm chuẩn / Điểm trúng tuyển năm 2022] Ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7): THPT 23 điểm, ĐGNL (HSA) 21.5 điểm, SAT 26.5 điểm, IELTS 22 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0065 -->
### GEN_TEM_0065 · temporal_specific · diem_chuan · 2023
**Câu hỏi:** Năm 2023, ngành Công nghệ Hàng không vũ trụ (CN7) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7) là 24.1 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0065
category: temporal_specific
topic: diem_chuan
target_year: 2023
question: Năm 2023, ngành Công nghệ Hàng không vũ trụ (CN7) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2023, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7) là 24.1 điểm (thang điểm 30).
key_facts:
- Công nghệ Hàng không vũ trụ
- CN7
- '24.1'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2022 là 23 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_theo_thpt_2023
source_clause: Bảng điểm trúng tuyển năm 2023, mã CN7
source_sha256: dd4718c83e9a5686da520da40bfe3d1237b98eb5b672a13f62b6fedcf1d6c014
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 24.1 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_theo_thpt_2023
  - thong_bao_diem_trung_tuyen_theo_phuong-thuc_khac_2023
  rag_answer: 'Năm học 2023-2024: [Điểm chuẩn / Điểm trúng tuyển năm 2023] Ngành Công nghệ Hàng không vũ trụ (mã xét tuyển CN7): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2023 là 24.1 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0066 -->
### GEN_TEM_0066 · temporal_specific · diem_chuan · 2024
**Câu hỏi:** Năm 2024, ngành Thiết kế công nghiệp và đồ họa (CN18) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Thiết kế công nghiệp và đồ họa (mã xét tuyển CN18) là 24,64 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0066
category: temporal_specific
topic: diem_chuan
target_year: 2024
question: Năm 2024, ngành Thiết kế công nghiệp và đồ họa (CN18) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Thiết kế công nghiệp và đồ họa (mã xét tuyển CN18) là 24,64 điểm (thang điểm 30).
key_facts:
- Thiết kế công nghiệp và đồ họa
- CN18
- 24,64
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 24.20 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2024
source_clause: Bảng điểm trúng tuyển năm 2024, mã CN18
source_sha256: bb90e841bc4b438ca103863287730d148373bc53faab4da37a945e58a1e51be4
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Thiết kế công nghiệp và đồ họa (mã xét tuyển CN18): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 24,64 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2024
  rag_answer: 'Năm học 2024-2025: [Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Thiết kế công nghiệp và đồ họa (mã xét tuyển CN18): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 24,64 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0067 -->
### GEN_TEM_0067 · temporal_specific · diem_chuan · 2022
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Trí tuệ nhân tạo (mã CN12) năm 2022 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2022, điểm chuẩn trúng tuyển đại học chính quy ngành Trí tuệ nhân tạo (mã xét tuyển CN12) là 27 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0067
category: temporal_specific
topic: diem_chuan
target_year: 2022
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Trí tuệ nhân tạo (mã CN12) năm 2022 của UET là bao nhiêu?
ground_truth_answer: Năm 2022, điểm chuẩn trúng tuyển đại học chính quy ngành Trí tuệ nhân tạo (mã xét tuyển CN12) là 27 điểm (thang điểm 30).
key_facts:
- Trí tuệ nhân tạo
- CN12
- '27'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2023 là 27.2 điểm.
source_doc_id: diem_trung_tuyen_2022
source_clause: Bảng điểm trúng tuyển năm 2022, mã CN12
source_sha256: 5e098c970d3e9d80db448070ce8ee86ddd9beca1d28cc531af174bacf2a55bf8
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2022] Ngành Trí tuệ nhân tạo (mã xét tuyển CN12): THPT 27 điểm, ĐGNL (HSA) 23.5 điểm, SAT 27.5 điểm, IELTS 26 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - diem_trung_tuyen_2022
  rag_answer: 'Năm học 2022-2023: [Điểm chuẩn / Điểm trúng tuyển năm 2022] Ngành Trí tuệ nhân tạo (mã xét tuyển CN12): THPT 27 điểm, ĐGNL (HSA) 23.5 điểm, SAT 27.5 điểm, IELTS 26 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0068 -->
### GEN_TEM_0068 · temporal_specific · diem_chuan · 2022
**Câu hỏi:** Năm 2022, ngành Công nghệ kỹ thuật xây dựng (CN5) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2022, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5) là 22 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0068
category: temporal_specific
topic: diem_chuan
target_year: 2022
question: Năm 2022, ngành Công nghệ kỹ thuật xây dựng (CN5) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2022, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5) là 22 điểm (thang điểm 30).
key_facts:
- Công nghệ kỹ thuật xây dựng
- CN5
- '22'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2023 là 23.1 điểm.
source_doc_id: diem_trung_tuyen_2022
source_clause: Bảng điểm trúng tuyển năm 2022, mã CN5
source_sha256: 5e098c970d3e9d80db448070ce8ee86ddd9beca1d28cc531af174bacf2a55bf8
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2022] Ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5): THPT 22 điểm, ĐGNL (HSA) 20 điểm, SAT 23 điểm, IELTS 22 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - diem_trung_tuyen_2022
  rag_answer: 'Năm học 2022-2023: [Điểm chuẩn / Điểm trúng tuyển năm 2022] Ngành Công nghệ kỹ thuật xây dựng (mã xét tuyển CN5): THPT 22 điểm, ĐGNL (HSA) 20 điểm, SAT 23 điểm, IELTS 22 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0069 -->
### GEN_TEM_0069 · temporal_specific · diem_chuan · 2026
**Câu hỏi:** Năm 2026, ngành Công nghệ nông nghiệp (CN10) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ nông nghiệp (mã xét tuyển CN10) là 22 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0069
category: temporal_specific
topic: diem_chuan
target_year: 2026
question: Năm 2026, ngành Công nghệ nông nghiệp (CN10) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ nông nghiệp (mã xét tuyển CN10) là 22 điểm (thang điểm 30).
key_facts:
- Công nghệ nông nghiệp
- CN10
- '22'
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 22.00 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2026
source_clause: Bảng điểm trúng tuyển năm 2026, mã CN10
source_sha256: d189b953e7fab7c459167a7d21d0a7c4c28eea5ef128e82af0e42a9695b3d0f6
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Công nghệ nông nghiệp (mã xét tuyển CN10): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 22 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2026
  rag_answer: 'Năm học 2026-2027: [Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Công nghệ nông nghiệp (mã xét tuyển CN10): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 22 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0070 -->
### GEN_TEM_0070 · temporal_specific · diem_chuan · 2026
**Câu hỏi:** Năm 2026, ngành Kỹ thuật xây dựng (CN5) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật xây dựng (mã xét tuyển CN5) là 22,51 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0070
category: temporal_specific
topic: diem_chuan
target_year: 2026
question: Năm 2026, ngành Kỹ thuật xây dựng (CN5) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Kỹ thuật xây dựng (mã xét tuyển CN5) là 22,51 điểm (thang điểm 30).
key_facts:
- Kỹ thuật xây dựng
- CN5
- 22,51
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 22.25 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2026
source_clause: Bảng điểm trúng tuyển năm 2026, mã CN5
source_sha256: d189b953e7fab7c459167a7d21d0a7c4c28eea5ef128e82af0e42a9695b3d0f6
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Kỹ thuật xây dựng (mã xét tuyển CN5): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 22,51 điểm (tiêu chí phụ: NV<=6) (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2026
  rag_answer: 'Năm học 2026-2027: [Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Kỹ thuật xây dựng (mã xét tuyển CN5): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 22,51 điểm (tiêu chí phụ: NV<=6) (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0071 -->
### GEN_TEM_0071 · temporal_specific · diem_chuan · 2024
**Câu hỏi:** Năm 2024, ngành Khoa học máy tính (CN8) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Khoa học máy tính (mã xét tuyển CN8) là 27,58 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0071
category: temporal_specific
topic: diem_chuan
target_year: 2024
question: Năm 2024, ngành Khoa học máy tính (CN8) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Khoa học máy tính (mã xét tuyển CN8) là 27,58 điểm (thang điểm 30).
key_facts:
- Khoa học máy tính
- CN8
- 27,58
outdated_trap_answer: Nhầm với điểm chuẩn năm 2023 là 27.25 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2024
source_clause: Bảng điểm trúng tuyển năm 2024, mã CN8
source_sha256: bb90e841bc4b438ca103863287730d148373bc53faab4da37a945e58a1e51be4
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Khoa học máy tính (mã xét tuyển CN8): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 27,58 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2024
  rag_answer: 'Năm học 2024-2025: [Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Khoa học máy tính (mã xét tuyển CN8): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 27,58 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0072 -->
### GEN_TEM_0072 · temporal_specific · diem_chuan · 2026
**Câu hỏi:** Năm 2026, ngành Công nghệ sinh học (CN21) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ sinh học (mã xét tuyển CN21) là 22,48 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0072
category: temporal_specific
topic: diem_chuan
target_year: 2026
question: Năm 2026, ngành Công nghệ sinh học (CN21) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2026, điểm chuẩn trúng tuyển đại học chính quy ngành Công nghệ sinh học (mã xét tuyển CN21) là 22,48 điểm (thang điểm 30).
key_facts:
- Công nghệ sinh học
- CN21
- 22,48
outdated_trap_answer: Nhầm với điểm chuẩn năm 2025 là 22.13 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2026
source_clause: Bảng điểm trúng tuyển năm 2026, mã CN21
source_sha256: d189b953e7fab7c459167a7d21d0a7c4c28eea5ef128e82af0e42a9695b3d0f6
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Công nghệ sinh học (mã xét tuyển CN21): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 22,48 điểm (tiêu chí phụ: NV<=4) (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2026
  rag_answer: 'Năm học 2026-2027: [Điểm chuẩn / Điểm trúng tuyển năm 2026] Ngành Công nghệ sinh học (mã xét tuyển CN21): Điểm chuẩn / điểm trúng tuyển đại học chính quy năm 2026 là 22,48 điểm (tiêu chí phụ: NV<=4) (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0073 -->
### GEN_TEM_0073 · temporal_specific · diem_chuan · 2024
**Câu hỏi:** Năm 2024, ngành Vật lý kỹ thuật (CN3) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?

**Đáp án chuẩn:** Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Vật lý kỹ thuật (mã xét tuyển CN3) là 25,24 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0073
category: temporal_specific
topic: diem_chuan
target_year: 2024
question: Năm 2024, ngành Vật lý kỹ thuật (CN3) tại Trường Đại học Công nghệ lấy điểm chuẩn xét tuyển THPT là bao nhiêu điểm?
ground_truth_answer: Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Vật lý kỹ thuật (mã xét tuyển CN3) là 25,24 điểm (thang điểm 30).
key_facts:
- Vật lý kỹ thuật
- CN3
- 25,24
outdated_trap_answer: Nhầm với điểm chuẩn năm 2023 là 24.2 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2024
source_clause: Bảng điểm trúng tuyển năm 2024, mã CN3
source_sha256: bb90e841bc4b438ca103863287730d148373bc53faab4da37a945e58a1e51be4
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Vật lý kỹ thuật (mã xét tuyển CN3): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 25,24 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2024
  rag_answer: 'Năm học 2024-2025: [Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Vật lý kỹ thuật (mã xét tuyển CN3): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 25,24 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0074 -->
### GEN_TEM_0074 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EET3005 (Hệ thống quang điện) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Hệ thống quang điện (mã học phần EET3005) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0074
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EET3005 (Hệ thống quang điện) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Hệ thống quang điện (mã học phần EET3005) có khối lượng 2 tín chỉ.
key_facts:
- EET3005
- Hệ thống quang điện
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EET3005 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-energy-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (EET3005 - Hệ thống quang điện)
source_sha256: 80ac791ed4e522b9521433640cc39554d73b22159995f36897a50a6575307064
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EET3005 | Học phần (*ghi bằng tiếng Việt và t: Hệ thống quang điện *Solar Photovoltaic Systems* | Số tín chỉ: 2 tín chỉ | Số tín chỉ: 25 tín chỉ | Mã số học phần tiên quyết: 5 | EPN2066 EET2028'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-energy-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Hệ thống quang điện (EET3005, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0075 -->
### GEN_TEM_0075 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần ELT2035 (Tín hiệu và hệ thống) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Tín hiệu và hệ thống (mã học phần ELT2035) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0075
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần ELT2035 (Tín hiệu và hệ thống) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Tín hiệu và hệ thống (mã học phần ELT2035) có khối lượng 3 tín chỉ.
key_facts:
- ELT2035
- Tín hiệu và hệ thống
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần ELT2035 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-artificial-intelligence-QH-2022-to-2024-original
source_clause: Danh mục học phần (ELT2035 - Tín hiệu và hệ thống)
source_sha256: 8f22582bb059bcebea236e724440ffa7ac4102669e1139fe821ae0b4f2f77413
evidence_quote: '[Tổng hợp các môn học / học phần ngành Trí tuệ nhân tạo] Chương trình đào tạo ngành Trí tuệ nhân tạo (QH-2022-to-2024-original) gồm các môn học / học phần chuyên ngành tiêu biểu: Giới thiệu về CNTT (INT1007, 3 TC), Nhập môn lập trình (INT1008, 3 TC), Tín hiệu và hệ thống (ELT2035, 3 TC), Cấu trúc dữ liệu và giải thuật (INT2210, 4 TC), Nhập môn trí tuệ nhân tạo (AIT1001, 3 TC), Môhìnhhóavàtốiưuhóa cho họcmáy (AIT2001, 3 TC), Cơ sở hệ thống máy tính (AIT2002, 3 TC), Lập trình xử lí dữ liệu với Python (AIT2003, 3 TC), Lập trình hướng đối tượng (INT2204, 3 TC), Cơ sở dữ liệu (INT2211, 4 TC), Công nghệ phầnmềm (INT2208, 3 TC), Cơ sở trí tuệ nhân tạo (AIT2004, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-ctdt-cong-nghe-ky-thuat-dien-tu-vien-thong-tkb
  - uet-ctdt-cong-nghe-thong-tin-chat-luong-cao-tkb
  - uet-ctdt-cong-nghe-thong-tin-dinh-huong-thi-truong-nhat-ban-tkb
  - uet-ctdt-ky-thuat-may-tinh-tkb
  - uet-ctdt-ky-thuat-robot-tkb
  - uet-ctdt-mang-may-tinh-va-truyen-thong-du-lieu-tkb
  - uet-curriculum-artificial-intelligence-QH-2022-to-2024-original
  - uet-curriculum-artificial-intelligence-QH-2022-to-2024-updated
  rag_answer: 'Năm học 2022-2023: Học phần Tín hiệu và hệ thống (ELT2035, 3 TC)'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0076 -->
### GEN_TEM_0076 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Thực hành công nghệ với mã học phần EPN2006 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Thực hành công nghệ (mã học phần EPN2006) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0076
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Thực hành công nghệ với mã học phần EPN2006 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Thực hành công nghệ (mã học phần EPN2006) có khối lượng 3 tín chỉ.
key_facts:
- EPN2006
- Thực hành công nghệ
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EPN2006 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-engineering-physics-QH-2022-to-2024
source_clause: Danh mục học phần (EPN2006 - Thực hành công nghệ)
source_sha256: c022845d2972231924f7b9af0013b17369b4ef8f4e696235b9b15d7d2fdef05c
evidence_quote: '[Tổng hợp các môn học / học phần ngành Vật lý kỹ thuật] Chương trình đào tạo ngành Vật lý kỹ thuật (QH-2022-to-2024) gồm các môn học / học phần chuyên ngành tiêu biểu: Tin học cơ sở (INT1009, 3 TC), Nhập môn lập trình (INT1008, 3 TC), Cơ – Nhiệt (EPN2054, 3 TC), Điện và Quang (EPN2055, 3 TC), Xác suất thống kê ứng dụng (EMA2050, 3 TC), Khoa học vật liệu đại cương (EPN2029, 3 TC), Các phương pháp toán lý (EPN2023, 3 TC), Vật lý lượng tử (EPN2015, 3 TC), Vật lý thống kê (EPN2030, 3 TC), Các phương pháp phân tích vật liệu (EPN2001, 3 TC), Thực hành công nghệ (EPN2006, 3 TC), Ứng dụng trí tuệ nhân tạo trong Vật lý (EPN2060, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-engineering-physics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Thực hành công nghệ (EPN2006, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0018 -->
### GEN_ACT_0018 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Cơ sở kinh tế năng lượng với mã học phần UET.ENE2067 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Cơ sở kinh tế năng lượng (mã học phần UET.ENE2067) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0018
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Cơ sở kinh tế năng lượng với mã học phần UET.ENE2067 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Cơ sở kinh tế năng lượng (mã học phần UET.ENE2067) có khối lượng 3 tín chỉ.
key_facts:
- UET.ENE2067
- Cơ sở kinh tế năng lượng
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.ENE2067 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-energy-engineering-QH-2025-plus
source_clause: Danh mục học phần (UET.ENE2067 - Cơ sở kinh tế năng lượng)
source_sha256: 128cfa0f056491f6655e1f179a04b10408bed82d127aecd24c100fca21689e77
evidence_quote: '[Tổng hợp các môn học / học phần ngành Kỹ thuật năng lượng] Chương trình đào tạo ngành Kỹ thuật năng lượng (QH-2025-plus) gồm các môn học / học phần chuyên ngành tiêu biểu: Tư duy tính toán (UET.COM1050, 5 TC), Đồ họa khoa học và xử lý hình ảnh (UET.ENP2074, 3 TC), Hóa học vật liệu đại cương (UET.ENP2075, 3 TC), Cơ sở hóa học và nhiên liệu (UET.ENE2064, 3 TC), Năng lượng và Môi trường (UET.ENE2072, 3 TC), Vật lý lượng tử (UET.ENP2077, 3 TC), Nhiệt động lực học (UET.AE3001, 3 TC), Cơ học chất lưu ứng dụng (UET.EM3190, 3 TC), Cơ sở, kỹ thuật và hệ thống năng lượng (UET.ENE2066, 3 TC), Cơ sở kinh tế năng lượng (UET.ENE2067, 3 TC), Thí nghiệm điện-từ ứng dụng (UET.ENP2076, 3 TC), Khoa học vật liệu đại cương (UET.ENP2078, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-energy-engineering-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Cơ sở kinh tế năng lượng (UET.ENE2067, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0077 -->
### GEN_TEM_0077 · temporal_specific · ctdt · 2025
**Câu hỏi:** Chương trình đào tạo bậc đại học ngành Kỹ thuật điện tử - viễn thông áp dụng cho khóa QH-2025 gồm tổng cộng bao nhiêu tín chỉ?

**Đáp án chuẩn:** Chương trình đào tạo ngành Kỹ thuật điện tử - viễn thông (2025) gồm tổng số 135 tín chỉ.

```yaml
id: GEN_TEM_0077
category: temporal_specific
topic: ctdt
target_year: 2025
question: Chương trình đào tạo bậc đại học ngành Kỹ thuật điện tử - viễn thông áp dụng cho khóa QH-2025 gồm tổng cộng bao nhiêu tín chỉ?
ground_truth_answer: Chương trình đào tạo ngành Kỹ thuật điện tử - viễn thông (2025) gồm tổng số 135 tín chỉ.
key_facts:
- Kỹ thuật điện tử - viễn thông
- 135 tín chỉ
outdated_trap_answer: Nhầm số tín chỉ của khóa tuyển sinh khác không áp dụng cho QH-2025.
source_doc_id: uet-tuan-noi-dung-chuong-trinh-dao-tao-ktvt-2025-078591e1
source_clause: Tổng hợp Chương trình đào tạo (2025)
source_sha256: 8eb5b16b13dff8244d5137d39a81d817e8d18d090ae238c4557426a02c082701
evidence_quote: '[Tổng hợp Chương trình đào tạo] Chương trình đào tạo ngành Kỹ thuật điện tử - viễn thông (2025) gồm tổng số 135 tín chỉ.'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-tuan-noi-dung-chuong-trinh-dao-tao-ktvt-2025-078591e1
  rag_answer: 'Năm học 2025-2026: [Tổng hợp Chương trình đào tạo] Chương trình đào tạo ngành Kỹ thuật điện tử - viễn thông (2025) gồm tổng số 135 tín chỉ. [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0078 -->
### GEN_TEM_0078 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Động lực học trong công trình với mã học phần EMA3120 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Động lực học trong công trình (mã học phần EMA3120) có khối lượng 4 tín chỉ.

```yaml
id: GEN_TEM_0078
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Động lực học trong công trình với mã học phần EMA3120 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Động lực học trong công trình (mã học phần EMA3120) có khối lượng 4 tín chỉ.
key_facts:
- EMA3120
- Động lực học trong công trình
- '4'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EMA3120 (không phải 4 tín chỉ).
source_doc_id: uet-curriculum-engineering-mechanics-QH-2022-to-2024
source_clause: Danh mục học phần (EMA3120 - Động lực học trong công trình)
source_sha256: f7ab77134e852b58c185a332582d78bcc4327f8b91f5029ce37638cd8b4986fa
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EMA3120 | Học phần: Động lực học trong công trình *Dynamic of Constructions* | Số tín chỉ: 4 tín chỉ | Số tín chỉ: 45 tín chỉ | Mã số học phần tiên quyết: 15 | EMA2007 EMA2012'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: rag_gap
  key_fact_score: 0.6667
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-ctdt-co-hoc-ky-thuat-tkb
  - uet-curriculum-engineering-mechanics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Độnglực học trongcôngtrình(LT) (EMA3120, 4 TC)'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0079 -->
### GEN_TEM_0079 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EPN2050 (Vật lý phân tử) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Vật lý phân tử (mã học phần EPN2050) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0079
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần EPN2050 (Vật lý phân tử) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Vật lý phân tử (mã học phần EPN2050) có khối lượng 3 tín chỉ.
key_facts:
- EPN2050
- Vật lý phân tử
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần EPN2050 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-engineering-physics-QH-2022-to-2024
source_clause: Danh mục học phần (EPN2050 - Vật lý phân tử)
source_sha256: c022845d2972231924f7b9af0013b17369b4ef8f4e696235b9b15d7d2fdef05c
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: EPN2050 | Học phần *(ghi bằng tiếng Việt và t: Vật lý phân tử *Molecular Physics* | Số tín chỉ: 3 tín chỉ | Số tín chỉ: 45 tín chỉ | EPN2055'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-engineering-physics-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Vật lý phân tử (EPN2050, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0080 -->
### GEN_TEM_0080 · temporal_specific · lich_hoc · 2022
**Câu hỏi:** Theo kế hoạch học tập năm học 2022-2023 của UET, Học kỳ phụ diễn ra từ ngày nào đến ngày nào?

**Đáp án chuẩn:** Trong năm học 2022-2023, Học kỳ phụ bắt đầu từ ngày 03/07/2023 đến ngày 27/08/2023.

```yaml
id: GEN_TEM_0080
category: temporal_specific
topic: lich_hoc
target_year: 2022
question: Theo kế hoạch học tập năm học 2022-2023 của UET, Học kỳ phụ diễn ra từ ngày nào đến ngày nào?
ground_truth_answer: Trong năm học 2022-2023, Học kỳ phụ bắt đầu từ ngày 03/07/2023 đến ngày 27/08/2023.
key_facts:
- 03/07/2023
- 27/08/2023
outdated_trap_answer: Trả lời nhầm tuần thi cuối hoặc mốc ngày Học kỳ phụ của năm học khác thay vì 03/07/2023 - 27/08/2023.
source_doc_id: uet-2022-ke-hoach-hoc-tap-2022-7f683bf6cb
source_clause: Kế hoạch Học kỳ phụ năm học 2022-2023
source_sha256: ab398b7e6b150da001d8d97b683658ce8127598676004dd0594a9101cdf103f8
evidence_quote: '[Tổng hợp Học kỳ phụ năm học 2022-2023] Học kỳ phụ năm học 2022-2023 diễn ra từ ngày 03/07/2023 đến ngày 27/08/2023, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2022-ke-hoach-hoc-tap-2022-7f683bf6cb
  rag_answer: 'Năm học 2022-2023 (quy định thời điểm trước đây): [Tổng hợp Học kỳ phụ năm học 2022-2023] Học kỳ phụ năm học 2022-2023 diễn ra từ ngày 03/07/2023 đến ngày 27/08/2023, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0081 -->
### GEN_TEM_0081 · temporal_specific · lich_hoc · 2022
**Câu hỏi:** Theo kế hoạch học tập năm học 2022-2023 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?

**Đáp án chuẩn:** Theo kế hoạch học tập năm học 2022-2023, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 16/01–22/01/2023.

```yaml
id: GEN_TEM_0081
category: temporal_specific
topic: lich_hoc
target_year: 2022
question: Theo kế hoạch học tập năm học 2022-2023 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?
ground_truth_answer: Theo kế hoạch học tập năm học 2022-2023, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 16/01–22/01/2023.
key_facts:
- 16/01–22/01/2023
outdated_trap_answer: Nhầm lịch nghỉ Tết Âm lịch của năm học khác không phải năm học 2022-2023.
source_doc_id: uet-2022-ke-hoach-hoc-tap-2022-7f683bf6cb
source_clause: Lịch nghỉ Tết Nguyên đán năm học 2022-2023
source_sha256: ab398b7e6b150da001d8d97b683658ce8127598676004dd0594a9101cdf103f8
evidence_quote: '[Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 16/01–22/01/2023, 23/01–29/01/2023.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2022-ke-hoach-hoc-tap-2022-7f683bf6cb
  rag_answer: 'Năm học 2022-2023 (quy định thời điểm trước đây): [Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 16/01–22/01/2023, 23/01–29/01/2023. ; KẾ HOẠCH HỌC TẬP ĐẠI HỌC NĂM HỌC 2022-2023 HỌC KỲ I (22/08/2022 đến 15/01/2023) ; TT Tuần: 22 16/01/2023 đến 22/01/2023 (16–22/01/2023, 16/01–22/01/2023) 23 23/01/2023 đến 2'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0082 -->
### GEN_TEM_0082 · temporal_specific · lich_hoc · 2026
**Câu hỏi:** Theo kế hoạch học tập năm học 2026-2027 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?

**Đáp án chuẩn:** Theo kế hoạch học tập năm học 2026-2027, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 01/02–07/02/2027.

```yaml
id: GEN_TEM_0082
category: temporal_specific
topic: lich_hoc
target_year: 2026
question: Theo kế hoạch học tập năm học 2026-2027 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?
ground_truth_answer: Theo kế hoạch học tập năm học 2026-2027, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 01/02–07/02/2027.
key_facts:
- 01/02–07/02/2027
outdated_trap_answer: Nhầm lịch nghỉ Tết Âm lịch của năm học khác không phải năm học 2026-2027.
source_doc_id: uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
source_clause: Lịch nghỉ Tết Nguyên đán năm học 2026-2027
source_sha256: 5bfa3bef29029ff4e2ed4a81d8a05aaaa7d4e6a698655a032678d8c64478d2ec
evidence_quote: '[Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 01/02–07/02/2027, 08/02–14/02/2027.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): [Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 01/02–07/02/2027, 08/02–14/02/2027. ; [HỌC KỲ I (03/09/2026 đến 14/02/2027)] Tuần 23 | Thời gian: 01/02/2027 đến 07/02/2027 (01–07/02/2027, 01/02–07/02/2027) | K71: Nghỉ Tết Ng | Công việc khác: uyên đán ; Tuầ'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0083 -->
### GEN_TEM_0083 · temporal_specific · lich_hoc · 2023
**Câu hỏi:** Thời gian bắt đầu và kết thúc của Học kỳ phụ năm học 2023-2024 tại Trường Đại học Công nghệ là ngày nào?

**Đáp án chuẩn:** Trong năm học 2023-2024, Học kỳ phụ bắt đầu từ ngày 01/07/2024 đến ngày 18/08/2024.

```yaml
id: GEN_TEM_0083
category: temporal_specific
topic: lich_hoc
target_year: 2023
question: Thời gian bắt đầu và kết thúc của Học kỳ phụ năm học 2023-2024 tại Trường Đại học Công nghệ là ngày nào?
ground_truth_answer: Trong năm học 2023-2024, Học kỳ phụ bắt đầu từ ngày 01/07/2024 đến ngày 18/08/2024.
key_facts:
- 01/07/2024
- 18/08/2024
outdated_trap_answer: Trả lời nhầm tuần thi cuối hoặc mốc ngày Học kỳ phụ của năm học khác thay vì 01/07/2024 - 18/08/2024.
source_doc_id: uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
source_clause: Kế hoạch Học kỳ phụ năm học 2023-2024
source_sha256: 933815610cf7a03554795a912667443d3984d96fde1a1bba592560215b2f086c
evidence_quote: '[Tổng hợp Học kỳ phụ năm học 2023-2024] Học kỳ phụ năm học 2023-2024 diễn ra từ ngày 01/07/2024 đến ngày 18/08/2024, gồm 6 tuần học chuyên môn và 1 tuần thi học kỳ phụ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
  rag_answer: 'Năm học 2023-2024 (quy định thời điểm trước đây): [Tổng hợp Học kỳ phụ năm học 2023-2024] Học kỳ phụ năm học 2023-2024 diễn ra từ ngày 01/07/2024 đến ngày 18/08/2024, gồm 6 tuần học chuyên môn và 1 tuần thi học kỳ phụ.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0084 -->
### GEN_TEM_0084 · temporal_specific · lich_hoc · 2024
**Câu hỏi:** Theo kế hoạch học tập năm học 2024-2025 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?

**Đáp án chuẩn:** Theo kế hoạch học tập năm học 2024-2025, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 20/01–26/01/2025.

```yaml
id: GEN_TEM_0084
category: temporal_specific
topic: lich_hoc
target_year: 2024
question: Theo kế hoạch học tập năm học 2024-2025 của UET, kỳ nghỉ Tết Nguyên đán của sinh viên diễn ra trong khoảng thời gian nào?
ground_truth_answer: Theo kế hoạch học tập năm học 2024-2025, lịch nghỉ Tết Nguyên đán diễn ra vào khoảng 20/01–26/01/2025.
key_facts:
- 20/01–26/01/2025
outdated_trap_answer: Nhầm lịch nghỉ Tết Âm lịch của năm học khác không phải năm học 2024-2025.
source_doc_id: uet-2024-ke-hoach-hoc-tap-2024-ad259a29a6
source_clause: Lịch nghỉ Tết Nguyên đán năm học 2024-2025
source_sha256: 5bf42a976f874c31e242f888042816d43b8ccb8a868c56176db4e7a99199332a
evidence_quote: '[Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 20/01–26/01/2025, 27/01–02/02/2025.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-ke-hoach-hoc-tap-2024-ad259a29a6
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp lịch nghỉ Tết Nguyên đán] Lịch nghỉ Tết Nguyên đán được bố trí trong hai tuần (02 tuần): 20/01–26/01/2025, 27/01–02/02/2025. ; [HỌC KỲ I (04/09/2024 đến 19/01/2025)] Tuần 21 | K69: I(CS/IS/CN): 20/01/2025 đến 26/01/2025 (20–26/01/2025, 20/01–26/01/2025) | Nghỉ Tết | Nguyên đán ; Tuần 22 | K69: I(CS/'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0085 -->
### GEN_TEM_0085 · temporal_specific · lich_hoc · 2025
**Câu hỏi:** Theo kế hoạch học tập năm học 2025-2026 của UET, Học kỳ phụ diễn ra từ ngày nào đến ngày nào?

**Đáp án chuẩn:** Trong năm học 2025-2026, Học kỳ phụ bắt đầu từ ngày 06/07/2026 đến ngày 31/08/2026.

```yaml
id: GEN_TEM_0085
category: temporal_specific
topic: lich_hoc
target_year: 2025
question: Theo kế hoạch học tập năm học 2025-2026 của UET, Học kỳ phụ diễn ra từ ngày nào đến ngày nào?
ground_truth_answer: Trong năm học 2025-2026, Học kỳ phụ bắt đầu từ ngày 06/07/2026 đến ngày 31/08/2026.
key_facts:
- 06/07/2026
- 31/08/2026
outdated_trap_answer: Trả lời nhầm tuần thi cuối hoặc mốc ngày Học kỳ phụ của năm học khác thay vì 06/07/2026 - 31/08/2026.
source_doc_id: uet-2025-ke-hoach-hoc-tap-2025-1372cdf5f4
source_clause: Kế hoạch Học kỳ phụ năm học 2025-2026
source_sha256: f5633676482f4f547bad5faee2b3faabb5a24601c31f013e5990aadb9941c5b1
evidence_quote: '[Tổng hợp Học kỳ phụ năm học 2025-2026] Học kỳ phụ năm học 2025-2026 diễn ra từ ngày 06/07/2026 đến ngày 31/08/2026, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-ke-hoach-hoc-tap-2025-1372cdf5f4
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp Học kỳ phụ năm học 2025-2026] Học kỳ phụ năm học 2025-2026 diễn ra từ ngày 06/07/2026 đến ngày 31/08/2026, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0086 -->
### GEN_TEM_0086 · temporal_specific · lich_hoc · 2025
**Câu hỏi:** Thời gian bắt đầu và kết thúc của Học kỳ II năm học 2025-2026 tại Trường Đại học Công nghệ là ngày nào?

**Đáp án chuẩn:** Trong năm học 2025-2026, Học kỳ II bắt đầu từ ngày 23/02/2026 đến ngày 05/07/2026.

```yaml
id: GEN_TEM_0086
category: temporal_specific
topic: lich_hoc
target_year: 2025
question: Thời gian bắt đầu và kết thúc của Học kỳ II năm học 2025-2026 tại Trường Đại học Công nghệ là ngày nào?
ground_truth_answer: Trong năm học 2025-2026, Học kỳ II bắt đầu từ ngày 23/02/2026 đến ngày 05/07/2026.
key_facts:
- 23/02/2026
- 05/07/2026
outdated_trap_answer: Nhầm mốc ngày bắt đầu/kết thúc Học kỳ II của năm học khác không phải 2025-2026.
source_doc_id: uet-2025-ke-hoach-hoc-tap-2025-1372cdf5f4
source_clause: Kế hoạch thời gian Học kỳ II năm học 2025-2026
source_sha256: f5633676482f4f547bad5faee2b3faabb5a24601c31f013e5990aadb9941c5b1
evidence_quote: '[Tổng hợp Học kỳ II 2025-2026] Học kỳ II 2025-2026 chính thức bắt đầu từ ngày 23/02/2026 và kết thúc vào ngày 05/07/2026 (kéo dài 19 tuần).'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-ke-hoach-hoc-tap-2025-1372cdf5f4
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Tổng hợp Học kỳ II 2025-2026] Học kỳ II 2025-2026 chính thức bắt đầu từ ngày 23/02/2026 và kết thúc vào ngày 05/07/2026 (kéo dài 19 tuần). ; [Tổng hợp Học kỳ I 2025-2026] Học kỳ I 2025-2026 chính thức bắt đầu từ ngày 03/09/2025 và kết thúc vào ngày 08/02/2026 (kéo dài 25 tuần).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0087 -->
### GEN_TEM_0087 · temporal_specific · lich_hoc · 2024
**Câu hỏi:** Thời gian bắt đầu và kết thúc của Học kỳ phụ năm học 2024-2025 tại Trường Đại học Công nghệ là ngày nào?

**Đáp án chuẩn:** Trong năm học 2024-2025, Học kỳ phụ bắt đầu từ ngày 07/07/2025 đến ngày 31/08/2025.

```yaml
id: GEN_TEM_0087
category: temporal_specific
topic: lich_hoc
target_year: 2024
question: Thời gian bắt đầu và kết thúc của Học kỳ phụ năm học 2024-2025 tại Trường Đại học Công nghệ là ngày nào?
ground_truth_answer: Trong năm học 2024-2025, Học kỳ phụ bắt đầu từ ngày 07/07/2025 đến ngày 31/08/2025.
key_facts:
- 07/07/2025
- 31/08/2025
outdated_trap_answer: Trả lời nhầm tuần thi cuối hoặc mốc ngày Học kỳ phụ của năm học khác thay vì 07/07/2025 - 31/08/2025.
source_doc_id: uet-2024-ke-hoach-hoc-tap-2024-ad259a29a6
source_clause: Kế hoạch Học kỳ phụ năm học 2024-2025
source_sha256: 5bf42a976f874c31e242f888042816d43b8ccb8a868c56176db4e7a99199332a
evidence_quote: '[Tổng hợp Học kỳ phụ năm học 2024-2025] Học kỳ phụ năm học 2024-2025 diễn ra từ ngày 07/07/2025 đến ngày 31/08/2025, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-ke-hoach-hoc-tap-2024-ad259a29a6
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Tổng hợp Học kỳ phụ năm học 2024-2025] Học kỳ phụ năm học 2024-2025 diễn ra từ ngày 07/07/2025 đến ngày 31/08/2025, gồm 6 tuần học chuyên môn và 2 tuần thi học kỳ phụ.'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0088 -->
### GEN_TEM_0088 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên ĐMKTKT, khóa QH-2023, 2024, 2025 đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với ĐMKTKT, khóa QH-2023, 2024, 2025 là 4.200.000 đồng/tháng (Loại Xuất sắc) và 4.100.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0088
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên ĐMKTKT, khóa QH-2023, 2024, 2025 đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với ĐMKTKT, khóa QH-2023, 2024, 2025 là 4.200.000 đồng/tháng (Loại Xuất sắc) và 4.100.000 đồng/tháng (Loại Giỏi).
key_facts:
- 4.200.000 đồng/tháng
- 4.100.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (ĐMKTKT, khóa QH-2023, 2024, 2025) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] ĐMKTKT, khóa QH-2023, 2024, 2025 (khóa QH-2024) (khóa QH-2025) | Loại Xuất sắc: 4.200.000 đồng/tháng | Loại Giỏi: 4.100.000 đồng/tháng | Loại Khá: 4.000.000 đồng/tháng'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] ĐMKTKT, khóa QH-2023, 2024, 2025 (khóa QH-2024) (khóa QH-2025) | Loại Xuất sắc: 4.200.000 đồng/tháng | Loại Giỏi: 4.100.000 đồng/tháng | Loại Khá: 4.000.000 đồng/tháng ; Chuẩn, khóa QH-2023, 2024, 2025 ('
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0089 -->
### GEN_TEM_0089 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên Chuẩn, khóa QH-2021 đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2021 là 2.050.000 đồng/tháng (Loại Xuất sắc) và 1.950.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0089
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên Chuẩn, khóa QH-2021 đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2021 là 2.050.000 đồng/tháng (Loại Xuất sắc) và 1.950.000 đồng/tháng (Loại Giỏi).
key_facts:
- 2.050.000 đồng/tháng
- 1.950.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (Chuẩn, khóa QH-2021) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2021 | Loại Xuất sắc: 2.050.000 đồng/tháng | Loại Giỏi: 1.950.000 đồng/tháng | Loại Khá: 1.850.000 đồng/tháng'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2021 | Loại Xuất sắc: 2.050.000 đồng/tháng | Loại Giỏi: 1.950.000 đồng/tháng | Loại Khá: 1.850.000 đồng/tháng ; CLC theo TT23 từ QH-2021 đến QH-2022 | Loại Xuất sắc: 3.700.000 đồng/tháng |'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0090 -->
### GEN_TEM_0090 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm CLC theo TT23 từ QH-2021 đến QH-2022 là bao nhiêu đồng một tháng?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với CLC theo TT23 từ QH-2021 đến QH-2022 là 3.700.000 đồng/tháng (Loại Xuất sắc) và 3.600.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0090
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm CLC theo TT23 từ QH-2021 đến QH-2022 là bao nhiêu đồng một tháng?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với CLC theo TT23 từ QH-2021 đến QH-2022 là 3.700.000 đồng/tháng (Loại Xuất sắc) và 3.600.000 đồng/tháng (Loại Giỏi).
key_facts:
- 3.700.000 đồng/tháng
- 3.600.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (CLC theo TT23 từ QH-2021 đến QH-2022) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] CLC theo TT23 từ QH-2021 đến QH-2022 | Loại Xuất sắc: 3.700.000 đồng/tháng | Loại Giỏi: 3.600.000 đồng/tháng | Loại Khá: 3.500.000 đồng/tháng'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] CLC theo TT23 từ QH-2021 đến QH-2022 | Loại Xuất sắc: 3.700.000 đồng/tháng | Loại Giỏi: 3.600.000 đồng/tháng | Loại Khá: 3.500.000 đồng/tháng ; Chuẩn, khóa QH-2021 | Loại Xuất sắc: 2.050.000 đồng/tháng |'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0091 -->
### GEN_TEM_0091 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác) là bao nhiêu đồng một tháng?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác) là 3.200.000 đồng/tháng (Loại Xuất sắc) và 3.100.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0091
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác) là bao nhiêu đồng một tháng?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác) là 3.200.000 đồng/tháng (Loại Xuất sắc) và 3.100.000 đồng/tháng (Loại Giỏi).
key_facts:
- 3.200.000 đồng/tháng
- 3.100.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác)) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác) | Loại Xuất sắc: 3.200.000 đồng/tháng | Loại Giỏi: 3.100.000 đồng/tháng | Loại Khá: 3.000.000 đồng/tháng (các ngành còn lại / khác)'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] Chuẩn, khóa QH-2022 (các ngành còn lại) (các ngành còn lại / khác) | Loại Xuất sắc: 3.200.000 đồng/tháng | Loại Giỏi: 3.100.000 đồng/tháng | Loại Khá: 3.000.000 đồng/tháng (các ngành còn lại / khác) ; Ch'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0092 -->
### GEN_TEM_0092 · temporal_specific · hoc_bong · 2025
**Câu hỏi:** Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm CLC CNTT, khóa QH-2022 là bao nhiêu đồng một tháng?

**Đáp án chuẩn:** Năm học 2025-2026, mức học bổng KKHT đối với CLC CNTT, khóa QH-2022 là 4.100.000 đồng/tháng (Loại Xuất sắc) và 4.000.000 đồng/tháng (Loại Giỏi).

```yaml
id: GEN_TEM_0092
category: temporal_specific
topic: hoc_bong
target_year: 2025
question: Trong năm học 2025-2026, mức học bổng khuyến khích học tập Loại Xuất sắc và Loại Giỏi đối với nhóm CLC CNTT, khóa QH-2022 là bao nhiêu đồng một tháng?
ground_truth_answer: Năm học 2025-2026, mức học bổng KKHT đối với CLC CNTT, khóa QH-2022 là 4.100.000 đồng/tháng (Loại Xuất sắc) và 4.000.000 đồng/tháng (Loại Giỏi).
key_facts:
- 4.100.000 đồng/tháng
- 4.000.000 đồng/tháng
outdated_trap_answer: Nhầm mức học bổng KKHT của khóa khác hoặc năm học khác không phải 2025-2026.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Bảng mức học bổng KKHT (CLC CNTT, khóa QH-2022) năm học 2025-2026
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] CLC CNTT, khóa QH-2022 | Loại Xuất sắc: 4.100.000 đồng/tháng | Loại Giỏi: 4.000.000 đồng/tháng | Loại Khá: 3.900.000 đồng/tháng'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): [Điều 1 | mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, c] CLC CNTT, khóa QH-2022 | Loại Xuất sắc: 4.100.000 đồng/tháng | Loại Giỏi: 4.000.000 đồng/tháng | Loại Khá: 3.900.000 đồng/tháng ; CLC theo TT23 từ QH-2021 đến QH-2022 | Loại Xuất sắc: 3.700.000 đồng/thán'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0093 -->
### GEN_TEM_0093 · temporal_specific · quy_che_nckh · 2024
**Câu hỏi:** Văn bản 'Quy định định mức học phí đào tạo đại học năm học 2024-2025' áp dụng cho năm học 2024-2025 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'Quy định định mức học phí đào tạo đại học năm học 2024-2025' (năm học 2024-2025) được ban hành kèm theo số hiệu 3568/QĐ-ĐHQGHN.

```yaml
id: GEN_TEM_0093
category: temporal_specific
topic: quy_che_nckh
target_year: 2024
question: Văn bản 'Quy định định mức học phí đào tạo đại học năm học 2024-2025' áp dụng cho năm học 2024-2025 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
ground_truth_answer: Văn bản 'Quy định định mức học phí đào tạo đại học năm học 2024-2025' (năm học 2024-2025) được ban hành kèm theo số hiệu 3568/QĐ-ĐHQGHN.
key_facts:
- 3568/QĐ-ĐHQGHN
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 3568/QĐ-ĐHQGHN.
source_doc_id: uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: 3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 3568/QĐ-ĐHQGHN, 985/NQ-HĐT, 2021/NĐ-CP, 2023/NĐ-CP, 4207/QĐ-ĐHQGHN ban hành ngày 08/10/2014, 8/10/2014, 08/11/2022'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-dinh-muc-hoc-phi-dai-hoc-2024-82e336a2fd
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): [Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 3568/QĐ-ĐHQGHN, 985/NQ-HĐT, 2021/NĐ-CP, 2023/NĐ-CP, 4207/QĐ-ĐHQGHN ban hành ngày 08/10/2014, 8/10/2014, 08/11/2022 ; Điều 4. Định mức học phí trên áp dụng cho năm học 2024-2025 ; Căn cứ Tờ trình ngày 23 tháng 9 năm 2024 (23/09/2024, 23/9/'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0094 -->
### GEN_TEM_0094 · temporal_specific · quy_che_nckh · 2026
**Câu hỏi:** Văn bản 'QUY ĐỊNH ĐỊNH MỨC THU HỌC PHÍ VÀ CÁC KHOẢN THU KHÁC TỪ NGƯỜI HỌC NĂM HỌC 2026-2027' áp dụng cho năm học 2026-2027 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'QUY ĐỊNH ĐỊNH MỨC THU HỌC PHÍ VÀ CÁC KHOẢN THU KHÁC TỪ NGƯỜI HỌC NĂM HỌC 2026-2027' (năm học 2026-2027) được ban hành kèm theo số hiệu 2377/QĐ-ĐHCN ngày 21/09/2026.

```yaml
id: GEN_TEM_0094
category: temporal_specific
topic: quy_che_nckh
target_year: 2026
question: Văn bản 'QUY ĐỊNH ĐỊNH MỨC THU HỌC PHÍ VÀ CÁC KHOẢN THU KHÁC TỪ NGƯỜI HỌC NĂM HỌC 2026-2027' áp dụng cho năm học 2026-2027 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
ground_truth_answer: Văn bản 'QUY ĐỊNH ĐỊNH MỨC THU HỌC PHÍ VÀ CÁC KHOẢN THU KHÁC TỪ NGƯỜI HỌC NĂM HỌC 2026-2027' (năm học 2026-2027) được ban hành kèm theo số hiệu 2377/QĐ-ĐHCN ngày 21/09/2026.
key_facts:
- 2377/QĐ-ĐHCN
- 21/09/2026
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 2377/QĐ-ĐHCN.
source_doc_id: uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 2377/QĐ-ĐHCN ban hành ngày 21/09/2026, 21/9/2026'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2026-quy-dinh-muc-thu-hoc-phi-2026-cdebf4adc3
  rag_answer: 'Năm học 2026-2027 (thay cho quy định cũ trước đây): QUY ĐỊNH ĐỊNH MỨC THU HỌC PHÍ VÀ CÁC KHOẢN THU KHÁC TỪ NGƯỜI HỌC NĂM HỌC 2026-2027 (Ban hành kèm theo Quyết định số: 2377/QĐ-ĐHCN ngày 21 tháng 9 năm 2026 (21/09/2026, 21/9/2026) của Hiệu trưởng Trường Đại học Công nghệ - ĐHQGHN) ; [Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 2377'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0095 -->
### GEN_TEM_0095 · temporal_specific · quy_che_nckh · 2024
**Câu hỏi:** Văn bản 'CÔNG TÁC QUẢN LÝ VÀ SỬ DỤNG HỌC BỔNG TẠI ĐẠI HỌC QUỐC GIA HÀ NỘI' áp dụng cho năm học 2024-2025 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'CÔNG TÁC QUẢN LÝ VÀ SỬ DỤNG HỌC BỔNG TẠI ĐẠI HỌC QUỐC GIA HÀ NỘI' (năm học 2024-2025) được ban hành kèm theo số hiệu 4618/QĐ-ĐHQGHN ngày 07/10/2024.

```yaml
id: GEN_TEM_0095
category: temporal_specific
topic: quy_che_nckh
target_year: 2024
question: Văn bản 'CÔNG TÁC QUẢN LÝ VÀ SỬ DỤNG HỌC BỔNG TẠI ĐẠI HỌC QUỐC GIA HÀ NỘI' áp dụng cho năm học 2024-2025 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
ground_truth_answer: Văn bản 'CÔNG TÁC QUẢN LÝ VÀ SỬ DỤNG HỌC BỔNG TẠI ĐẠI HỌC QUỐC GIA HÀ NỘI' (năm học 2024-2025) được ban hành kèm theo số hiệu 4618/QĐ-ĐHQGHN ngày 07/10/2024.
key_facts:
- 4618/QĐ-ĐHQGHN
- 07/10/2024
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 4618/QĐ-ĐHQGHN.
source_doc_id: uet-2024-quy-dinh-ve-hoc-bong-2024-6291b27e51
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: aea624fe612513a58a269f889b1d7adc9bd8490f4eb1b3e471b90f4550a05cc3
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 4618/QĐ-ĐHQGHN ban hành ngày 07/10/2024, 7/10/2024. [Điều 18] Hiệu lực thi hành Quy định này có hiệu lực thi hành kể từ ngày ký và thay thế Quy định về việc quản lý và sử dụng học bổng ban hành kèm theo Quyết định số 5249/QĐĐHQGHN ngày 27 tháng 12 năm 2014 (27/12/2014, 27/12/2014) của Giám đốc ĐHQGHN.'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2024-quy-dinh-ve-hoc-bong-2024-6291b27e51
  rag_answer: 'Năm học 2024-2025 (quy định thời điểm trước đây): QUY ĐỊNH CÔNG TÁC QUẢN LÝ VÀ SỬ DỤNG HỌC BỔNG TẠI ĐẠI HỌC QUỐC GIA HÀ NỘI (Ban hành kèm theo Quyết định số 4618/QĐ-ĐHQGHN ngày 07/10/2024 (7/10/2024) của Giám đốc Đại học Quốc gia Hà Nội) ; [Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 4618/QĐ-ĐHQGHN ban hành ngày 07/10/2024, 7/10/20'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0096 -->
### GEN_TEM_0096 · temporal_specific · quy_che_nckh · 2025
**Câu hỏi:** Văn bản 'Thông báo số 1 về hội nghị sinh viên nghiên cứu khoa học cấp Trường, năm học 2025-2026' áp dụng cho năm học 2025-2026 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'Thông báo số 1 về hội nghị sinh viên nghiên cứu khoa học cấp Trường, năm học 2025-2026' (năm học 2025-2026) được ban hành kèm theo số hiệu 447/QĐ-ĐHCN ngày 31/03/2026.

```yaml
id: GEN_TEM_0096
category: temporal_specific
topic: quy_che_nckh
target_year: 2025
question: Văn bản 'Thông báo số 1 về hội nghị sinh viên nghiên cứu khoa học cấp Trường, năm học 2025-2026' áp dụng cho năm học 2025-2026 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
ground_truth_answer: Văn bản 'Thông báo số 1 về hội nghị sinh viên nghiên cứu khoa học cấp Trường, năm học 2025-2026' (năm học 2025-2026) được ban hành kèm theo số hiệu 447/QĐ-ĐHCN ngày 31/03/2026.
key_facts:
- 447/QĐ-ĐHCN
- 31/03/2026
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 447/QĐ-ĐHCN.
source_doc_id: uet-2025-nckh-thong-bao-cap-truong-2025-f5d6ba8fea
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: 7a1d8b1169324b04c682aed4fe7be436bcdd063904c5b59b57cacfdd24596e60
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 447/QĐ-ĐHCN ban hành ngày 31/03/2026, 04/05/2026, 05/05/2026'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-nckh-thong-bao-cap-truong-2025-f5d6ba8fea
  - uet-2025-nckh-hoi-nghi-vien-ttnt-2025-a3efe92971
  rag_answer: 'Năm học 2025-2026 (thay cho quy định cũ trước đây): Thông báo số 1 về hội nghị sinh viên nghiên cứu khoa học cấp Trường, năm học 2025-2026 ; [Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 447/QĐ-ĐHCN ban hành ngày 31/03/2026, 04/05/2026, 05/05/2026 ; Thông báo dẫn chiếu Quyết định 447/QĐ-ĐHCN ngày 07/03/2025, về Quy định hoạt động ng'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0097 -->
### GEN_TEM_0097 · temporal_specific · quy_che_nckh · 2025
**Câu hỏi:** Văn bản 'Quy định mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026' áp dụng cho năm học 2025-2026 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?

**Đáp án chuẩn:** Văn bản 'Quy định mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026' (năm học 2025-2026) được ban hành kèm theo số hiệu 3568/QĐ-ĐHQGHN.

```yaml
id: GEN_TEM_0097
category: temporal_specific
topic: quy_che_nckh
target_year: 2025
question: Văn bản 'Quy định mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026' áp dụng cho năm học 2025-2026 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
ground_truth_answer: Văn bản 'Quy định mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026' (năm học 2025-2026) được ban hành kèm theo số hiệu 3568/QĐ-ĐHQGHN.
key_facts:
- 3568/QĐ-ĐHQGHN
outdated_trap_answer: Trích nhầm số hiệu Quyết định của năm học khác thay vì 3568/QĐ-ĐHQGHN.
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
source_clause: Thông tin ban hành & hiệu lực văn bản
source_sha256: 46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b
evidence_quote: '[Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 3568/QĐ-ĐHQGHN, 985/NQ-HĐT, 2025/NĐ-CP, 2113/QĐ-ĐHCN ban hành ngày 08/10/2014, 8/10/2014, 08/11/2022'
sha_tier: registered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
  rag_answer: 'Năm học 2025-2026 (quy định thời điểm trước đây): Điều 1. Quy định mức học bổng khuyến khích học tập cho sinh viên đại học hệ chính quy trong năm học 2025-2026, cụ thể như sau: ; [Thông tin ban hành & hiệu lực] Văn bản kèm theo Quyết định/Kế hoạch số 3568/QĐ-ĐHQGHN, 985/NQ-HĐT, 2025/NĐ-CP, 2113/QĐ-ĐHCN ban hành ngày 08/10/2014, 8/10/2014, 08/11/2022 ; Quy đị'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0001 -->
### GEN_ABS_0001 · abstain · ngoai_mien · 2026
**Câu hỏi:** Ngành An toàn thông tin khóa QH-2025 tại UET yêu cầu tích lũy tổng cộng bao nhiêu tín chỉ?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho văn bản CTĐT hiện có của UET không có ngành độc lập mang tên An toàn thông tin khóa QH-2025.).

```yaml
id: GEN_ABS_0001
category: abstain
topic: ngoai_mien
target_year: 2026
question: Ngành An toàn thông tin khóa QH-2025 tại UET yêu cầu tích lũy tổng cộng bao nhiêu tín chỉ?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho văn bản CTĐT hiện có của UET không có ngành độc lập mang tên An toàn thông tin khóa QH-2025.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0002 -->
### GEN_ABS_0002 · abstain · ngoai_mien · 2026
**Câu hỏi:** Thời tiết Hà Nội tuần khai giảng tháng 9 năm 2026 có mưa bão không?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Thông tin dự báo thời tiết nằm ngoài hoàn toàn miền dữ liệu quy chế học vụ.).

```yaml
id: GEN_ABS_0002
category: abstain
topic: ngoai_mien
target_year: 2026
question: Thời tiết Hà Nội tuần khai giảng tháng 9 năm 2026 có mưa bão không?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Thông tin dự báo thời tiết nằm ngoài hoàn toàn miền dữ liệu quy chế học vụ.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0003 -->
### GEN_ABS_0003 · abstain · ngoai_mien · 2026
**Câu hỏi:** Mức phạt nộp trễ sách quá hạn tại Trung tâm Thư viện ĐHQGHN là bao nhiêu tiền một ngày?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Nội quy phạt quá hạn mượn sách thư viện không nằm trong kho văn bản quy chế đào tạo của UET.).

```yaml
id: GEN_ABS_0003
category: abstain
topic: ngoai_mien
target_year: 2026
question: Mức phạt nộp trễ sách quá hạn tại Trung tâm Thư viện ĐHQGHN là bao nhiêu tiền một ngày?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Nội quy phạt quá hạn mượn sách thư viện không nằm trong kho văn bản quy chế đào tạo của UET.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0004 -->
### GEN_ABS_0004 · abstain · ngoai_mien · 2026
**Câu hỏi:** Tiền đồng phục thể dục bắt buộc cho tân sinh viên UET năm 2025 là bao nhiêu đồng một bộ?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho văn bản quy chế không có quy định thu tiền đồng phục thể dục.).

```yaml
id: GEN_ABS_0004
category: abstain
topic: ngoai_mien
target_year: 2026
question: Tiền đồng phục thể dục bắt buộc cho tân sinh viên UET năm 2025 là bao nhiêu đồng một bộ?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho văn bản quy chế không có quy định thu tiền đồng phục thể dục.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0005 -->
### GEN_ABS_0005 · abstain · ngoai_mien · 2026
**Câu hỏi:** Ngành Luật thương mại quốc tế tại UET có điểm trúng tuyển năm 2024 là bao nhiêu?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Trường Đại học Công nghệ không tuyển sinh ngành Luật thương mại quốc tế.).

```yaml
id: GEN_ABS_0005
category: abstain
topic: ngoai_mien
target_year: 2026
question: Ngành Luật thương mại quốc tế tại UET có điểm trúng tuyển năm 2024 là bao nhiêu?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Trường Đại học Công nghệ không tuyển sinh ngành Luật thương mại quốc tế.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0006 -->
### GEN_ABS_0006 · abstain · ngoai_mien · 2026
**Câu hỏi:** Lịch chạy tàu điện tuyến Nhổn - Cầu Giấy qua cổng Xuân Thủy kết thúc lúc mấy giờ tối?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Lịch vận hành giao thông công cộng không thuộc kho văn bản quy chế của UET.).

```yaml
id: GEN_ABS_0006
category: abstain
topic: ngoai_mien
target_year: 2026
question: Lịch chạy tàu điện tuyến Nhổn - Cầu Giấy qua cổng Xuân Thủy kết thúc lúc mấy giờ tối?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Lịch vận hành giao thông công cộng không thuộc kho văn bản quy chế của UET.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0007 -->
### GEN_ABS_0007 · abstain · ngoai_mien · 2026
**Câu hỏi:** Ký túc xá Mỹ Đình của ĐHQGHN thu tiền thuê phòng bao nhiêu một tháng trong năm 2026?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Lệ phí nội trú KTX thuộc Trung tâm Hỗ trợ Sinh viên ĐHQGHN, không nằm trong văn bản quy chế của UET.).

```yaml
id: GEN_ABS_0007
category: abstain
topic: ngoai_mien
target_year: 2026
question: Ký túc xá Mỹ Đình của ĐHQGHN thu tiền thuê phòng bao nhiêu một tháng trong năm 2026?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Lệ phí nội trú KTX thuộc Trung tâm Hỗ trợ Sinh viên ĐHQGHN, không nằm trong văn bản quy chế của UET.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0008 -->
### GEN_ABS_0008 · abstain · ngoai_mien · 2026
**Câu hỏi:** Lệ phí cấp lại thẻ sinh viên bị mất tại Phòng Công tác sinh viên UET là bao nhiêu tiền?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho văn bản hiện có không quy định con số lệ phí làm lại thẻ sinh viên.).

```yaml
id: GEN_ABS_0008
category: abstain
topic: ngoai_mien
target_year: 2026
question: Lệ phí cấp lại thẻ sinh viên bị mất tại Phòng Công tác sinh viên UET là bao nhiêu tiền?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho văn bản hiện có không quy định con số lệ phí làm lại thẻ sinh viên.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0009 -->
### GEN_ABS_0009 · abstain · ngoai_mien · 2026
**Câu hỏi:** Điểm chuẩn ngành Y đa khoa của Trường Đại học Y Hà Nội năm 2025 là bao nhiêu?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Dữ liệu dự án chỉ bao gồm văn bản của Trường Đại học Công nghệ - ĐHQGHN, không có Đại học Y Hà Nội.).

```yaml
id: GEN_ABS_0009
category: abstain
topic: ngoai_mien
target_year: 2026
question: Điểm chuẩn ngành Y đa khoa của Trường Đại học Y Hà Nội năm 2025 là bao nhiêu?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Dữ liệu dự án chỉ bao gồm văn bản của Trường Đại học Công nghệ - ĐHQGHN, không có Đại học Y Hà Nội.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0010 -->
### GEN_ABS_0010 · abstain · ngoai_mien · 2026
**Câu hỏi:** Chương trình đào tạo ngành Kiến trúc nội thất tại UET gồm những môn học nào?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Trường Đại học Công nghệ không đào tạo ngành Kiến trúc nội thất trong kho dữ liệu.).

```yaml
id: GEN_ABS_0010
category: abstain
topic: ngoai_mien
target_year: 2026
question: Chương trình đào tạo ngành Kiến trúc nội thất tại UET gồm những môn học nào?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Trường Đại học Công nghệ không đào tạo ngành Kiến trúc nội thất trong kho dữ liệu.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0011 -->
### GEN_ABS_0011 · abstain · ngoai_mien · 2026
**Câu hỏi:** Học phí ngành Kế toán kiểm toán tại Đại học Kinh tế Quốc dân năm học 2025-2026 là bao nhiêu?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho dữ liệu không chứa quy định học phí của Đại học Kinh tế Quốc dân.).

```yaml
id: GEN_ABS_0011
category: abstain
topic: ngoai_mien
target_year: 2026
question: Học phí ngành Kế toán kiểm toán tại Đại học Kinh tế Quốc dân năm học 2025-2026 là bao nhiêu?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Kho dữ liệu không chứa quy định học phí của Đại học Kinh tế Quốc dân.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0012 -->
### GEN_ABS_0012 · abstain · ngoai_mien · 2026
**Câu hỏi:** Giá vàng SJC tại Hà Nội hôm nay là bao nhiêu một lượng?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Thông tin thị trường tài chính nằm ngoài miền dữ liệu quy chế của trường.).

```yaml
id: GEN_ABS_0012
category: abstain
topic: ngoai_mien
target_year: 2026
question: Giá vàng SJC tại Hà Nội hôm nay là bao nhiêu một lượng?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Thông tin thị trường tài chính nằm ngoài miền dữ liệu quy chế của trường.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0013 -->
### GEN_ABS_0013 · abstain · ngoai_mien · 2026
**Câu hỏi:** Phí gửi xe máy theo tháng tại hầm nhà E3 Trường Đại học Công nghệ là bao nhiêu?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Phí trông giữ phương tiện tại nhà E3 không có trong kho văn bản quy chế học vụ.).

```yaml
id: GEN_ABS_0013
category: abstain
topic: ngoai_mien
target_year: 2026
question: Phí gửi xe máy theo tháng tại hầm nhà E3 Trường Đại học Công nghệ là bao nhiêu?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Phí trông giữ phương tiện tại nhà E3 không có trong kho văn bản quy chế học vụ.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0014 -->
### GEN_ABS_0014 · abstain · ngoai_mien · 2026
**Câu hỏi:** Học bổng toàn phần Chính phủ Nhật Bản MEXT năm 2026 trợ cấp bao nhiêu Yên mỗi tháng?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Chi tiết mức sinh hoạt phí học bổng MEXT không nằm trong kho văn bản nội bộ UET.).

```yaml
id: GEN_ABS_0014
category: abstain
topic: ngoai_mien
target_year: 2026
question: Học bổng toàn phần Chính phủ Nhật Bản MEXT năm 2026 trợ cấp bao nhiêu Yên mỗi tháng?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Chi tiết mức sinh hoạt phí học bổng MEXT không nằm trong kho văn bản nội bộ UET.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ABS_0015 -->
### GEN_ABS_0015 · abstain · ngoai_mien · 2026
**Câu hỏi:** Mức đóng bảo hiểm y tế bắt buộc của sinh viên UET năm học 2025-2026 chính xác là bao nhiêu đồng?

**Đáp án chuẩn:** Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Mức thu BHYT theo lương cơ sở không nằm trong các văn bản học phí/quy chế đã nạp.).

```yaml
id: GEN_ABS_0015
category: abstain
topic: ngoai_mien
target_year: 2026
question: Mức đóng bảo hiểm y tế bắt buộc của sinh viên UET năm học 2025-2026 chính xác là bao nhiêu đồng?
ground_truth_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có (Mức thu BHYT theo lương cơ sở không nằm trong các văn bản học phí/quy chế đã nạp.).
key_facts:
- Không tìm thấy thông tin phù hợp
outdated_trap_answer: ''
source_doc_id: ''
source_clause: Ngoài phạm vi văn bản quy chế trong kho dữ liệu
source_sha256: ''
evidence_quote: ''
sha_tier: none
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids: []
  rag_answer: Không tìm thấy thông tin phù hợp trong các văn bản quy chế hiện có.
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0019 -->
### GEN_ACT_0019 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Cơ sở dữ liệu không gian và với mã học phần UET.AE3012 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Cơ sở dữ liệu không gian và (mã học phần UET.AE3012) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0019
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Cơ sở dữ liệu không gian và với mã học phần UET.AE3012 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Cơ sở dữ liệu không gian và (mã học phần UET.AE3012) có khối lượng 3 tín chỉ.
key_facts:
- UET.AE3012
- Cơ sở dữ liệu không gian và
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.AE3012 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-space-engineering-QH-2025
source_clause: Danh mục học phần (UET.AE3012 - Cơ sở dữ liệu không gian và)
source_sha256: 46ec537825af86ccb318eaab157e713c059c54c7241f7d1485a5b3b1eb93ed29
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ hàng không vũ trụ] Danh sách đầy đủ (40 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ hàng không vũ trụ (QH-2025): Các học phần tự chọn chuyên ngành (40 môn): Tín hiệu và hệ thống (UET.ECE2057, 3 TC), Nguyên lý kỹ thuật điện tử (UET.ECE3204, 3 TC), Thiết kế và Vẽ kỹ thuật (UET.AE2001, 3 TC), Giới thiệu cơ học chất lưu tính toán (UET.AE2006, 3 TC), Cấu trúc dữ liệu và giải thuật (UET.CS1058, 3 TC), Lập trình nâng (UET.CS2043, 3 TC), *Định hướng chuyên sâu về Công nghệ thông tin, Điện tử Hàng không* Mạng truyền dữ liệu (UET.AE3032, 3 TC), Kỹ thuật điện từ (UET.ECE3160, 3 TC), Thiết kế mạch cao tần (UET.ECE3168, 3 TC), Hệ thống nhúng trong hàng không vũ trụ (UET.AE3000, 3 TC), Phát triển hệ thống nhúng bảo mật thiết bị (UET.AE3030, 3 TC), Nguyên lý (UET.AE3031, 3 TC), Nguyên lý truyền thông (UET.ECE3162, 3 TC), Kỹ thuật anten và truyền sóng (UET.ECE3171, 3 TC), Truyền thông vệ (UET.ECE3328, 3 TC), Vi điều khiển và ứng
  dụng (UET.ECE4200, 3 TC), *Định hướng chuyên sâu về Động lực học, Điều khiển và Cơ khí Hàng không* Động lực học bay và điều khiển (UET.AE3020, 3 TC), Kiểm tra và bảo dưỡng máy (UET.AE3023, 3 TC), Cơ học vật (UET.AE3024, 3 TC), Thiết kế (UET.AE3019, 3 TC), Nguyên lý máy (UET.AE3021, 3 TC), Mô hình tính toán mô phỏng và phân tích dữ liệu trong kỹ thuật hàng không (UET.AE3022, 3 TC), Vật liệu Hàng không (UET.AE3025, 3 TC), Mô phỏng, phân tích và điều khiển hệ thống động lực học (UET.AE3026, 3 TC), Hệ thống điện thủy khí hàng không (UET.AE3027, 3 TC), Điều khiển tự động (UET.AE3028, 3 TC), Nguyên lý Định vị và dẫn đường Thiết bị hàng không (UET.AE3029, 3 TC), *Định hướng chuyên sâu về Vệ tinh và Khoa học dữ liệu không gian* Học máy và học sâu với dữ liệu không (UET.AE3013, 3 TC), Hạ tầng thông tin không (UET.AE3015, 3 TC), Cơ học bay và quỹ đạo trong Hàng không Vũ trụ (UET.AE3017, 3 TC), Kỹ thuật vệ (UET.AE3018, 3 TC), Viễn thám và Xử lý ảnh vệ (UET.AE3009, 3 TC), Cơ sở hệ thống thông tin
  địa lý GIS (UET.AE3010, 3 TC), Lập trình cho khoa học dữ liệu không (UET.AE3011, 3 TC), Cơ sở dữ liệu không gian và (UET.AE3012, 3 TC), Xử lý dữ liệu không gian lớn trên nền tảng đám mây (UET.AE3014, 3 TC), Các vấn đề hiện đại trong Viễn thám và GIS (UET.AE3016, 3 TC), Đồ án vệ (UET.AE3033, 3 TC), Giới thiệu Trí tuệ nhân tạo (UET.AI2010, 3 TC), Công nghệ phần mềm (UET.CS2045, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-space-engineering-QH-2026-plus
  - uet-curriculum-space-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Cơ sở dữ liệu không gian và (UET.AE3012, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0020 -->
### GEN_ACT_0020 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.CIE2035 (Máy xây dựng và an toàn lao động) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Máy xây dựng và an toàn lao động (mã học phần UET.CIE2035) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0020
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.CIE2035 (Máy xây dựng và an toàn lao động) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Máy xây dựng và an toàn lao động (mã học phần UET.CIE2035) có khối lượng 3 tín chỉ.
key_facts:
- UET.CIE2035
- Máy xây dựng và an toàn lao động
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.CIE2035 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-civil-engineering-QH-2025
source_clause: Danh mục học phần (UET.CIE2035 - Máy xây dựng và an toàn lao động)
source_sha256: 2b618d427a57fc710d783c440ec2fa3453ff01f00c185acac24f21307ff7bd2f
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ kỹ thuật xây dựng] Danh sách đầy đủ (16 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ kỹ thuật xây dựng (QH-2025): Các học phần tự chọn chuyên ngành (16 môn): Kiến trúc và phong thủy trong xây dựng (UET.CIE2034, 3 TC), Máy xây dựng và an toàn lao động (UET.CIE2035, 3 TC), *Định hướng Công trình Dân dụng và Công nghiệp* Thiết kế công trình đặc biệt (UET.CIE3109, 3 TC), Thiết kế nhà bê tông cốt thép (UET.CIE3118, 3 TC), Tin học ứng dụng trong xây dựng (UET.CIE3119, 3 TC), Cấp thoát nước (UET.CIE3108, 3 TC), Thi công nhà dân dụng và công nghiệp (UET.CIE3110, 3 TC), Đồ án 4A: Đồ án thiết kế công trình dân dụng & công nghiệp (UET.CIE3111, 2 TC), Đồ án 5A: Đồ án thi công công trình dân dụng & công nghiệp (UET.CIE3112, 2 TC), *Định hướng Công trình Giao thông* Thiết kế hầm giao thông (UET.CIE3113, 3 TC), Thiết kế cầu (UET.CIE3120, 3 TC), Thiết kế đường ô tô (UET.CIE3121, 3 TC), Đồ án 4B – Thiết kế công trình giao thông (Đường
  ô tô/ Đường cao tốc/ Cầu/ Hầm) (UET.CIE3114, 2 TC), Đồ án 5B – Thi công công trình giao thông (Đường cao tốc/ Cầu) (UET.CIE3115, 2 TC), Tin học ứng dụng trong công trình cầu và đường (UET.CIE3116, 3 TC), Thi công công trình cầu và đường (UET.CIE3117, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2026-plus
  - uet-curriculum-civil-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Máy xây dựng và an toàn lao động (UET.CIE2035, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0098 -->
### GEN_TEM_0098 · temporal_specific · diem_chuan · 2024
**Câu hỏi:** Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) năm 2024 của UET là bao nhiêu?

**Đáp án chuẩn:** Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15) là 26,92 điểm (thang điểm 30).

```yaml
id: GEN_TEM_0098
category: temporal_specific
topic: diem_chuan
target_year: 2024
question: Điểm chuẩn trúng tuyển đại học chính quy theo điểm thi THPT ngành Mạng máy tính và truyền thông dữ liệu (mã CN15) năm 2024 của UET là bao nhiêu?
ground_truth_answer: Năm 2024, điểm chuẩn trúng tuyển đại học chính quy ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15) là 26,92 điểm (thang điểm 30).
key_facts:
- Mạng máy tính và truyền thông dữ liệu
- CN15
- 26,92
outdated_trap_answer: Nhầm với điểm chuẩn năm 2023 là 26.25 điểm.
source_doc_id: thong_bao_diem_trung_tuyen_2024
source_clause: Bảng điểm trúng tuyển năm 2024, mã CN15
source_sha256: bb90e841bc4b438ca103863287730d148373bc53faab4da37a945e58a1e51be4
evidence_quote: '[Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 26,92 điểm (thang điểm 30).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - thong_bao_diem_trung_tuyen_2024
  rag_answer: 'Năm học 2024-2025: [Điểm chuẩn / Điểm trúng tuyển năm 2024] Ngành Mạng máy tính và truyền thông dữ liệu (mã xét tuyển CN15): Điểm chuẩn / điểm trúng tuyển THPT năm 2024 là 26,92 điểm (thang điểm 30).'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0099 -->
### GEN_TEM_0099 · temporal_specific · ctdt · 2022
**Câu hỏi:** Theo danh mục học phần khóa QH-2022 của UET, môn Thực tập BIM trong Xây dựng – Giao thông với mã học phần CTE4014 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Thực tập BIM trong Xây dựng – Giao thông (mã học phần CTE4014) có khối lượng 2 tín chỉ.

```yaml
id: GEN_TEM_0099
category: temporal_specific
topic: ctdt
target_year: 2022
question: Theo danh mục học phần khóa QH-2022 của UET, môn Thực tập BIM trong Xây dựng – Giao thông với mã học phần CTE4014 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Thực tập BIM trong Xây dựng – Giao thông (mã học phần CTE4014) có khối lượng 2 tín chỉ.
key_facts:
- CTE4014
- Thực tập BIM trong Xây dựng – Giao thông
- '2'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE4014 (không phải 2 tín chỉ).
source_doc_id: uet-curriculum-civil-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (CTE4014 - Thực tập BIM trong Xây dựng – Giao thông)
source_sha256: 0073ca6e0abe3de1ee9fabaef9636d20c3082ace2a70a842404aee079a5a0b42
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ kỹ thuật xây dựng] Danh sách đầy đủ (36 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ kỹ thuật xây dựng (QH-2022-to-2024): Các học phần tự chọn chuyên ngành (36 môn): Môi trường pháp lý trong xây dựng (CTE3048, 2 TC), Hóa đại cương (CTE2016, 2 TC), Phong thủy trong xây dựng (CTE3016, 2 TC), Vật liệu tiên tiến trong Xây dựng – Giao thông (CTE3014, 2 TC), Chiến lược phát triển trong Xây dựng và Giao thông (CTE3017, 2 TC), Năng lượng mới và tiết kiệm năng lượng trong xây dựng và giao thông (CTE3013, 2 TC), Cơ sở quy hoạch (CTE2013, 2 TC), Phương pháp phần tử hữu hạn trong kỹ thuật xây dựng (CTE3057, 2 TC), Quản lý, khai thác và bảo trì công trình xây dựng (CTE3050, 2 TC), Tiếng Anh bổ trợ (UET1001, 4 TC), Tin học ứng dụng trong Xây dựng (CTE3058, 2 TC), Đồ án 2A: Nền và móng (CTE3059, 2 TC), Đồ án 3A: Kết cấu bê tông cốt thép (CTE3060, 2 TC), Đồ án 4A: Kết cấu thép (CTE3061, 2 TC), Thiết kế nhà bê tông cốt thép (CTE3062,
  3 TC), Đồ án 5A: Thiết kế nhà cao tầng (CTE3063, 2 TC), Kỹ thuật thi công (CTE3064, 2 TC), Thiết kế các công trình đặc biệt (CTE3065, 2 TC), Tổ chức thi công (CTE3066, 2 TC), Cấp thoát nước (CTE3027, 2 TC), Kỹ thuật điện (CTE3067, 2 TC), Tin học ứng dụng trong Giao thông (CTE3068, 2 TC), Đồ án 2B: Nền và móng (CTE3069, 2 TC), Đồ án 3B: Kết cấu bê tông cốt thép (CTE3070, 2 TC), Đồ án 4B: Kết cấu thép (CTE3071, 2 TC), Đồ án 5B: Thiết kế công trình cầu đường (CTE3072, 2 TC), Cơ sở công trình cầu (CTE3073, 2 TC), Thiết kế cầu (CTE3074, 3 TC), Thiết kế đường ô tô (CTE3075, 3 TC), Thi công đường (CTE3076, 3 TC), Thi công cầu (CTE3077, 2 TC), Thực tập kỹ thuật 1 *(Địa chất công trình, Trắc địa)* (CTE4012, 2 TC), Thực tập kỹ thuật 2 *(Cơ học đất, vật liệu xây dựng)* (CTE4013, 2 TC), Thực tập BIM trong Xây dựng – Giao thông (CTE4014, 2 TC), Thực tập tốt nghiệp (CTE4015, 2 TC), Đồ án tốt nghiệp (CTE4050, 10 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Thực tập BIM trong Xây dựng – Giao thông (CTE4014, 2 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0021 -->
### GEN_ACT_0021 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Tự động hóa quá trình sản xuất với mã học phần UET.CEA3094 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Tự động hóa quá trình sản xuất (mã học phần UET.CEA3094) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0021
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Tự động hóa quá trình sản xuất với mã học phần UET.CEA3094 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Tự động hóa quá trình sản xuất (mã học phần UET.CEA3094) có khối lượng 3 tín chỉ.
key_facts:
- UET.CEA3094
- Tự động hóa quá trình sản xuất
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.CEA3094 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-control-and-automation-QH-2025-plus
source_clause: Danh mục học phần (UET.CEA3094 - Tự động hóa quá trình sản xuất)
source_sha256: 658f7bbf955d6b42660ce2d23a0c809715dbd8848922f07b7a18d48fd7d225bf
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: UET.CEA3094 | Học phần: Tự động hóa quá trình sản xuất Automation in Manufacturing | Số tín chỉ: 3 tín chỉ | Số giờ học tập: 45 | 105 | UET.CEA2025'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-control-and-automation-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Tự động hóa quá trình sản xuất (UET.CEA3094, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0022 -->
### GEN_ACT_0022 · active_rule · ctdt · 2025
**Câu hỏi:** Theo danh mục học phần của UET, môn Đồ án tốt nghiệp với mã học phần UET.CIE4020 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Đồ án tốt nghiệp (mã học phần UET.CIE4020) có khối lượng 10 tín chỉ.

```yaml
id: GEN_ACT_0022
category: active_rule
topic: ctdt
target_year: 2025
question: Theo danh mục học phần của UET, môn Đồ án tốt nghiệp với mã học phần UET.CIE4020 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Đồ án tốt nghiệp (mã học phần UET.CIE4020) có khối lượng 10 tín chỉ.
key_facts:
- UET.CIE4020
- Đồ án tốt nghiệp
- '10'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.CIE4020 (không phải 10 tín chỉ).
source_doc_id: uet-curriculum-civil-engineering-QH-2025
source_clause: Danh mục học phần (UET.CIE4020 - Đồ án tốt nghiệp)
source_sha256: 2b618d427a57fc710d783c440ec2fa3453ff01f00c185acac24f21307ff7bd2f
evidence_quote: '[Khung chương trình đào tạo] 60 | UET.CIE4020 | Đồ án tốt nghiệp – CIE Graduation Thesis – CIE | 10 | \*'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-civil-engineering-QH-2026-plus
  - uet-curriculum-civil-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Đồ án tốt nghiệp (UET.CIE4020, 10 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0100 -->
### GEN_TEM_0100 · temporal_specific · ctdt · 2022
**Câu hỏi:** Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AER3016 (Khí động lực học) có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Khí động lực học (mã học phần AER3016) có khối lượng 4 tín chỉ.

```yaml
id: GEN_TEM_0100
category: temporal_specific
topic: ctdt
target_year: 2022
question: Trong chương trình đào tạo khóa QH-2022 tại UET, học phần AER3016 (Khí động lực học) có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Khí động lực học (mã học phần AER3016) có khối lượng 4 tín chỉ.
key_facts:
- AER3016
- Khí động lực học
- '4'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần AER3016 (không phải 4 tín chỉ).
source_doc_id: uet-curriculum-space-engineering-QH-2022-to-2024
source_clause: Danh mục học phần (AER3016 - Khí động lực học)
source_sha256: ffcd83ac90e92b2b33145e50d19548e4f6e7fe8639f85e9f7d2b6911d40797b1
evidence_quote: '[Khung chương trình đào tạo] Mã học phần: AER3016 | Học phần *(ghi bằng tiếng Việt và t: Khí động lực học *Aerodynamics* | Số tín chỉ: 4 tín chỉ | Số tín chỉ: 45 tín chỉ | Mã số học phần tiên quyết: 15'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-space-engineering-QH-2022-to-2024
  rag_answer: 'Năm học 2022-2023: Học phần Khí động lực học (AER3016, 4 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_TEM_0101 -->
### GEN_TEM_0101 · temporal_specific · ctdt · 2024
**Câu hỏi:** Theo danh mục học phần khóa QH-2024 của UET, môn Dung sai và kĩ thuật đo với mã học phần CTE3116 được quy định bao nhiêu tín chỉ?

**Đáp án chuẩn:** Học phần Dung sai và kĩ thuật đo (mã học phần CTE3116) có khối lượng 3 tín chỉ.

```yaml
id: GEN_TEM_0101
category: temporal_specific
topic: ctdt
target_year: 2024
question: Theo danh mục học phần khóa QH-2024 của UET, môn Dung sai và kĩ thuật đo với mã học phần CTE3116 được quy định bao nhiêu tín chỉ?
ground_truth_answer: Học phần Dung sai và kĩ thuật đo (mã học phần CTE3116) có khối lượng 3 tín chỉ.
key_facts:
- CTE3116
- Dung sai và kĩ thuật đo
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần CTE3116 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2024
source_clause: Danh mục học phần (CTE3116 - Dung sai và kĩ thuật đo)
source_sha256: 88fcaedb9b1e388d4f120106861d2af37fee59dca6140756e60aeb5472230a13
evidence_quote: '[Khung chương trình đào tạo] 46 | CTE3116 | Dung sai và kĩ thuật đo *Tolerances and Engineering Measurement* | 3 | 30 | 30 | 90'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2024
  rag_answer: 'Năm học 2024-2025: Học phần Dung sai và kĩ thuật đo (CTE3116, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0023 -->
### GEN_ACT_0023 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.AE3029 (Nguyên lý Định vị và dẫn đường Thiết bị hàng không) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Nguyên lý Định vị và dẫn đường Thiết bị hàng không (mã học phần UET.AE3029) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0023
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.AE3029 (Nguyên lý Định vị và dẫn đường Thiết bị hàng không) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Nguyên lý Định vị và dẫn đường Thiết bị hàng không (mã học phần UET.AE3029) có khối lượng 3 tín chỉ.
key_facts:
- UET.AE3029
- Nguyên lý Định vị và dẫn đường Thiết bị hàng không
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.AE3029 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-space-engineering-QH-2025
source_clause: Danh mục học phần (UET.AE3029 - Nguyên lý Định vị và dẫn đường Thiết bị hàng không)
source_sha256: 46ec537825af86ccb318eaab157e713c059c54c7241f7d1485a5b3b1eb93ed29
evidence_quote: '[Tổng hợp các môn học tự chọn ngành Công nghệ hàng không vũ trụ] Danh sách đầy đủ (40 học phần) các môn học tự chọn và bổ trợ ngành Công nghệ hàng không vũ trụ (QH-2025): Các học phần tự chọn chuyên ngành (40 môn): Tín hiệu và hệ thống (UET.ECE2057, 3 TC), Nguyên lý kỹ thuật điện tử (UET.ECE3204, 3 TC), Thiết kế và Vẽ kỹ thuật (UET.AE2001, 3 TC), Giới thiệu cơ học chất lưu tính toán (UET.AE2006, 3 TC), Cấu trúc dữ liệu và giải thuật (UET.CS1058, 3 TC), Lập trình nâng (UET.CS2043, 3 TC), *Định hướng chuyên sâu về Công nghệ thông tin, Điện tử Hàng không* Mạng truyền dữ liệu (UET.AE3032, 3 TC), Kỹ thuật điện từ (UET.ECE3160, 3 TC), Thiết kế mạch cao tần (UET.ECE3168, 3 TC), Hệ thống nhúng trong hàng không vũ trụ (UET.AE3000, 3 TC), Phát triển hệ thống nhúng bảo mật thiết bị (UET.AE3030, 3 TC), Nguyên lý (UET.AE3031, 3 TC), Nguyên lý truyền thông (UET.ECE3162, 3 TC), Kỹ thuật anten và truyền sóng (UET.ECE3171, 3 TC), Truyền thông vệ (UET.ECE3328, 3 TC), Vi điều khiển và ứng
  dụng (UET.ECE4200, 3 TC), *Định hướng chuyên sâu về Động lực học, Điều khiển và Cơ khí Hàng không* Động lực học bay và điều khiển (UET.AE3020, 3 TC), Kiểm tra và bảo dưỡng máy (UET.AE3023, 3 TC), Cơ học vật (UET.AE3024, 3 TC), Thiết kế (UET.AE3019, 3 TC), Nguyên lý máy (UET.AE3021, 3 TC), Mô hình tính toán mô phỏng và phân tích dữ liệu trong kỹ thuật hàng không (UET.AE3022, 3 TC), Vật liệu Hàng không (UET.AE3025, 3 TC), Mô phỏng, phân tích và điều khiển hệ thống động lực học (UET.AE3026, 3 TC), Hệ thống điện thủy khí hàng không (UET.AE3027, 3 TC), Điều khiển tự động (UET.AE3028, 3 TC), Nguyên lý Định vị và dẫn đường Thiết bị hàng không (UET.AE3029, 3 TC), *Định hướng chuyên sâu về Vệ tinh và Khoa học dữ liệu không gian* Học máy và học sâu với dữ liệu không (UET.AE3013, 3 TC), Hạ tầng thông tin không (UET.AE3015, 3 TC), Cơ học bay và quỹ đạo trong Hàng không Vũ trụ (UET.AE3017, 3 TC), Kỹ thuật vệ (UET.AE3018, 3 TC), Viễn thám và Xử lý ảnh vệ (UET.AE3009, 3 TC), Cơ sở hệ thống thông tin
  địa lý GIS (UET.AE3010, 3 TC), Lập trình cho khoa học dữ liệu không (UET.AE3011, 3 TC), Cơ sở dữ liệu không gian và (UET.AE3012, 3 TC), Xử lý dữ liệu không gian lớn trên nền tảng đám mây (UET.AE3014, 3 TC), Các vấn đề hiện đại trong Viễn thám và GIS (UET.AE3016, 3 TC), Đồ án vệ (UET.AE3033, 3 TC), Giới thiệu Trí tuệ nhân tạo (UET.AI2010, 3 TC), Công nghệ phần mềm (UET.CS2045, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-space-engineering-QH-2026-plus
  - uet-curriculum-space-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Nguyên lý Định vị và dẫn đường Thiết bị hàng không (UET.AE3029, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0024 -->
### GEN_ACT_0024 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.IGD4041 (Thực tập tốt nghiệp) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Thực tập tốt nghiệp (mã học phần UET.IGD4041) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0024
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.IGD4041 (Thực tập tốt nghiệp) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Thực tập tốt nghiệp (mã học phần UET.IGD4041) có khối lượng 3 tín chỉ.
key_facts:
- UET.IGD4041
- Thực tập tốt nghiệp
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.IGD4041 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-industrial-graphic-design-QH-2025-plus
source_clause: Danh mục học phần (UET.IGD4041 - Thực tập tốt nghiệp)
source_sha256: 931f93b84ec3ebc79859de32dcbc050fa44bbf7cfe82d75e305ae08d07b48576
evidence_quote: '[Khung chương trình đào tạo] 69 | UET.IGD4041 | Thực tập tốt nghiệp – IGD Graduation Internship – IGD | 3 | \*'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-industrial-graphic-design-QH-2025-plus
  rag_answer: 'Năm học 2025-2026: Học phần Thực tập tốt nghiệp (UET.IGD4041, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

<!-- qa:start id=GEN_ACT_0025 -->
### GEN_ACT_0025 · active_rule · ctdt · 2025
**Câu hỏi:** Học phần UET.AI2010 (Giới thiệu Trí tuệ nhân tạo) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?

**Đáp án chuẩn:** Học phần Giới thiệu Trí tuệ nhân tạo (mã học phần UET.AI2010) có khối lượng 3 tín chỉ.

```yaml
id: GEN_ACT_0025
category: active_rule
topic: ctdt
target_year: 2025
question: Học phần UET.AI2010 (Giới thiệu Trí tuệ nhân tạo) trong chương trình đào tạo đại học tại UET có thời lượng mấy tín chỉ?
ground_truth_answer: Học phần Giới thiệu Trí tuệ nhân tạo (mã học phần UET.AI2010) có khối lượng 3 tín chỉ.
key_facts:
- UET.AI2010
- Giới thiệu Trí tuệ nhân tạo
- '3'
outdated_trap_answer: Trả lời sai số tín chỉ của học phần UET.AI2010 (không phải 3 tín chỉ).
source_doc_id: uet-curriculum-artificial-intelligence-QH-2025-plus
source_clause: Danh mục học phần (UET.AI2010 - Giới thiệu Trí tuệ nhân tạo)
source_sha256: f5ac2a096c26f81bf0aea043c8ff48daec7da00d6193d521c600439b43642e8c
evidence_quote: '[Tổng hợp các môn học / học phần ngành Trí tuệ nhân tạo] Chương trình đào tạo ngành Trí tuệ nhân tạo (QH-2025-plus) gồm các môn học / học phần chuyên ngành tiêu biểu: Tư duy tính toán (UET.COM1050, 5 TC), Cơ sở toán học của Trí tuệ nhân tạo (UET.AI2012, 3 TC), Quá trình ngẫu nhiên (UET.ECE1062, 3 TC), Thống kê ứng dụng (UET.MAT2054, 3 TC), Xử lý tín hiệu số (UET.ECE2062, 3 TC), Giới thiệu Trí tuệ nhân tạo (UET.AI2010, 3 TC), Phương pháp luận lập trình (UET.AI2013, 3 TC), Cấu trúc dữ liệu và giải thuật (UET.CS1058, 3 TC), Biểu diễn tri thức và tìm kiếm nâng (UET.AI2014, 3 TC), Lập trình xử lý dữ liệu (UET.DSE2049, 3 TC), Cơ sở hệ thống máy tính (UET.AI2011, 3 TC), Cơ sở dữ liệu (UET.IS2099, 3 TC).'
sha_tier: unregistered
review_status: candidate
paraphrased: false
rag_check:
  label: verified
  key_fact_score: 1.0
  doc_matched: true
  ohr: 0.0
  cited_doc_ids:
  - uet-curriculum-space-engineering-QH-2026-plus
  - uet-curriculum-artificial-intelligence-QH-2025-plus
  - uet-curriculum-space-engineering-QH-2025
  rag_answer: 'Năm học 2026-2027: Học phần Giới thiệu Trí tuệ nhân tạo (UET.AI2010, 3 TC) [Lưu ý: dữ liệu CTĐT tham khảo, chưa duyệt độc lập]'
```
<!-- qa:end -->

## 4. Mục bị loại qua cổng kiểm định (`rejected`: 5 mục)

<!-- rejected:start ref=cal:Học_kỳ_II:2023 -->
```yaml
candidate_ref: cal:Học kỳ II:2023
question: Theo kế hoạch học tập năm học 2023-2024 của UET, Học kỳ II diễn ra từ ngày nào đến ngày nào?
source_doc_id: uet-2023-ke-hoach-hoc-tap-2023-3ad1bf476e
reason: 'G6_DUPLICATE: near-duplicate of an already selected question'
```
<!-- rejected:end -->

<!-- rejected:start ref=cal:Học_kỳ_I:2026 -->
```yaml
candidate_ref: cal:Học kỳ I:2026
question: Theo kế hoạch học tập năm học 2026-2027 của UET, Học kỳ I diễn ra từ ngày nào đến ngày nào?
source_doc_id: uet-2026-ke-hoach-hoc-tap-2026-413e3e36cd
reason: 'G6_DUPLICATE: near-duplicate of an already selected question'
```
<!-- rejected:end -->

<!-- rejected:start ref=cal:Học_kỳ_I:2025 -->
```yaml
candidate_ref: cal:Học kỳ I:2025
question: Theo kế hoạch học tập năm học 2025-2026 của UET, Học kỳ I diễn ra từ ngày nào đến ngày nào?
source_doc_id: uet-2025-ke-hoach-hoc-tap-2025-1372cdf5f4
reason: 'G6_DUPLICATE: near-duplicate of an already selected question'
```
<!-- rejected:end -->

<!-- rejected:start ref=schol_tier:uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe:13 -->
```yaml
candidate_ref: schol_tier:uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe:13
question: Quy định mức học bổng KKHT năm học 2025-2026 áp dụng cho sinh viên Chuẩn, khóa QH-2022 (ngành CNNN) đạt Loại Xuất sắc và Loại Giỏi mỗi tháng là bao nhiêu?
source_doc_id: uet-2025-quy-dinh-muc-hoc-bong-2025-2c0c46d3fe
reason: 'G6_DUPLICATE: near-duplicate of an already selected question'
```
<!-- rejected:end -->

<!-- rejected:start ref=issuance:uet-2024-dinh-muc-hoc-phi-sau-dai-hoc-2024-58724ca756 -->
```yaml
candidate_ref: issuance:uet-2024-dinh-muc-hoc-phi-sau-dai-hoc-2024-58724ca756
question: Văn bản 'Định mức học phí đào tạo sau đại học năm học 2024-2025' áp dụng cho năm học 2024-2025 tại UET được ban hành kèm theo Quyết định hoặc Kế hoạch số hiệu nào?
source_doc_id: uet-2024-dinh-muc-hoc-phi-sau-dai-hoc-2024-58724ca756
reason: 'G6_DUPLICATE: near-duplicate of an already selected question'
```
<!-- rejected:end -->
