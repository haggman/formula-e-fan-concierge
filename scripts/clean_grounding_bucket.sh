#!/usr/bin/env bash
# clean_grounding_bucket.sh — tidy the CX grounding bucket so the
# "Driver & Team Profiles" data store ingests cleanly (no import warnings).
#
# The profiles/ folder carries build artifacts the AI Applications importer can't
# use and warns about:
#   • per-profile .md docs   — duplicates of the .txt the store actually ingests
#   • .parquet / .jsonl      — structured tables, not ingestible as documents
# This script DELETES the duplicate .md files and MOVES the .parquet/.jsonl out of
# the ingested path into a sibling _build_artifacts/ folder, leaving profiles/ with
# just the drivers/*.txt and teams/*.txt the data store wants.
#
# SAFE BY DEFAULT: it only prints what it WOULD do. Add --apply to make changes.
#
# Why this is safe: nothing reads these at runtime. build_profiles.ipynb WRITES
# them (a re-run would regenerate them), and bq_setup.py reads *different* parquet
# under formula-e/berlin_2024/. If you re-run build_profiles.ipynb later, just run
# this again afterward.
#
# Usage (run in the project that owns the bucket, e.g. Cloud Shell):
#   bash clean_grounding_bucket.sh                          # dry run (preview)
#   bash clean_grounding_bucket.sh --apply                  # do it
#   BUCKET=gs://you/formula-e/grounding bash clean_grounding_bucket.sh --apply

set -euo pipefail

BUCKET="${BUCKET:-gs://class-demo/formula-e/grounding}"
PROFILES="${BUCKET}/profiles"
ARTIFACTS="${BUCKET}/_build_artifacts"
APPLY=0
[[ "${1:-}" == "--apply" ]] && APPLY=1

echo "=================================================================="
echo "Profiles (ingested) : ${PROFILES}"
echo "Artifacts (parked)  : ${ARTIFACTS}"
echo "Mode                : $([[ ${APPLY} == 1 ]] && echo 'APPLY' || echo 'DRY RUN — add --apply to execute')"
echo "=================================================================="

# --- 1. Duplicate .md profiles -> delete ---
echo ">>> .md duplicates under profiles/ (delete):"
md_list="$(gcloud storage ls -r "${PROFILES}/" 2>/dev/null | grep -E '\.md$' || true)"
if [[ -z "${md_list}" ]]; then
    echo "    (none)"
else
    while IFS= read -r f; do
        [[ -z "${f}" ]] && continue
        echo "    delete  ${f}"
        if [[ ${APPLY} == 1 ]]; then gcloud storage rm "${f}"; fi
    done <<< "${md_list}"
fi

# --- 2. .parquet / .jsonl -> move out of the ingested path ---
echo ">>> structured artifacts under profiles/ (move to _build_artifacts/):"
art_list="$(gcloud storage ls "${PROFILES}/*.parquet" "${PROFILES}/*.jsonl" 2>/dev/null || true)"
if [[ -z "${art_list}" ]]; then
    echo "    (none)"
else
    while IFS= read -r f; do
        [[ -z "${f}" ]] && continue
        echo "    move    ${f}  ->  ${ARTIFACTS}/$(basename "${f}")"
        if [[ ${APPLY} == 1 ]]; then gcloud storage mv "${f}" "${ARTIFACTS}/$(basename "${f}")"; fi
    done <<< "${art_list}"
fi

echo "=================================================================="
if [[ ${APPLY} == 1 ]]; then
    echo "Done. profiles/ should now hold only drivers/*.txt and teams/*.txt."
    echo "If the 'Driver and Team Profiles' data store already imported the old"
    echo "files, re-import it (or delete + recreate) so they leave the index."
else
    echo "Dry run only — re-run with --apply to make these changes."
fi
