"""Demo claims export and management report builders."""

from __future__ import annotations

from datetime import date, datetime
from io import BytesIO

import numpy as np
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

MANAGEMENT_REPORT_COLUMNS = (
    "Claim ID",
    "Claim Date",
    "Claimant",
    "Region",
    "Claim Type",
    "Amount (£)",
    "Status",
    "Age (Days)",
    "Assigned Handler",
    "SLA Status",
    "Fraud Flag",
    "Risk Score",
)

GBP_COLUMNS = ("Amount (£)",)
HIGH_RISK_THRESHOLD = 75


def format_gbp(value, decimals: int = 0) -> str:
    if value is None:
        return "—"
    try:
        if pd.isna(value):
            return "—"
    except (TypeError, ValueError):
        pass
    try:
        num = float(value)
    except (TypeError, ValueError):
        return "—"
    if not np.isfinite(num):
        return "—"
    body = f"{abs(num):,.0f}" if decimals == 0 else f"{abs(num):,.{decimals}f}"
    prefix = "-" if num < 0 else ""
    return f"{prefix}£{body}"


def count_claims(df: pd.DataFrame) -> int:
    col = "Claim ID" if "Claim ID" in df.columns else "claim_id"
    if df is None or df.empty or col not in df.columns:
        return 0
    return int(df[col].nunique())


def dataframe_for_export_csv(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "Claim Date" in out.columns:
        dates = pd.to_datetime(out["Claim Date"], errors="coerce")
        out["Claim Date"] = dates.dt.strftime("%d/%m/%Y").replace("NaT", "")
    return out


def dataframe_for_export_excel(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "Claim Date" in out.columns:
        out["Claim Date"] = pd.to_datetime(out["Claim Date"], errors="coerce")
    return out


def build_management_report(df: pd.DataFrame, *, format_gbp_values: bool = False) -> pd.DataFrame:
    """Open claims prioritised by risk and exposure — demo management report."""
    if df.empty:
        return pd.DataFrame(columns=MANAGEMENT_REPORT_COLUMNS)

    open_claims = df[~df["Status"].isin({"Settled", "Closed"})].copy()
    report = open_claims.sort_values(
        ["Risk Score", "Amount (£)"],
        ascending=[False, False],
    )[list(MANAGEMENT_REPORT_COLUMNS)]

    if format_gbp_values and "Amount (£)" in report.columns:
        report = report.copy()
        report["Amount (£)"] = report["Amount (£)"].apply(lambda v: format_gbp(v, 0))
    return report.reset_index(drop=True)


def safe_export_filename(prefix: str, ext: str = "csv") -> str:
    safe = "".join(ch if ch.isalnum() or ch in ("_", "-") else "_" for ch in prefix)
    return f"{safe}_{datetime.now().strftime('%Y%m%d')}.{ext}"


def completion_rate(df: pd.DataFrame) -> tuple[float, int, int]:
    if df is None or df.empty:
        return 0.0, 0, 0
    total_cells = df.shape[0] * df.shape[1]
    filled_cells = int(df.count().sum())
    rate = (filled_cells / total_cells) * 100 if total_cells else 0.0
    return rate, filled_cells, total_cells


def _excel_cell_display_len(value) -> int:
    if value is None:
        return 0
    try:
        if pd.isna(value):
            return 0
    except (TypeError, ValueError):
        pass
    if isinstance(value, datetime):
        return len(value.strftime("%Y-%m-%d %H:%M:%S"))
    if isinstance(value, date):
        return len(value.strftime("%Y-%m-%d"))
    return len(str(value))


def _autofit_worksheet_columns(ws, *, gbp_columns: set[str] | None = None) -> None:
    gbp_columns = gbp_columns or set()
    col_names = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
    for col_idx in range(1, ws.max_column + 1):
        letter = get_column_letter(col_idx)
        max_width = 10.0
        col_name = str(col_names[col_idx - 1] or "")
        is_gbp = col_name in gbp_columns
        for row_idx in range(1, ws.max_row + 1):
            value = ws.cell(row=row_idx, column=col_idx).value
            if value is None:
                continue
            if is_gbp and row_idx > 1 and isinstance(value, (int, float)):
                text_len = len(format_gbp(value, 0))
            else:
                text_len = _excel_cell_display_len(value)
            cell_width = text_len * (1.12 if row_idx == 1 else 1.05) + 4
            max_width = max(max_width, cell_width)
        if "DATE" in col_name.upper():
            max_width = max(max_width, 14)
        ws.column_dimensions[letter].width = min(max_width, 80)


def _style_worksheet(ws, *, gbp_columns: set[str] | None = None) -> None:
    gbp_columns = gbp_columns or set()
    col_names = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
    gbp_col_indexes = {
        idx + 1 for idx, name in enumerate(col_names) if str(name or "") in gbp_columns
    }

    header_fill = PatternFill(start_color="9BC2E6", end_color="9BC2E6", fill_type="solid")
    stripe_fill = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    header_font = Font(bold=True)
    thin = Side(style="thin", color="000000")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=False)
    data_align = Alignment(vertical="center", wrap_text=False, shrink_to_fit=False)
    date_format = "yyyy-mm-dd"
    gbp_format = "£#,##0"

    for col_idx in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = cell_border

    for row_idx in range(2, ws.max_row + 1):
        row_fill = stripe_fill if row_idx % 2 == 0 else white_fill
        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.fill = row_fill
            cell.border = cell_border
            cell.alignment = data_align
            if col_idx in gbp_col_indexes and cell.value not in (None, ""):
                cell.number_format = gbp_format
            elif isinstance(cell.value, (datetime, date)):
                cell.number_format = date_format

    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 18
    if ws.max_row >= 1 and ws.max_column >= 1:
        last_col = get_column_letter(ws.max_column)
        ws.auto_filter.ref = f"A1:{last_col}{ws.max_row}"
    _autofit_worksheet_columns(ws, gbp_columns=gbp_columns)


def claims_to_excel_bytes(df: pd.DataFrame) -> bytes:
    sheet_name = "Claims"
    buffer = BytesIO()
    export_df = dataframe_for_export_excel(df)
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name=sheet_name)
        _style_worksheet(writer.sheets[sheet_name], gbp_columns=set(GBP_COLUMNS))
    buffer.seek(0)
    return buffer.getvalue()


def management_report_to_excel_bytes(report: pd.DataFrame) -> bytes:
    sheet_name = "Open Claims"
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        report.to_excel(writer, index=False, sheet_name=sheet_name)
        _style_worksheet(writer.sheets[sheet_name], gbp_columns=set(GBP_COLUMNS))
    buffer.seek(0)
    return buffer.getvalue()
