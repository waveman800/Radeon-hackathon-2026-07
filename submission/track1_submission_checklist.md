# Track 1 Submission Checklist

## Project Identity

- **Project title**: Radeon Multimodal Search & Retriever (多模态搜索)
- **Track**: Track 1
- **Submitter**: Liu Xiaoning
- **Repository language**: English

## Included In This Repository

- [x] Source code
- [x] English README
- [x] ROCm deployment files
- [x] Web demo page
- [x] Example dataset
- [x] Project profile source document
- [x] Supplementary poster outline source document
- [x] Bilingual demo PPT source document

## Files Prepared

- `README.md`
- `embedding.py`
- `index.html`
- `Dockerfile.rocm-nomodel`
- `docker-compose.rocm-nomodel.yml`
- `submission/track1_project_profile.md`
- `submission/track1_poster_outline.md`
- `submission/track1_demo_ppt_bilingual.md`

## Still Required Before Final Submission

- [ ] Export `submission/track1_project_profile.md` to PDF
- [ ] Prepare and upload the demo video
- [ ] Convert the poster outline into final PPT or poster material
- [ ] Final check of the public repository content before submission

## Validation Notes

- Current source code defines `/api-info`, `/health`, `/v1/embeddings`, and `/v1/search`
- Python compilation check passed for `embedding.py` and `demo_search.py`
- Demo dataset currently contains 18 indexed example images
- ROCm service restart could not be repeated in the current tool sandbox because `/dev/kfd` is restricted
