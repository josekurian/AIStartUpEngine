"""FBDI (File-Based Data Import) builder.

Generates Excel (.xlsx) workbooks in Oracle Fusion FBDI format for migrating
financial and SCM data. Uses openpyxl to write column headers and data rows
matching Oracle's published FBDI templates.

Reference: Oracle Financials Cloud: File-Based Data Import Guide (24C+)
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

try:
    import openpyxl
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


class FBDITemplate(str, Enum):
    """Supported FBDI templates."""
    # ERP Financials
    GL_JOURNAL          = "JournalImportTemplate"
    AP_INVOICE          = "ApInvoicesInterface"
    AR_TRANSACTION      = "AutoInvoiceImportTemplate"
    FA_ASSET            = "AssetImportTemplate"
    FA_MASS_ADDITION    = "MassAdditionsImportTemplate"
    # SCM / Procurement
    PO_IMPORT           = "PurchaseOrderImportTemplate"
    SUPPLIER_IMPORT     = "SupplierImportTemplate"
    ITEM_IMPORT         = "ItemImportTemplate"
    INV_TRANSACTION     = "InventoryTransactionTemplate"
    # Projects
    PROJECT_IMPORT      = "ProjectImportTemplate"
    TASK_IMPORT         = "ProjectTaskImportTemplate"


# FBDI column headers per template (key columns — full templates have more)
FBDI_COLUMNS: dict[FBDITemplate, list[str]] = {
    FBDITemplate.GL_JOURNAL: [
        "STATUS", "LEDGER_NAME", "ACCOUNTING_DATE", "CURRENCY_CODE",
        "DATE_CREATED", "CREATED_BY", "ACTUAL_FLAG", "USER_JE_CATEGORY_NAME",
        "USER_JE_SOURCE_NAME", "SEGMENT1", "SEGMENT2", "SEGMENT3",
        "ENTERED_DR", "ENTERED_CR", "ACCOUNTED_DR", "ACCOUNTED_CR",
        "DESCRIPTION", "REFERENCE1", "REFERENCE4",
    ],
    FBDITemplate.AP_INVOICE: [
        "OPERATING_UNIT", "SUPPLIER_NUMBER", "SUPPLIER_SITE_CODE",
        "INVOICE_NUMBER", "INVOICE_DATE", "INVOICE_AMOUNT", "CURRENCY_CODE",
        "INVOICE_TYPE_LOOKUP_CODE", "PAYMENT_TERMS_NAME",
        "LINE_NUMBER", "LINE_TYPE_LOOKUP_CODE", "AMOUNT", "DESCRIPTION",
        "DIST_CODE_COMBINATION_ID",
    ],
    FBDITemplate.AR_TRANSACTION: [
        "INTERFACE_LINE_CONTEXT", "INTERFACE_LINE_ATTRIBUTE1",
        "LINE_TYPE", "AMOUNT", "CURRENCY_CODE", "CUST_TRX_TYPE_NAME",
        "TRANSACTION_DATE", "GL_DATE", "TERM_NAME",
        "ORIG_SYSTEM_BILL_CUSTOMER_ID", "ORIG_SYSTEM_BILL_ADDRESS_ID",
        "QUANTITY", "UNIT_SELLING_PRICE", "DESCRIPTION",
    ],
    FBDITemplate.FA_ASSET: [
        "ASSET_NUMBER", "DESCRIPTION", "ASSET_CATEGORY_ID",
        "DATE_PLACED_IN_SERVICE", "COST", "ORIGINAL_COST",
        "SALVAGE_VALUE", "PRORATE_DATE", "BOOK_TYPE_CODE",
        "DEPRECIATION_METHOD", "LIFE_IN_MONTHS",
        "SERIAL_NUMBER", "TAG_NUMBER", "LOCATION_ID",
    ],
    FBDITemplate.PO_IMPORT: [
        "INTERFACE_HEADER_KEY", "ACTION", "BATCH_ID",
        "DOCUMENT_TYPE_CODE", "DOCUMENT_NUM", "VENDOR_NUM",
        "VENDOR_SITE_CODE", "CURRENCY_CODE", "AGENT_NAME",
        "LINE_NUM", "LINE_TYPE", "ITEM_DESCRIPTION", "QUANTITY",
        "UNIT_PRICE", "SHIP_TO_LOCATION", "NEED_BY_DATE",
    ],
    FBDITemplate.SUPPLIER_IMPORT: [
        "SUPPLIER_NAME", "SUPPLIER_NUMBER", "SUPPLIER_TYPE_LOOKUP_CODE",
        "TAX_REFERENCE", "PAYMENT_TERMS_NAME", "CURRENCY_CODE",
        "SITE_CODE", "ADDRESS_LINE1", "CITY", "STATE", "ZIP",
        "COUNTRY", "EMAIL_ADDRESS", "PHONE",
    ],
}


@dataclass
class FBDIRow:
    """A single data row for an FBDI template."""
    data: dict[str, Any]


@dataclass
class FBDISheet:
    """A single sheet (template tab) in an FBDI workbook."""
    template: FBDITemplate
    rows: list[FBDIRow] = field(default_factory=list)

    @property
    def column_headers(self) -> list[str]:
        return FBDI_COLUMNS.get(self.template, [])

    def add_row(self, **values: Any) -> "FBDISheet":
        self.rows.append(FBDIRow(data=values))
        return self

    def validate(self) -> list[str]:
        errors: list[str] = []
        required = self.column_headers
        for i, row in enumerate(self.rows):
            for col in required[:4]:  # Check first 4 as mandatory
                if col not in row.data or row.data[col] is None:
                    errors.append(
                        f"Row {i+1} in {self.template.value}: missing '{col}'"
                    )
        return errors


class FBDIBuilder:
    """Builds Oracle Fusion FBDI workbooks from migration data."""

    def __init__(self, template: FBDITemplate) -> None:
        self.template = template
        self.sheet = FBDISheet(template=template)

    def add_gl_journal(
        self,
        ledger: str,
        accounting_date: str,
        currency: str,
        category: str,
        source: str,
        segments: dict[str, str],   # {"SEGMENT1": "1000", "SEGMENT2": "200", ...}
        entered_dr: float | None = None,
        entered_cr: float | None = None,
        description: str = "",
        reference: str = "",
    ) -> "FBDIBuilder":
        row_data: dict[str, Any] = {
            "STATUS": "NEW",
            "LEDGER_NAME": ledger,
            "ACCOUNTING_DATE": accounting_date,
            "CURRENCY_CODE": currency,
            "ACTUAL_FLAG": "A",
            "USER_JE_CATEGORY_NAME": category,
            "USER_JE_SOURCE_NAME": source,
            "ENTERED_DR": entered_dr,
            "ENTERED_CR": entered_cr,
            "DESCRIPTION": description,
            "REFERENCE1": reference,
        }
        row_data.update(segments)
        self.sheet.add_row(**row_data)
        return self

    def add_ap_invoice(
        self,
        supplier_number: str,
        invoice_number: str,
        invoice_date: str,
        invoice_amount: float,
        currency: str = "USD",
        invoice_type: str = "STANDARD",
        **extra: Any,
    ) -> "FBDIBuilder":
        self.sheet.add_row(
            SUPPLIER_NUMBER=supplier_number,
            INVOICE_NUMBER=invoice_number,
            INVOICE_DATE=invoice_date,
            INVOICE_AMOUNT=invoice_amount,
            CURRENCY_CODE=currency,
            INVOICE_TYPE_LOOKUP_CODE=invoice_type,
            **extra,
        )
        return self

    def build_xlsx(self, filename: str = "fbdi_import.xlsx") -> bytes | str:
        """Build FBDI Excel file and return bytes (or error string if openpyxl missing)."""
        if not OPENPYXL_AVAILABLE:
            return f"[MOCK] Would generate {filename} with {len(self.sheet.rows)} rows for {self.template.value}"

        wb = Workbook()
        ws = wb.active
        ws.title = self.template.value[:31]

        header_fill = PatternFill("solid", fgColor="003366")
        header_font = Font(color="FFFFFF", bold=True)

        # Write headers
        headers = self.sheet.column_headers
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        # Write data rows
        for row_idx, row in enumerate(self.sheet.rows, 2):
            for col_idx, header in enumerate(headers, 1):
                ws.cell(row=row_idx, column=col_idx, value=row.data.get(header, ""))

        import io as _io
        buf = _io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    def validate(self) -> list[str]:
        return self.sheet.validate()

    def row_count(self) -> int:
        return len(self.sheet.rows)
