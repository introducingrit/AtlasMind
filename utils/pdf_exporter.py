from datetime import timedelta

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_itinerary_pdf(
    itinerary,
    budget,
    travelers
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=45,
        bottomMargin=45,
        title=f"AtlasMind - {itinerary.destination}"
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="AtlasTitle",
            fontSize=30,
            leading=36,
            textColor=colors.HexColor("#10382C"),
            spaceAfter=12
        )
    )

    styles.add(
        ParagraphStyle(
            name="AtlasHeading",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#234C3C"),
            spaceBefore=16,
            spaceAfter=10
        )
    )

    story = []

    def paragraph(value, style="BodyText"):

        return Paragraph(
            escape(str(value)),
            styles[style]
        )

    story.append(
        paragraph("AtlasMind", "AtlasTitle")
    )

    story.append(
        paragraph("Explore smarter. Travel further.")
    )

    story.append(Spacer(1, 18))

    story.append(
        paragraph(
            itinerary.destination,
            "Heading1"
        )
    )

    story.append(
        paragraph(itinerary.summary)
    )

    story.append(Spacer(1, 15))

    total = itinerary.total_estimated_cost

    summary = [
        ["Trip duration", f"{itinerary.duration} days"],
        ["Travelers", str(travelers)],
        ["Total budget", f"INR {budget:,}"],
        ["Estimated expenses", f"INR {total:,}"],
        ["Remaining budget", f"INR {budget - total:,}"]
    ]

    if itinerary.origin:
        summary.insert(0, ["Departure city", paragraph(itinerary.origin)])
    if itinerary.start_date:
        summary.insert(1, ["Travel dates", f"{itinerary.start_date:%d %b %Y} - {itinerary.end_date:%d %b %Y}"])
    if itinerary.transport_estimate:
        fare = itinerary.transport_estimate
        summary.extend([
            ["Outbound fare (all travelers)", f"INR {fare.outbound_fare:,}"],
            ["Return fare (all travelers)", f"INR {fare.return_fare:,}"],
            ["Round-trip fare (included)", f"INR {fare.total:,}"],
        ])
    summary_table = Table(
        summary,
        colWidths=[210, 240]
    )

    summary_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#F0E6D5")
            ),
            (
                "ROWBACKGROUNDS",
                (1, 0),
                (1, -1),
                [
                    colors.white,
                    colors.HexColor("#FBF9F4")
                ]
            ),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey)
        ])
    )

    story.append(summary_table)
    if itinerary.transport_estimate:
        story.append(paragraph(f"Estimated transport mode: {fare.mode}. {fare.notes}"))
        story.append(paragraph("Fares are AI estimates, not live ticket quotations."))

    story.append(
        paragraph("Daily Itinerary", "AtlasHeading")
    )

    for day in itinerary.days:

        story.append(
            paragraph(
                f"Day {day.day}" + (
                    f" ({itinerary.start_date + timedelta(days=day.day - 1):%d %b %Y})"
                    if itinerary.start_date else ""
                ) + f" - {day.title}",
                "Heading2"
            )
        )

        rows = [
            ["Time", "Activity", "Cost (INR)"]
        ]

        for activity in day.activities:

            details = (
                f"<b>{escape(str(activity.name))}</b><br/>"
                f"{escape(str(activity.location))}<br/>"
                f"{escape(str(activity.description))}"
            )

            rows.append([
                paragraph(activity.time),
                Paragraph(details, styles["BodyText"]),
                paragraph(f"{activity.estimated_cost:,}")
            ])

        table = Table(
            rows,
            colWidths=[65, 305, 80],
            repeatRows=1,
            splitInRow=1
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#234C3C")
                ),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#F2F0E9")]
                ),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.lightgrey)
            ])
        )

        story.append(table)

        story.append(
            paragraph(
                f"Daily estimated cost: INR {day.total_cost:,}"
            )
        )

        story.append(Spacer(1, 12))

    story.append(
        paragraph("Additional Expenses", "AtlasHeading")
    )

    story.append(
        paragraph(
            f"Accommodation: INR {itinerary.accommodation_cost:,}"
        )
    )

    story.append(
        paragraph(
            f"Miscellaneous: INR {itinerary.miscellaneous_cost:,}"
        )
    )

    sections = [
        ("Local Food Experiences", itinerary.local_food),
        ("Smart Travel Tips", itinerary.travel_tips),
        ("Budget Exclusions", itinerary.budget_exclusions)
    ]

    for heading, items in sections:

        story.append(
            paragraph(heading, "AtlasHeading")
        )

        for item in items:

            story.append(
                paragraph(f"- {item}")
            )

            story.append(Spacer(1, 4))

    story.append(Spacer(1, 20))

    story.append(
        paragraph(
            "Disclaimer: This itinerary contains AI-generated "
            "recommendations and estimated expenses. Verify "
            "prices, opening hours, availability and travel "
            "requirements before booking."
        )
    )

    def footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 9)

        canvas.setFillColor(
            colors.HexColor("#635D53")
        )

        canvas.drawString(
            36,
            25,
            "AtlasMind | Intelligent Travel Planner"
        )

        canvas.drawRightString(
            A4[0] - 36,
            25,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes
