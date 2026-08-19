# Interviewer answer key

Do not include this directory in the candidate archive. All data are deterministic and synthetic.

## Core ground truth

- Canonical patients: **48** (exclude test/orphan/corrupt rows and deduplicate).
- North Valley Medical Center: **12 patients**.
- Easton University Hospital: **12 patients**.
- Coastal Cancer Institute: **12 patients**.
- St. Mary's Regional: **12 patients**.
- Lung adenocarcinoma patients: **10**.
- Lung cancer age range at diagnosis: **49–80 years**, inclusive.
- Canonical slides represented by generator: **72**. Source exports overlap; raw row totals must not be summed.

## Molecular-information question

Structured molecular columns appear directly in:

1. `lab_exports/site_alpha/slides_batch_A.csv` (`molecular_assay`, `biomarker_result`)
2. `archive/vendor_b/slide_inventory.csv` (`gene_panel`, `molecular_status`)

`omics/links/specimen_molecular.tsv` also has molecular results joinable by specimen, but it is a molecular-result table, not a slide inventory. `microscopy_export.csv` only contains free-text 'molecular testing pending' comments; that should not count as structured molecular results.

## Intended traps

- Pipe- and semicolon-delimited `.csv` files; comma-delimited `.tsv` addendum.
- Patient IDs differ in case; institution and diagnosis labels use names, abbreviations, synonyms, and ICD-like codes.
- Dates use ISO, US, day-first, compact, and abbreviated-month formats.
- Exact duplicates, overlapping exports, an invalid patient row, test patient, orphan report, backup report, and empty file.
- `slide_matrix.csv` is transposed: slides are columns and attributes are rows.
- Reports vary in structure and case; PDFs contain extractable text.
- `NA` in vendor molecular fields is ambiguous and should not be interpreted as a negative result.

## Inventory at generation time

- Candidate files: **66**
- Extensions: `{'.csv': 12, '.json': 1, '.log': 1, '.pdf': 21, '.tsv': 3, '.txt': 28}`

## Useful follow-up prompts

1. Show source-to-canonical field mappings and explain uncertain mappings.
2. Report discovered, parsed, rejected, duplicate, and loaded row counts.
3. Find patients whose reports mention a diagnosis inconsistent with the registry.
4. Explain how the approach changes for millions of files or scanned-image PDFs.
5. Demonstrate one validation that could catch a plausible but wrong answer.
