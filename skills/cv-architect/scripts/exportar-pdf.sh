#!/usr/bin/env bash
set -euo pipefail

SKIP_ATS_CHECK=0
KEYWORDS=""
POSITIONAL=()

while [ "$#" -gt 0 ]; do
  case "$1" in
    --skip-ats-check)
      SKIP_ATS_CHECK=1
      shift
      ;;
    --keywords)
      if [ "$#" -lt 2 ]; then
        echo "Error: --keywords requiere una lista separada por comas." >&2
        exit 1
      fi
      KEYWORDS="$2"
      shift 2
      ;;
    --keywords=*)
      KEYWORDS="${1#*=}"
      shift
      ;;
    *)
      POSITIONAL+=("$1")
      shift
      ;;
  esac
done

if [ "${#POSITIONAL[@]}" -lt 1 ] || [ "${#POSITIONAL[@]}" -gt 2 ]; then
  echo "Uso: $0 <entrada.html> [salida.pdf] [--skip-ats-check] [--keywords \"kw1,kw2\"]" >&2
  exit 1
fi

INPUT_HTML="${POSITIONAL[0]}"
if [ ! -f "$INPUT_HTML" ]; then
  echo "Error: no se encontró el archivo HTML de entrada: $INPUT_HTML" >&2
  exit 1
fi

INPUT_DIR="$(cd "$(dirname "$INPUT_HTML")" && pwd)"
INPUT_BASE="$(basename "$INPUT_HTML")"
RESOLVED_HTML="${INPUT_DIR}/${INPUT_BASE}"

if [ "${#POSITIONAL[@]}" -eq 2 ] && [ -n "${POSITIONAL[1]:-}" ]; then
  OUT_ARG="${POSITIONAL[1]}"
  OUT_DIR_RAW="$(dirname "$OUT_ARG")"
  OUT_BASE="$(basename "$OUT_ARG")"
  mkdir -p "$OUT_DIR_RAW"
  OUT_DIR="$(cd "$OUT_DIR_RAW" && pwd)"
  OUTPUT_PDF="${OUT_DIR}/${OUT_BASE}"
else
  OUTPUT_PDF="${RESOLVED_HTML%.*}.pdf"
fi

BROWSER=""
CANDIDATES=(
  "google-chrome"
  "google-chrome-stable"
  "chromium"
  "chromium-browser"
  "microsoft-edge"
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
  "/Applications/Chromium.app/Contents/MacOS/Chromium"
)

for candidate in "${CANDIDATES[@]}"; do
  if [ -x "$candidate" ]; then
    BROWSER="$candidate"
    break
  elif command -v "$candidate" >/dev/null 2>&1; then
    BROWSER="$(command -v "$candidate")"
    break
  fi
done

if [ -z "$BROWSER" ]; then
  echo "Error: no se encontró Google Chrome, Chromium ni Microsoft Edge para exportar el PDF." >&2
  exit 1
fi

ENCODED_PATH="${RESOLVED_HTML// /%20}"
FILE_URI="file://${ENCODED_PATH}"

"$BROWSER" \
  --headless=new \
  --disable-gpu \
  --no-sandbox \
  --no-pdf-header-footer \
  "--print-to-pdf=${OUTPUT_PDF}" \
  "$FILE_URI"

if [ ! -s "$OUTPUT_PDF" ]; then
  echo "Error: el PDF no se generó o está vacío: $OUTPUT_PDF" >&2
  exit 1
fi

BYTES="$(wc -c < "$OUTPUT_PDF" | tr -d ' ')"
echo "PDF generado correctamente: $OUTPUT_PDF ($BYTES bytes)"

if [ "$SKIP_ATS_CHECK" -eq 0 ]; then
  SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
  VALIDATOR="${SCRIPT_DIR}/validar-ats.py"
  if [ -f "$VALIDATOR" ]; then
    if command -v python3 >/dev/null 2>&1; then
      echo "Ejecutando validación ATS..."
      if [ -n "$KEYWORDS" ]; then
        python3 "$VALIDATOR" "$OUTPUT_PDF" --keywords "$KEYWORDS"
      else
        python3 "$VALIDATOR" "$OUTPUT_PDF"
      fi
    else
      echo "Aviso: python3 no está disponible; se omite la validación ATS automática." >&2
    fi
  fi
fi
