"""Build and validate the cleaned financial aid knowledge base."""

from datetime import date
from pathlib import Path
import sqlite3

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

KNOWLEDGE_BASE_DIR = (
    PROJECT_ROOT / "01_Datasets" / "KnowledgeBase"
)

METADATA_FILE = (
    KNOWLEDGE_BASE_DIR / "knowledge_base_metadata.csv"
)

IMPORT_FILE = (
    PROJECT_ROOT
    / "02_Database"
    / "Imports"
    / "documents_for_mysql_import.csv"
)

DATABASE_PATH = PROJECT_ROOT / "financial_aid_ai.db"


DOCUMENTS = [
    {
        "Document_ID": "DOC-001",
        "Title": "FAFSA Application Overview",
        "Category_ID": 1,
        "Category_Folder": "FAFSA",
        "Source": "Federal Student Aid",
        "URL": "https://studentaid.gov/h/apply-for-aid/fafsa",
        "Content": (
            "The Free Application for Federal Student Aid, commonly called the FAFSA, "
            "is the application students complete to be considered for federal grants, "
            "work-study, and federal student loans. Students generally complete a FAFSA "
            "for each academic year in which they want financial aid. The form collects "
            "information about the student and, when required, contributors such as a "
            "parent or spouse. Each required contributor must provide the requested "
            "information, consent, approval, and signature. After submission, the student "
            "receives a FAFSA Submission Summary containing the submitted information, "
            "estimated federal aid eligibility information, and instructions for reviewing "
            "or correcting the application. Submitting a FAFSA does not by itself guarantee "
            "an award. The schools listed on the application receive the FAFSA information "
            "and use it with their own eligibility and packaging procedures to determine "
            "the student's financial aid offer. Students should monitor communications "
            "from their schools and promptly complete any additional requirements."
        ),
    },
    {
        "Document_ID": "DOC-002",
        "Title": "Verification Guidance",
        "Category_ID": 2,
        "Category_Folder": "Verification",
        "Source": "Federal Student Aid Handbook",
        "URL": (
            "https://fsapartners.ed.gov/knowledge-center/fsa-handbook/"
            "2026-2027/application-and-verification-guide/"
            "ch4-verification-updates-and-corrections"
        ),
        "Content": (
            "Verification is the process a financial aid office uses to confirm selected "
            "information reported on a student's FAFSA. A student may be selected by the "
            "federal processing system or by the school. Selection does not necessarily "
            "mean the student made an error. The school may request documents related to "
            "income, household information, identity, or other FAFSA data. Students should "
            "submit only the documents requested by their school and should follow the "
            "school's submission instructions. If the documentation does not match the "
            "FAFSA, corrections may be required before eligibility can be finalized. "
            "Incomplete, unsigned, illegible, or conflicting documents can delay review. "
            "Schools must also resolve conflicting information that could affect federal "
            "student aid eligibility, even when a student was not originally selected for "
            "verification. Financial aid generally cannot be finalized until all required "
            "verification items and corrections have been completed."
        ),
    },
    {
        "Document_ID": "DOC-003",
        "Title": "Satisfactory Academic Progress Overview",
        "Category_ID": 3,
        "Category_Folder": "SAP",
        "Source": "Federal Student Aid",
        "URL": (
            "https://studentaid.gov/understand-aid/"
            "eligibility/staying-eligible"
        ),
        "Content": (
            "Students must make satisfactory academic progress, commonly called SAP, to "
            "remain eligible for federal student aid. Each institution establishes a "
            "written SAP policy that measures academic performance using qualitative and "
            "quantitative standards. The qualitative measure commonly evaluates grade "
            "point average, while the quantitative measure evaluates the percentage of "
            "attempted coursework successfully completed. Schools must also evaluate "
            "whether the student can finish the program within the maximum allowed time "
            "frame. Withdrawals, failures, incompletes, repeated courses, and transfer "
            "credits may affect SAP depending on the institution's policy. A student who "
            "does not meet SAP may receive a warning, lose eligibility, or be allowed to "
            "submit an appeal when the school's policy permits it. An approved appeal may "
            "result in probation or an academic plan. Because detailed standards differ "
            "by institution, students must review their school's published SAP policy and "
            "meet any appeal deadlines."
        ),
    },
    {
        "Document_ID": "DOC-004",
        "Title": "Federal Direct Loan Overview",
        "Category_ID": 4,
        "Category_Folder": "Direct_Loans",
        "Source": "Federal Student Aid",
        "URL": "https://studentaid.gov/understand-aid/types/loans",
        "Content": (
            "Federal Direct Loans are borrowed funds that must generally be repaid with "
            "interest. Direct Subsidized Loans are available to eligible undergraduate "
            "students with financial need, while Direct Unsubsidized Loans may be available "
            "to eligible undergraduate and graduate students without a financial-need "
            "requirement. Interest treatment differs between subsidized and unsubsidized "
            "loans. Direct PLUS Loans may be available to eligible graduate students and "
            "parents of dependent undergraduate students, subject to applicable program "
            "requirements. A student must normally complete the FAFSA, meet federal and "
            "institutional eligibility requirements, accept the offered loan, complete "
            "entrance counseling when required, and sign a Master Promissory Note. Annual "
            "and aggregate borrowing limits apply. Loan funds are normally sent to the "
            "school and credited toward eligible institutional charges before any remaining "
            "credit balance is issued. Borrowers should review interest, fees, repayment "
            "responsibilities, and the amount they actually need before accepting a loan."
        ),
    },
    {
        "Document_ID": "DOC-005",
        "Title": "Federal Pell Grant Overview",
        "Category_ID": 5,
        "Category_Folder": "Pell_Grant",
        "Source": "Federal Student Aid",
        "URL": "https://studentaid.gov/understand-aid/types/grants/pell",
        "Content": (
            "The Federal Pell Grant is a federal grant program primarily available to "
            "eligible undergraduate students with significant financial need who have not "
            "earned a bachelor's, graduate, or professional degree, subject to limited "
            "exceptions. Pell Grant funds generally do not have to be repaid unless an "
            "event occurs that creates a repayment obligation, such as certain enrollment "
            "changes or the loss of eligibility. Eligibility begins with completion of the "
            "FAFSA and is determined using federal requirements and information provided "
            "on the application. The amount a student may receive can depend on federal "
            "eligibility calculations, enrollment intensity, cost of attendance, the length "
            "of the academic year, and the student's remaining lifetime eligibility. The "
            "school calculates the student's actual award and applies eligible funds to the "
            "student account according to its disbursement schedule. Students should notify "
            "the financial aid office when enrollment changes because adding, dropping, or "
            "withdrawing from courses may affect the final award."
        ),
    },
    {
        "Document_ID": "DOC-006",
        "Title": "Scholarship Overview",
        "Category_ID": 6,
        "Category_Folder": "Scholarships",
        "Source": "Federal Student Aid",
        "URL": (
            "https://studentaid.gov/understand-aid/"
            "types/scholarships"
        ),
        "Content": (
            "Scholarships are financial awards that generally do not have to be repaid. "
            "They may be offered by colleges, employers, nonprofit organizations, community "
            "groups, foundations, professional associations, and other private organizations. "
            "Scholarship eligibility may be based on academic achievement, talent, field of "
            "study, financial need, community involvement, personal background, or other "
            "criteria established by the donor. Applications may require essays, transcripts, "
            "recommendations, or other supporting materials, and each scholarship may have "
            "its own deadline and renewal rules. Students should use trustworthy search "
            "resources and should be cautious of organizations that guarantee awards or "
            "require unnecessary fees. External scholarships should be reported to the "
            "financial aid office because schools may be required to include them when "
            "reviewing the student's overall aid package. Processing time may depend on "
            "when the school receives the scholarship payment and any donor instructions."
        ),
    },
    {
        "Document_ID": "DOC-007",
        "Title": "Financial Aid Disbursement Overview",
        "Category_ID": 7,
        "Category_Folder": "Disbursement",
        "Source": "Federal Student Aid Handbook",
        "URL": (
            "https://fsapartners.ed.gov/knowledge-center/"
            "fsa-handbook/2024-2025/vol4/"
            "ch2-disbursing-fsa-funds"
        ),
        "Content": (
            "A financial aid disbursement occurs when eligible aid funds are credited to "
            "the student's institutional account or paid directly to the student or parent. "
            "Schools commonly apply grants and loan funds first to allowable charges such "
            "as current tuition and fees and, when applicable, school-provided housing, "
            "food, books, or supplies. Disbursement timing depends on the school's academic "
            "calendar, payment periods, enrollment confirmation, completion of financial "
            "aid requirements, and the rules for each aid program. An offered or accepted "
            "award is not the same as a completed disbursement. Funds may be delayed when "
            "documents are missing, enrollment has changed, attendance has not been "
            "confirmed, loan requirements are incomplete, or eligibility has not been "
            "finalized. Students should review their school's disbursement calendar and "
            "account activity. When eligible aid exceeds allowable charges, the remaining "
            "amount may create a credit balance that is later issued to the student or "
            "parent."
        ),
    },
    {
        "Document_ID": "DOC-008",
        "Title": "Financial Aid Refund and Credit Balance Overview",
        "Category_ID": 8,
        "Category_Folder": "Refunds",
        "Source": "Federal Student Aid Handbook",
        "URL": (
            "https://fsapartners.ed.gov/knowledge-center/"
            "fsa-handbook/2024-2025/vol4/"
            "ch2-disbursing-fsa-funds"
        ),
        "Content": (
            "A financial aid refund commonly refers to a payment issued after eligible "
            "financial aid has been disbursed and the student's account has a remaining "
            "credit balance. A federal Title IV credit balance generally occurs when the "
            "federal student aid credited to the account exceeds the allowable charges on "
            "that account. The school may issue the balance through electronic transfer, "
            "check, or another permitted method. A refund is not additional financial aid "
            "and is not guaranteed merely because aid appears on an award offer. The amount "
            "can change when enrollment, attendance, eligibility, institutional charges, "
            "or the financial aid package changes. Federal rules establish time frames for "
            "paying qualifying Title IV credit balances, but the date a student receives "
            "funds also depends on when the school completes disbursement and its delivery "
            "process. Students should distinguish between an award, a disbursement, an "
            "account credit balance, and the final refund payment."
        ),
    },
]


