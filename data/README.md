# data/

All data here is **synthetic**. Never commit real client or counterparty data.

- `sample/`: tiny fixtures used by the backend and tests (breaks, trades, SSI).
- `sops/`: sample SOP Markdown used by the local retriever.
- `synthetic/`: the generated data pack: 150 SSIs, 5,000 trades and 300 historical break tickets,
  built to the discovery distributions. See [`synthetic/README.md`](synthetic/README.md) for the
  data dictionary, and regenerate with `backend/scripts/generate_synthetic_data.py`.

Add the rest of the Appendix B pack (emails, confirmation PDFs, SOPs) to this folder when it arrives. SSI data is
classified confidential, even when synthetic, so keep account numbers masked in logs.
