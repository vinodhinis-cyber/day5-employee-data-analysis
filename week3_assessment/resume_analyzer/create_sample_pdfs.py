from pathlib import Path

import fitz

RESUME_DIR = Path(__file__).parent / "resumes"

# Create three normal PDFs from the text resumes.
for number in range(1, 4):
    text_file = RESUME_DIR / f"resume_0{number}.txt"
    pdf_file = RESUME_DIR / f"resume_0{number + 4}.pdf"

    resume_text = text_file.read_text(encoding="utf-8")

    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(
        fitz.Rect(50, 50, 550, 780),
        resume_text,
        fontsize=11,
    )
    doc.save(pdf_file)
    doc.close()

    print(f"Created: {pdf_file.name}")

# Create an image-only PDF to simulate a scanned resume.
source_file = RESUME_DIR / "resume_04.txt"
resume_text = source_file.read_text(encoding="utf-8")

original = fitz.open()
page = original.new_page()
page.insert_textbox(
    fitz.Rect(50, 50, 550, 780),
    resume_text,
    fontsize=11,
)

# Convert the page into an image.
image = page.get_pixmap(dpi=150)
image_bytes = image.tobytes("png")
original.close()

# Insert the image into a new PDF without selectable text.
scanned = fitz.open()
scanned_page = scanned.new_page()
scanned_page.insert_image(scanned_page.rect, stream=image_bytes)

scanned.save(RESUME_DIR / "resume_scanned.pdf")
scanned.close()

print("Created: resume_scanned.pdf")
print("PDF creation completed.")