def normalize_text(text: str) -> str:
    """Remove unnecessary whitespace from cleaned document content."""
    return " ".join(str(text).split())


def main() -> None:
    today = date.today().isoformat()
    rows = []

    print("Creating cleaned knowledge-base documents...")

    for document in DOCUMENTS:
        folder = KNOWLEDGE_BASE_DIR / document["Category_Folder"]
        folder.mkdir(parents=True, exist_ok=True)

        content = normalize_text(document["Content"])

        text_file = folder / f"{document['Document_ID']}.txt"
        text_file.write_text(content, encoding="utf-8")

        rows.append(
            {
                "Document_ID": document["Document_ID"],
                "Title": document["Title"],
                "Category_ID": document["Category_ID"],
                "Source": document["Source"],
                "URL": document["URL"],
                "Content": content,
                "Date_Added": today,
            }
        )

        print(
            f"Created {text_file} "
            f"({len(content.split())} words)"
        )

    metadata = pd.DataFrame(rows)

    metadata.to_csv(METADATA_FILE, index=False)
    metadata.to_csv(IMPORT_FILE, index=False)

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON;")
        cursor = connection.cursor()

        cursor.executemany(
            """
            INSERT INTO documents (
                document_id,
                title,
                category_id,
                source,
                url,
                content,
                date_added
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(document_id) DO UPDATE SET
                title = excluded.title,
                category_id = excluded.category_id,
                source = excluded.source,
                url = excluded.url,
                content = excluded.content,
                date_added = excluded.date_added
            """,
            metadata[
                [
                    "Document_ID",
                    "Title",
                    "Category_ID",
                    "Source",
                    "URL",
                    "Content",
                    "Date_Added",
                ]
            ].itertuples(index=False, name=None),
        )

        connection.commit()

        document_count = cursor.execute(
            "SELECT COUNT(*) FROM documents"
        ).fetchone()[0]

        placeholder_count = cursor.execute(
            """
            SELECT COUNT(*)
            FROM documents
            WHERE LOWER(content) LIKE '%placeholder%'
            """
        ).fetchone()[0]

        category_count = cursor.execute(
            """
            SELECT COUNT(DISTINCT category_id)
            FROM documents
            """
        ).fetchone()[0]

        empty_count = cursor.execute(
            """
            SELECT COUNT(*)
            FROM documents
            WHERE content IS NULL OR TRIM(content) = ''
            """
        ).fetchone()[0]

    finally:
        connection.close()

    print("\n" + "=" * 60)
    print("KNOWLEDGE BASE VALIDATION")
    print("=" * 60)
    print(f"Documents created: {document_count}")
    print(f"Categories covered: {category_count}")
    print(f"Placeholder documents remaining: {placeholder_count}")
    print(f"Empty documents: {empty_count}")
    print(f"Metadata rows: {len(metadata)}")

    # Validation checks
    
    if document_count != len(metadata):
        raise RuntimeError(
            "Knowledge base validation failed: document count mismatch."
        )

    if empty_count > 0:
        raise RuntimeError(
            "Knowledge base validation failed: empty documents detected."
        )

    if placeholder_count > 0:
        raise RuntimeError(
            "Knowledge base validation failed: placeholder documents detected."
        )

    print("\nKnowledge base build completed successfully.")


if __name__ == "__main__":
    main()
