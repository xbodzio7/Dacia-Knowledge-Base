# Jogger brochure residual reconciliation — pages 17, 18, 22 and 23

- Report ID: `jogger_brochure_pages17_18_22_23_residual_reconciliation_20261218_001`
- Source: `PDF/Broszury/DACIA JOGGER broszura 20251217.pdf` (`eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`)
- Reviewed: 2026-12-18
- Candidate ledger: `data/reporting/official_dacia_pdf_candidate_ledger.json`
- Candidates reviewed: 125 (page 17: 38; page 18: 34; page 22: 36; page 23: 17)
- New master records: **6** — canonical `usb_ports_count=3` for all six Journey configurations (5-/7-seat × Eco-G 120, TCe 110, Hybrid 155).
- Page 18 accessories and page 23 disclaimer excluded; page 22 dimension/cargo observations already covered.
- No PDF re-rendering or re-extraction.

The numeric USB-C port count was missing from Jogger master values. Page 17 explicitly states three USB-C sockets for Journey. The existing `usb_ports_count` attribute was reused; no alias attribute was created.

Import specification: `data/imports/brochure_technical_values/jogger-journey-usb-ports-20251217.json`.
