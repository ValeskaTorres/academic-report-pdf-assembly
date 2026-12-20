#!/usr/bin/env bash
# Gera os exemplos fictícios, monta os PDFs e confere o resultado.
set -euo pipefail
python src/make_samples.py
python src/assemble.py --config annexes.yaml --out-dir output
python src/check.py output/relatorio_completo.pdf output/relatorio_leve.pdf
