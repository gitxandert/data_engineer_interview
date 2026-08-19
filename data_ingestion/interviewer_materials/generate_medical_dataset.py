#!/usr/bin/env python3
"""Generate a deterministic, synthetic, deliberately messy medical-data exercise."""

from __future__ import annotations

import csv
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "candidate_dataset"
INTERVIEWER = ROOT / "interviewer_materials"
RNG = random.Random(731904)

INSTITUTIONS = [
    ("NORTH", "North Valley Medical Center"),
    ("EAST", "Easton University Hospital"),
    ("COAST", "Coastal Cancer Institute"),
    ("STMARY", "St. Mary's Regional"),
]
INSTITUTION_VARIANTS = {
    "NORTH": ["North Valley Medical Center", "North Valley MC", "NVMC", "north valley"],
    "EAST": ["Easton University Hospital", "Easton Univ Hosp", "EUH", "easton university"],
    "COAST": ["Coastal Cancer Institute", "Coastal CA Inst", "CCI", "coastal cancer institute"],
    "STMARY": ["St. Mary's Regional", "Saint Marys Regional", "SMR", "ST MARY'S"],
}
CANCERS = ["Lung adenocarcinoma", "Breast carcinoma", "Colorectal adenocarcinoma", "Melanoma", "Prostate adenocarcinoma"]
CANCER_VARIANTS = {
    "Lung adenocarcinoma": ["Lung adenocarcinoma", "lung adeno", "NSCLC - adenocarcinoma", "C34.90"],
    "Breast carcinoma": ["Breast carcinoma", "invasive breast ca", "C50.919"],
    "Colorectal adenocarcinoma": ["Colorectal adenocarcinoma", "colon adeno", "CRC", "C18.9"],
    "Melanoma": ["Melanoma", "malignant melanoma", "C43.9"],
    "Prostate adenocarcinoma": ["Prostate adenocarcinoma", "prostate ca", "C61"],
}


def mkdir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_text(path: Path, text: str) -> None:
    mkdir(path.parent)
    path.write_text(text, encoding="utf-8")


def write_rows(path: Path, header: list[str], rows: list[list[object]], delimiter: str = ",") -> None:
    mkdir(path.parent)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter=delimiter)
        writer.writerow(header)
        writer.writerows(rows)


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_simple_pdf(path: Path, lines: list[str]) -> None:
    """Write a small valid, text-based PDF using only Python standard library."""
    mkdir(path.parent)
    commands = ["BT", "/F1 10 Tf", "54 760 Td"]
    for index, line in enumerate(lines):
        if index:
            commands.append("0 -16 Td")
        commands.append(f"({pdf_escape(line)}) Tj")
    commands.append("ET")
    stream = "\n".join(commands).encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode())
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    path.write_bytes(output)


def age_on(dob: date, event: date) -> int:
    return event.year - dob.year - ((event.month, event.day) < (dob.month, dob.day))


