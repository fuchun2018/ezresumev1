# TODO

## Phase 1: Multi-Resume Refactor (in progress)

- [ ] 實作 `ResumeResolver` ABC 和 `LocalResumeResolver`
- [ ] API body 加 `resume_id`，移除 hardcoded path
- [ ] 建立 `data/{resume_id}/resume.pdf` 目錄結構
- [ ] 更新 `ResumeProcessor` 接受 `resume_id`
- [ ] 錯誤處理：`resume_id` 不存在 → 404

## Phase 1.5: Data to DB/S3

- [ ] 選擇 storage 方案（GCS / S3 / Firebase Storage）
- [ ] `GCSResumeResolver` 或對應的 cloud resolver 實作
- [ ] resume.pdf 從本地 `data/` 搬到 cloud storage
- [ ] 配合 backoffice 管理介面上傳 resume

## Phase 2: Agent Integration

- [ ] 定義 Hub ↔ Agent 通訊協議（HTTP API contract）
- [ ] Hub 加入呼叫外部 agent 服務的能力
- [ ] `resume_id` routing：找到對應 agent service，轉發 interviewer 問題
- [ ] 支援 conversational follow-up（對話狀態管理）

## Phase 2.5: Fallback

- [ ] Agent 不可用時，Hub 用現有 RAG pipeline 作為 fallback
- [ ] 健康檢查 / timeout 機制判斷 agent 是否可用
- [ ] Fallback 回應標記（讓前端知道是 fallback 回應）

## Phase 3: Production Hardening

- [ ] **Firebase Auth 整合**：後端加 JWT 驗證（`firebase-admin` SDK）
- [ ] API middleware 驗證 `Authorization: Bearer <token>`
- [ ] Rate limiting / quota 管理
- [ ] Monitoring / observability

## Tech Debt: 待決定事項

- [ ] **輸出格式**：純文字 vs 結構化 JSON
- [ ] **Agent 專案**：獨立專案的技術選型（framework、hosting、skills 格式）
