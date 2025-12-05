from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

pdf_path = "sample_contract_2.pdf"
styles = getSampleStyleSheet()
doc = SimpleDocTemplate(pdf_path)

story = [
    Paragraph("CAR LOAN AGREEMENT - SAMPLE 2", styles["Title"]),
    Paragraph("Borrower: Ravi Kumar", styles["Normal"]),
    Paragraph("Lender: ABC Auto Finance Pvt. Ltd.", styles["Normal"]),
    Paragraph("Loan Amount: 725000 INR", styles["Normal"]),
    Paragraph("Interest Rate: 18.75% per annum", styles["Normal"]),
    Paragraph("Tenure: 48 months", styles["Normal"]),
    Paragraph("Processing Fee: 3000 INR", styles["Normal"]),
    Paragraph("Additional Service Charges apply as per company policy.", styles["Normal"]),
    Paragraph("Late Payment Fee: 750 INR per day", styles["Normal"]),
    Paragraph("Prepayment conditions: Early repayment may attract additional charges determined by the lender.", styles["Normal"]),
    Paragraph("The borrower agrees to repay the loan amount with interest over the specified loan tenure.", styles["Normal"]),
]

doc.build(story)

print("sample_contract_2.pdf created successfully!")
