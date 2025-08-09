import os
from typing import Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch


def generate_itinerary_pdf(itinerary: Dict[str, Any], filename: str = "itinerary.pdf") -> str:
    out_dir = os.path.join(os.getcwd(), "server", "exports")
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, filename)

    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter

    y = height - 1 * inch
    c.setFont("Helvetica-Bold", 16)
    c.drawString(1 * inch, y, "Trip Itinerary")
    y -= 0.4 * inch
    c.setFont("Helvetica", 10)

    for day in itinerary.get("days", []):
        date = day.get("date", "")
        summary = day.get("summary", "")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1 * inch, y, f"Date: {date}")
        y -= 0.25 * inch
        if summary:
            c.setFont("Helvetica", 10)
            c.drawString(1 * inch, y, f"Summary: {summary}")
            y -= 0.2 * inch

        for slot in ("morning", "afternoon", "evening"):
            activity = day.get(slot)
            if not activity:
                continue
            title = activity.get("title", "")
            loc = activity.get("locationName", "")
            tips = activity.get("tips", "")
            cost = activity.get("costEstimate", "")

            c.setFont("Helvetica-Bold", 11)
            c.drawString(1 * inch, y, f"{slot.capitalize()}: {title}")
            y -= 0.18 * inch
            c.setFont("Helvetica", 10)
            if loc:
                c.drawString(1.2 * inch, y, f"Location: {loc}")
                y -= 0.16 * inch
            if cost:
                c.drawString(1.2 * inch, y, f"Cost: {cost}")
                y -= 0.16 * inch
            if tips:
                c.drawString(1.2 * inch, y, f"Tips: {tips[:100]}" )
                y -= 0.2 * inch

            if y < 1 * inch:
                c.showPage()
                y = height - 1 * inch

        dishes = (day.get("food", {}) or {}).get("mustTryDishes", [])
        if dishes:
            c.setFont("Helvetica-Oblique", 10)
            c.drawString(1 * inch, y, "Must-Try Dishes:")
            y -= 0.16 * inch
            for d in dishes:
                c.drawString(1.2 * inch, y, f"- {d.get('name','')}: {d.get('description','')[:80]}")
                y -= 0.16 * inch
                if y < 1 * inch:
                    c.showPage()
                    y = height - 1 * inch

        y -= 0.1 * inch
        if y < 1 * inch:
            c.showPage()
            y = height - 1 * inch

    c.save()
    return pdf_path 