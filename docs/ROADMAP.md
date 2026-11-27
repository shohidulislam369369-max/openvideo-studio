# Roadmap

## Implemented in 0.2.0
- [x] Replicate prediction API adapter and polling
- [x] SQLite persistence for jobs and scenes
- [x] Scene storyboard endpoints and starter UI
- [x] Media upload endpoint
- [x] FFmpeg concat rendering endpoint
- [x] Docker persistent media volume

## Next milestones
- [ ] Validate one selected Replicate model end-to-end; add model-specific input mapping and cost estimation
- [ ] Scene-to-generation orchestration (one generation per scene)
- [ ] FFmpeg normalization, transitions, audio mix, subtitles, aspect-ratio presets
- [ ] Authentication, encrypted per-user API credential vault, quotas, cost preview and spend confirmation
- [ ] PostgreSQL + Redis workers, progress events, retries and cancellation
- [ ] Private object storage, signed download URLs, moderation, abuse prevention and audit logs
- [ ] Additional official provider adapters (Veo, Kling, Seedance, etc.) where API access and terms permit
