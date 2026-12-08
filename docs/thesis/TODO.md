# Thesis document — pending items

What the student still has to fill in or verify before submitting. Search the chapters for the
`[PENDIENTE` and `[VERIFICAR` markers (e.g. `grep -rn "PENDIENTE\|VERIFICAR" docs/thesis/*.md`).
The thesis itself is written in Spanish; this checklist and the code are in English.

## Personal and institutional data
- [ ] Cover page: name, student ID, school, advisor and their degree, city, month and year.
- [ ] Acceptance note, dedication and acknowledgements (optional).
- [ ] Institutional framework: mission, vision and program data from official ETO sources.
- [ ] Research line the project belongs to.
- [ ] Full reference of the degree-options regulation (year, agreement number, issuing body).
- [ ] Confirm the numbering gap from article 16 to 22 in the regulation currently in force.
- [ ] Adapt the document to the institutional format (RPSI-36-02 or whatever the Committee requires): margins, font, line spacing, APA/ICONTEC rules.

## Literature review
- [ ] Add 2 to 4 verified prior works on RAG assistants or university chatbots (preferably from Colombia/Latin America).
- [ ] Check whether there are related previous degree projects at the ETO.
- [ ] Verify the page range of Gao, Yen et al. (2023) and the access date of the Anthropic documentation.
- [ ] Review the model provider's current terms of use and data-retention policy.

## Methodology
- [ ] Approximate number of students in the target population.
- [ ] Decide with the advisor whether to run the usability survey (requires informed consent).
- [ ] Decide whether a significance test is required (e.g. McNemar).

## Development and results (require running the code)
- [ ] Who reviewed the 52-question set and when (counts are already included).
- [ ] Final `bm25_threshold` value (sweep in `metrics.json`); validate `dense_threshold = 0.86` on a separate question set (overfitting risk).
- [ ] Section 6.4.2: key code excerpts and screenshots.
- [ ] Result of the 30 automated tests (`pytest`) and coverage.
- [ ] Tables 6.8 to 6.12 with the `rag evaluate` values for C1–C4 (results folder, commit, model, repetitions) and a manual review of the ambiguous questions AMB01–AMB07.
- [ ] Results analysis (6.6.3), adjustments made (6.6.5) and lessons learned (6.7.4).
- [ ] If the corpus is extended, list the added documents (6.1.1).

## Wrap-up
- [ ] Abstract (Spanish and English): add the sentence with the main results.
- [ ] Conclusions 2, 3 and 5: rewrite with the data (they are hypotheses for now).
- [ ] Schedule: align the dates with the Committee's research calendar.
- [ ] Budget: verify the exchange rate, the current API pricing and the institutional rates.
- [ ] Appendices D (confirm the final prompt), E (regenerate if the configs change), F and G.
- [ ] Web UI labels are in English: decide whether to translate them for students (section 6.4).
- [ ] Rebuild the document with `.venv/bin/python -I tools/build_thesis.py`, then update the table of contents in Word (right click → Update field) if an automatic index is inserted.
