# Theory-first manuscript draft

Anonymous internal working draft. No author list, personal email, or affiliation block is included in the main text; scholarly names remain in citations.

## Files
- `main.tex`: self-contained RevTeX 4.2 source.
- `references.bib`: editable bibliography database; the current source embeds the bibliography for portable compilation.
- `build.sh`: runs pdflatex three times to resolve citations and cross-references.

## Build
Requires `pdflatex` and RevTeX 4.2:

```bash
bash build.sh
```

## Scope
Retains introduction, microscopic model, analysis observables, theoretical derivations, discussion, conclusions, and appendices. Empirical Results and all figure environments are omitted. This is an internal working draft, not submission-ready; mathematical consistency, bibliography metadata, and closure-to-data validation still require scientific review.
