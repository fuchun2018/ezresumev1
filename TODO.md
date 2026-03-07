# Tech Debt & Future Work

## API Endpoints
- [ ] `POST /api/interview/followup` — 追問功能，讓前端可以針對面試腳本提出後續問題

## Multi-Resume Support — Phase 1: Local Refactor

- [ ] 建立 `ResumeResolver` ABC（`services/resume_resolver.py`），定義 `get_resume_path(resume_id) -> str`
- [ ] 實作 `LocalResumeResolver`，從 `data/{resume_id}/resume.pdf` 讀取履歷
- [ ] 將 `util/resume_selector.py` 的使用處改為注入 `ResumeResolver`
- [ ] 更新 `POST /api/interview/generate` endpoint，接受 `{ "resume_id": "..." }` body
- [ ] resume_id 不存在時回傳 404，缺少時回傳 422
- [ ] 更新 `CoreDependencies` 以支援 `ResumeResolver` 注入
- [ ] 將 `data/resume.pdf` 搬移到 `data/{resume_id}/resume.pdf`（已完成：`data/john/resume.pdf`）
- [ ] 為新 API 撰寫測試（TDD — 測試已先寫，程式碼待實作）

## Security
- [ ] 評估是否需要更進階的 rate limiting 策略（per-session, per-endpoint）
- [ ] 部署時設定正確的 `ALLOWED_ORIGINS` 環境變數
- [ ] 未來考慮 access token 機制，避免 resume_id 直接暴露給 hiring company

## Architecture Notes (2026-03-06)
- Channel ID 是前端概念，不進後端 API
- Resume 由 backoffice 管理，不透過 API 上傳
- resume_id 與 channel_id 解耦：後端只認 resume_id
