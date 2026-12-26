import csv
from pathlib import Path

from pydantic import ValidationError

from src.models import ErrorRecord, PartItem

DEFAULT_CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "raw_parts.csv"


def _build_validation_error(
    row_num: int,
    raw_row: dict[str, str | None],
    exc: ValidationError,
) -> ErrorRecord:
    """将单行 ValidationError 合并为 1 条 ErrorRecord，保证行数守恒。"""
    details = exc.errors()
    first = details[0]
    first_field = str(first["loc"][0]) if first["loc"] else "row"
    error_code = f"INVALID_{first_field.upper()}"
    raw_value = str(first.get("input", ""))
    message = "; ".join(
        f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in details
    )
    return ErrorRecord(
        row_num=row_num,
        sku=(raw_row.get("sku") or "").strip(),
        error_code=error_code,
        raw_value=raw_value,
        message=message,
    )


def clean_csv(csv_path: str | Path) -> tuple[list[PartItem], list[ErrorRecord]]:
    """读取并清洗 CSV，返回 (有效记录列表, 异常记录列表)。"""
    path = Path(csv_path)
    # 键: sku；值: (CSV 行号, PartItem)。用 dict 实现均摊 O(1) 查重
    latest_by_sku: dict[str, tuple[int, PartItem]] = {}
    errors: list[ErrorRecord] = []

    # utf-8-sig 自动剥离 Excel 导出的 UTF-8 BOM（\ufeff）
    with path.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, raw_row in enumerate(reader, start=2):
            try:
                item = PartItem.model_validate(raw_row)
            except ValidationError as exc:
                errors.append(_build_validation_error(row_num, raw_row, exc))
                continue

            existing = latest_by_sku.get(item.sku)
            if existing is None:
                latest_by_sku[item.sku] = (row_num, item)
                continue

            prev_row_num, prev_item = existing
            if item.updated_at > prev_item.updated_at:
                # 新行时间更新：把旧行挤进异常表，保留新行
                latest_by_sku[item.sku] = (row_num, item)
                errors.append(
                    ErrorRecord(
                        row_num=prev_row_num,
                        sku=prev_item.sku,
                        error_code="DUP_SKU",
                        raw_value=prev_item.updated_at.isoformat(sep=" "),
                        message=(
                            f"重复 SKU，已被第 {row_num} 行"
                            f"（{item.updated_at.isoformat(sep=' ')}）覆盖"
                        ),
                    )
                )
            else:
                # 当前行更旧或时间相同：当前行直接记入异常表
                errors.append(
                    ErrorRecord(
                        row_num=row_num,
                        sku=item.sku,
                        error_code="DUP_SKU",
                        raw_value=item.updated_at.isoformat(sep=" "),
                        message=(
                            f"重复 SKU，已保留第 {prev_row_num} 行"
                            f"（{prev_item.updated_at.isoformat(sep=' ')}）"
                        ),
                    )
                )

    valid_items = [item for _, item in latest_by_sku.values()]
    return valid_items, errors


if __name__ == "__main__":
    valid, bad = clean_csv(DEFAULT_CSV_PATH)
    print(f"valid: {len(valid)}")
    print(f"error: {len(bad)}")
    print(f"total: {len(valid) + len(bad)}")