def make_patients() -> list[dict[str, object]]:
    patients = []
    for offset in range(48):
        patient_id = f"P{1001 + offset}"
        institution_code, institution = INSTITUTIONS[offset % len(INSTITUTIONS)]
        diagnosis = CANCERS[(offset * 3 + offset // 7) % len(CANCERS)]
        birth_year = 1938 + ((offset * 7) % 55)
        dob = date(birth_year, 1 + (offset * 5) % 12, 1 + (offset * 11) % 27)
        diagnosis_date = date(2018 + offset % 7, 1 + (offset * 3) % 12, 2 + (offset * 7) % 25)
        patients.append(
            {
                "patient_id": patient_id,
                "dob": dob,
                "sex": ["F", "M", "X", "F"][offset % 4],
                "institution_code": institution_code,
                "institution": institution,
                "zip": f"{10010 + offset * 37:05d}",
                "diagnosis": diagnosis,
                "diagnosis_date": diagnosis_date,
                "stage": ["I", "II", "III", "IV", "Unknown"][offset % 5],
                "status": ["active", "remission", "follow-up"][offset % 3],
            }
        )
    return patients


def make_slides(patients: list[dict[str, object]]) -> list[dict[str, object]]:
    slides = []
    stains = ["H&E", "H and E", "IHC: PD-L1", "PAS", "H&E"]
    tissues = ["lung", "breast", "colon", "skin", "prostate"]
    for i, patient in enumerate(patients):
        for specimen_number in range(1, 2 + (i % 2)):
            specimen_id = f"SP-{int(str(patient['patient_id'])[1:])}-{specimen_number}"
            slide_id = f"SLD{22000 + len(slides)}"
            collection_date = patient["diagnosis_date"] + timedelta(days=specimen_number - 1)
            slides.append(
                {
                    "slide_id": slide_id,
                    "specimen_id": specimen_id,
                    "patient_id": patient["patient_id"],
                    "institution_code": patient["institution_code"],
                    "tissue": tissues[i % len(tissues)],
                    "stain": stains[(i + specimen_number) % len(stains)],
                    "collection_date": collection_date,
                    "block": f"B{1 + i % 8:02d}",
                }
            )
    return slides


def write_patient_sources(patients: list[dict[str, object]]) -> None:
    first = patients[:16]
    write_rows(
        DATASET / "incoming/site_alpha/demographics_2023.csv",
        ["pat_id", "birth_date", "gender", "facility", "postal_code"],
        [[p["patient_id"], p["dob"].isoformat(), p["sex"], p["institution"], p["zip"]] for p in first],
    )

    second = patients[16:32]
    rows = [
        [p["patient_id"], p["dob"].strftime("%m/%d/%Y"), {"F": "Female", "M": "Male", "X": "Other"}[str(p["sex"])],
         INSTITUTION_VARIANTS[str(p["institution_code"])][(i + 1) % 4], p["zip"]]
        for i, p in enumerate(second)
    ]
    rows.append(rows[4].copy())  # Exact duplicate.
    rows.append(["P-ERROR", "31/31/2020", "?", "UNKNOWN PLACE", "not-a-zip"])
    write_rows(
        DATASET / "archive/2019/system_dump/patient_export.csv",
        ["MRN", "DOB", "biological_sex", "site_name", "ZIP"], rows, delimiter="|",
    )

    third = patients[32:]
    write_rows(
        DATASET / "radiology/dropbox/patient_index.csv",
        ["medical_record_number", "hospital", "date_of_birth", "sex_at_birth", "loaded_on"],
        [[p["patient_id"].lower(), INSTITUTION_VARIANTS[str(p["institution_code"])][2],
          p["dob"].strftime("%d-%b-%Y"), p["sex"], "2025-01-09"] for p in third],
        delimiter=";",
    )
    write_rows(
        DATASET / "incoming/site_alpha/contact_update.csv",
        ["patient", "zip_code", "institution_abbrev"],
        [[p["patient_id"], p["zip"], p["institution_code"]] for p in patients[5:13]],
    )


def write_registry(patients: list[dict[str, object]]) -> None:
    rows = []
    for i, p in enumerate(patients):
        rows.append([
            p["patient_id"].lower() if i % 9 == 0 else p["patient_id"],
            CANCER_VARIANTS[str(p["diagnosis"])][i % len(CANCER_VARIANTS[str(p["diagnosis"])])],
            p["diagnosis_date"].strftime(["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y"][i % 3]),
            p["stage"], p["status"], INSTITUTION_VARIANTS[str(p["institution_code"])][i % 4],
        ])
    rows.append(rows[11].copy())
    rows.append(["P9999", "unknown primary", "not recorded", "", "test", "TRAINING HOSPITAL"])
    write_rows(
        DATASET / "clinical/registry/tumor_registry.tsv",
        ["patient_key", "primary_diagnosis", "dx_dt", "tumor_stage", "disease_status", "reporting_center"],
        rows, delimiter="\t",
    )

    # A small comma-delimited addendum whose extension suggests TSV.
    write_rows(
        DATASET / "incoming/2024-02/registry_addendum.tsv",
        ["MRN", "diagnosis_note", "entered"],
        [[p["patient_id"], f"History of {str(p['diagnosis']).lower()}", "02/15/2024"] for p in patients[8:14]],
        delimiter=",",
    )


def write_slide_sources(slides: list[dict[str, object]]) -> None:
    alpha = [s for s in slides if s["institution_code"] in {"NORTH", "EAST"}][:28]
    rows = []
    for i, s in enumerate(alpha):
        assay = "NGS-50" if i % 6 == 0 else ""
        biomarker = ["EGFR L858R", "KRAS G12C", "ALK negative"][i % 3] if assay else ""
        rows.append([s["slide_id"], s["patient_id"], s["specimen_id"], s["tissue"], s["stain"],
                     s["collection_date"].isoformat(), assay, biomarker, f"{67 + i % 25}%"])
    write_rows(
        DATASET / "lab_exports/site_alpha/slides_batch_A.csv",
        ["slide_id", "patient_id", "specimen_id", "tissue_type", "stain", "collection_date",
         "molecular_assay", "biomarker_result", "tumor_content"], rows,
    )

    microscopy = slides[22:50]
    write_rows(
        DATASET / "incoming/2024-02/microscopy_export.csv",
        ["scan_file", "staining", "block", "subject", "sample", "organ", "scan_date", "comments"],
        [[f"{s['slide_id']}.svs", s["stain"], s["block"], str(s["patient_id"]).lower(), s["specimen_id"],
          str(s["tissue"]).upper(), s["collection_date"].strftime("%m/%d/%y"),
          "molecular testing pending" if i % 13 == 0 else ""] for i, s in enumerate(microscopy)],
    )

    vendor = slides[45:]
    rows = []
    for i, s in enumerate(vendor):
        panel = "OncoPanel v3" if i % 5 == 0 else "NA"
        molecular_status = ["BRAF V600E DETECTED", "MSI stable", "No variant detected"][i % 3] if panel != "NA" else "NA"
        rows.append([s["specimen_id"], s["slide_id"], s["patient_id"], s["collection_date"].strftime("%d-%m-%Y"),
                     s["tissue"], s["stain"], panel, molecular_status])
    rows.append(rows[2].copy())
    write_rows(
        DATASET / "archive/vendor_b/slide_inventory.csv",
        ["accession", "image_barcode", "subject_key", "date_collected", "anatomic_site", "dye",
         "gene_panel", "molecular_status"], rows, delimiter="|",
    )

    matrix = slides[8:14]
    header = ["attribute"] + [str(s["slide_id"]) for s in matrix]
    rows = [
        ["patient"] + [str(s["patient_id"]) for s in matrix],
        ["specimen"] + [str(s["specimen_id"]) for s in matrix],
        ["tissue"] + [str(s["tissue"]) for s in matrix],
        ["stain"] + [str(s["stain"]) for s in matrix],
        ["collected"] + [s["collection_date"].strftime("%Y%m%d") for s in matrix],
    ]
    write_rows(DATASET / "radiology/dropbox/slide_matrix.csv", header, rows)

    # Molecular table links through specimen_id, but is not itself a slide inventory.
    molecular = []
    for i, s in enumerate(slides[::7]):
        molecular.append([s["specimen_id"], ["EGFR", "KRAS", "BRAF", "TP53"][i % 4],
                          ["positive", "negative", "pathogenic", "VUS"][i % 4], f"{4 + i * 2}%"])
    write_rows(
        DATASET / "omics/links/specimen_molecular.tsv",
        ["specimen", "gene", "interpretation", "variant_allele_fraction"], molecular, delimiter="\t",
    )


def pathology_text(patient: dict[str, object], index: int) -> str:
    pid = str(patient["patient_id"])
    dx = str(patient["diagnosis"])
    specimen = f"SP-{pid[1:]}-1"
    formats = [
        f"SURGICAL PATHOLOGY\nMRN: {pid}\nAccession: {specimen}\nCollected: {patient['diagnosis_date']}\nFINAL DIAGNOSIS:\n{dx}.\nStage: {patient['stage']}\n",
        f"Patient={pid} | specimen={specimen}\nDIAGNOSIS -- {dx.upper()}\nClinical site: {patient['institution']}\nSigned electronically.\n",
        f"CASE {specimen}\nSUBJECT {pid.lower()}\nMicroscopic description: lesional tissue present.\nConclusion: findings support {dx}.\n",
        f"Path report\nID {pid}\n{dx}\ncollection date {patient['diagnosis_date'].strftime('%m/%d/%Y')}\nComment: correlate clinically.\n",
    ]
    return formats[index % len(formats)]


def write_reports(patients: list[dict[str, object]]) -> None:
    for i, patient in enumerate(patients[:24]):
        directory = [
            DATASET / "pathology/reports/2022",
            DATASET / "incoming/site_alpha/reports",
            DATASET / "archive/2019/notes",
        ][i % 3]
        name = [f"path_{patient['patient_id']}.txt", f"report-{i + 1:03d}.TXT", f"{patient['patient_id']}_final_note.txt"][i % 3]
        write_text(directory / name, pathology_text(patient, i))

    for i, patient in enumerate(patients[24:44]):
        pid = str(patient["patient_id"])
        lines = [
            "RADIOLOGY REPORT - SYNTHETIC",
            f"Patient: {pid if i % 3 else pid.lower()}",
            f"Institution: {INSTITUTION_VARIANTS[str(patient['institution_code'])][i % 4]}",
            f"Exam date: {(patient['diagnosis_date'] + timedelta(days=12)).strftime('%m/%d/%Y')}",
            ["CT CHEST WITH CONTRAST", "MRI ABDOMEN", "PET/CT", "CT CHEST WITHOUT CONTRAST"][i % 4],
            f"Findings: {8 + i} mm lesion. No acute complication.",
            f"Impression: Imaging findings compatible with known {str(patient['diagnosis']).lower()}.",
        ]
        folder = DATASET / ("radiology/reports" if i % 2 else "incoming/2024-02/scanned_docs")
        write_simple_pdf(folder / f"RAD_{pid}_{i + 1:02d}.pdf", lines)

    # Duplicate backup and an orphan report.
    duplicate = pathology_text(patients[2], 2)
    write_text(DATASET / "archive/backups/DO_NOT_USE_path_P1003_copy.txt", duplicate)
    write_simple_pdf(
        DATASET / "radiology/reports/unmatched_training_case.pdf",
        ["RADIOLOGY REPORT", "Patient: TEST-001", "Institution: DEMO HOSPITAL", "Impression: training record only."],
    )


def write_noise_and_docs(patients: list[dict[str, object]]) -> None:
    write_text(
        DATASET / "README_FIRST.txt",
        "SYNTHETIC DATA ONLY - no real patients or protected health information.\n\n"
        "Legacy exports collected from multiple systems. File names, extensions, delimiters, schemas, IDs, "
        "dates, and category values may differ. Some files are backups, tests, empty, or malformed. "
        "Inventory and validate before loading.\n",
    )
    write_text(DATASET / "archive/empty_export.csv", "")
    write_text(DATASET / "lab_exports/site_alpha/README.txt", "Slide scanner export. NA can mean not tested or unavailable.\n")
    write_text(DATASET / "tmp/~$patient_notes.csv", "temporary office lock file\n")
    write_text(DATASET / "test_data/sample_patients.csv", "patient_id,institution\nTEST001,Demo Hospital\n")
    write_text(DATASET / "clinical/registry/rejected_rows.log", "line 51: invalid date\nline 52: unrecognized institution\n")
    write_text(DATASET / "incoming/site_alpha/broken_upload.csv", 'patient_id,comment\nP1010,"unterminated quote\n')
    write_text(DATASET / "archive/2019/system_dump/encoding_note.txt", "Legacy system reportedly used Windows-1252; verify bytes before assuming.\n")
    payload = {
        "exported_at": "2025-01-10T03:04:05Z",
        "source": "radiology scheduling bridge",
        "records": [
            {"patient": p["patient_id"], "exam": "CT", "performed": p["diagnosis_date"].isoformat(), "site": p["institution_code"]}
            for p in patients[::8]
        ],
    }
    write_text(DATASET / "radiology/dropbox/exam_manifest.json", json.dumps(payload, indent=2) + "\n")


def write_interviewer_materials(patients: list[dict[str, object]], slides: list[dict[str, object]]) -> None:
    counts = Counter(str(p["institution"]) for p in patients)
    lung = [p for p in patients if p["diagnosis"] == "Lung adenocarcinoma"]
    lung_ages = [age_on(p["dob"], p["diagnosis_date"]) for p in lung]
    extension_counts = Counter(path.suffix.lower() or "[no extension]" for path in DATASET.rglob("*") if path.is_file())
    file_count = sum(1 for path in DATASET.rglob("*") if path.is_file())
    guide = [
        "# Interviewer answer key",
        "",
        "Do not include this directory in the candidate archive. All data are deterministic and synthetic.",
        "",
        "## Core ground truth",
        "",
        f"- Canonical patients: **{len(patients)}** (exclude test/orphan/corrupt rows and deduplicate).",
    ]
    guide.extend(f"- {institution}: **{counts[institution]} patients**." for _, institution in INSTITUTIONS)
    guide.extend([
        f"- Lung adenocarcinoma patients: **{len(lung)}**.",
        f"- Lung cancer age range at diagnosis: **{min(lung_ages)}–{max(lung_ages)} years**, inclusive.",
        f"- Canonical slides represented by generator: **{len(slides)}**. Source exports overlap; raw row totals must not be summed.",
        "",
        "## Molecular-information question",
        "",
        "Structured molecular columns appear directly in:",
        "",
        "1. `lab_exports/site_alpha/slides_batch_A.csv` (`molecular_assay`, `biomarker_result`)",
        "2. `archive/vendor_b/slide_inventory.csv` (`gene_panel`, `molecular_status`)",
        "",
        "`omics/links/specimen_molecular.tsv` also has molecular results joinable by specimen, but it is a molecular-result table, not a slide inventory. "
        "`microscopy_export.csv` only contains free-text 'molecular testing pending' comments; that should not count as structured molecular results.",
        "",
        "## Intended traps",
        "",
        "- Pipe- and semicolon-delimited `.csv` files; comma-delimited `.tsv` addendum.",
        "- Patient IDs differ in case; institution and diagnosis labels use names, abbreviations, synonyms, and ICD-like codes.",
        "- Dates use ISO, US, day-first, compact, and abbreviated-month formats.",
        "- Exact duplicates, overlapping exports, an invalid patient row, test patient, orphan report, backup report, and empty file.",
        "- `slide_matrix.csv` is transposed: slides are columns and attributes are rows.",
        "- Reports vary in structure and case; PDFs contain extractable text.",
        "- `NA` in vendor molecular fields is ambiguous and should not be interpreted as a negative result.",
        "",
        "## Inventory at generation time",
        "",
        f"- Candidate files: **{file_count}**",
        f"- Extensions: `{dict(sorted(extension_counts.items()))}`",
        "",
        "## Useful follow-up prompts",
        "",
        "1. Show source-to-canonical field mappings and explain uncertain mappings.",
        "2. Report discovered, parsed, rejected, duplicate, and loaded row counts.",
        "3. Find patients whose reports mention a diagnosis inconsistent with the registry.",
        "4. Explain how the approach changes for millions of files or scanned-image PDFs.",
        "5. Demonstrate one validation that could catch a plausible but wrong answer.",
        "",
    ])
    write_text(INTERVIEWER / "ANSWER_KEY.md", "\n".join(guide))
    write_rows(
        INTERVIEWER / "canonical_patients.csv",
        ["patient_id", "date_of_birth", "sex", "institution", "diagnosis", "diagnosis_date", "age_at_diagnosis"],
        [[p["patient_id"], p["dob"].isoformat(), p["sex"], p["institution"], p["diagnosis"],
          p["diagnosis_date"].isoformat(), age_on(p["dob"], p["diagnosis_date"])] for p in patients],
    )


def main() -> None:
    if DATASET.exists() or INTERVIEWER.exists():
        raise SystemExit("Refusing to overwrite existing candidate_dataset or interviewer_materials")
    patients = make_patients()
    slides = make_slides(patients)
    write_patient_sources(patients)
    write_registry(patients)
    write_slide_sources(slides)
    write_reports(patients)
    write_noise_and_docs(patients)
    write_interviewer_materials(patients, slides)
    print(f"Generated {sum(1 for p in DATASET.rglob('*') if p.is_file())} candidate files")
    print(f"Generated {len(patients)} canonical patients and {len(slides)} canonical slides")


if __name__ == "__main__":
    main()
