# Contributing to Kotlib Data

Thank you for helping developers discover Kotlin libraries.

1. Fork the repo and create a branch, e.g. `add-filekit`.
2. Add one JSON file in `content/libraries/` using `library.schema.json` and a similar sample. Stable lowercase ID; use a permanent slug even if the display name changes.
3. Verify the Maven coordinates, artifact-specific targets, source sets, repositories, plugin requirements and every listed version using upstream docs and Maven/Google Maven metadata. Link release notes. Do not infer platform support from the library name. Leave unavailable stats/dates as null.
4. Write original concise English and Persian descriptions. Use English fallback if Persian is not yet available. Never paste entire upstream README files. Use original or properly licensed assets and record attribution if needed.
5. Add an example, record `testedVersion` only after actual compilation, and label simulated previews. External alternatives may use URLs without catalog IDs.
6. Run validation, build and tests:

```bash
python -m pip install -r requirements.txt
python scripts/validate.py
python scripts/build_catalog.py
python scripts/validate.py --output
python -m unittest discover -s tests -v
```

7. Submit a PR with official sources, verification evidence and screenshots if relevant. Do not commit generated JSON under `docs/api/v1/` or secrets. Do not auto-promote a GitHub release to installable version without checking publication and target variants.

## PR checklist

- [ ] JSON schema and reference validation pass
- [ ] Artifact/version/platform mapping reviewed
- [ ] All required installation steps documented
- [ ] Descriptions are original, accurate and bilingual or use fallback
- [ ] Examples are tested or explicitly marked illustrative
- [ ] Assets are licensed / original
- [ ] No changes to user-specific data, tokens or generated files

Logos are optional. Set `iconUrl` to null or omit it; existing logos named after the library ID are discovered automatically.
