"""
Extract each page of a PDF deck to a high-resolution PNG.
Usage:  python pdf_to_pngs.py <pdf_path> <output_dir>
"""
import sys
from pathlib import Path

def main():
    if len(sys.argv) != 3:
        print("usage: python pdf_to_pngs.py <pdf_path> <output_dir>", file=sys.stderr)
        sys.exit(2)
    pdf = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(exist_ok=True, parents=True)

    import pypdfium2 as p
    doc = p.PdfDocument(str(pdf))
    print(f"pages: {len(doc)}")
    for i, page in enumerate(doc, start=1):
        out = out_dir / f"slide_{i:02d}.png"
        if out.exists():
            continue
        bitmap = page.render(scale=3.0)
        bitmap.to_pil().save(out)
        print(f"  {out.name}")

if __name__ == "__main__":
    main()
