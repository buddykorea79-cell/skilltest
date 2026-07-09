#!/usr/bin/env python3
"""PDF를 Markdown 초안으로 변환하는 스크립트.

사용법:
    python3 convert.py <input.pdf> [output.md]

output.md를 생략하면 input과 같은 위치에 같은 이름의 .md 파일을 만든다.
변환 후 페이지 수와 출력 경로를 stdout으로 알려준다.
이 출력물은 '초안'이다 — 표, 문단 병합, 제목 레벨 등은 LLM 검수 단계에서 교정한다.
"""
import subprocess
import sys
from pathlib import Path

try:
    import pymupdf4llm
    import pymupdf
except ImportError:
    print("pymupdf4llm이 없어 설치합니다...", file=sys.stderr)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "pymupdf4llm"])
    import pymupdf4llm
    import pymupdf


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 1

    pdf_path = Path(sys.argv[1]).resolve()
    if not pdf_path.is_file():
        print(f"오류: 파일을 찾을 수 없습니다: {pdf_path}", file=sys.stderr)
        return 1

    out_path = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else pdf_path.with_suffix(".md")

    doc = pymupdf.open(pdf_path)
    page_count = doc.page_count
    doc.close()

    # 페이지 경계를 마커로 남겨 LLM이 원본 PDF와 페이지 단위로 대조할 수 있게 한다.
    chunks = pymupdf4llm.to_markdown(str(pdf_path), page_chunks=True)
    parts = []
    for chunk in chunks:
        page_no = chunk["metadata"]["page_number"]
        parts.append(f"<!-- page {page_no} -->\n\n{chunk['text'].strip()}\n")
    out_path.write_text("\n".join(parts), encoding="utf-8")

    print(f"변환 완료: {pdf_path.name} ({page_count}페이지) -> {out_path}")
    print("주의: 이 파일은 초안입니다. 원본 PDF와 대조하는 LLM 검수 단계를 거치세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
