from datetime import datetime
from pathlib import Path

from src.cleaner import clean_csv

HEADER = "sku,title,price,stock,category,updated_at"


def _write_csv(
    path: Path,
    rows: list[str],
    *,
    encoding: str = "utf-8",
) -> Path:
    """在临时目录生成 CSV 文件，不依赖真实 data/raw_parts.csv。"""
    content = "\n".join([HEADER, *rows]) + "\n"
    path.write_text(content, encoding=encoding, newline="\n")
    return path


def test_valid_row_strips_whitespace_and_parses_types(tmp_path: Path) -> None:
    """1. 正常行：自动去首尾空格并完成类型转换，无异常记录。"""
    csv_file = _write_csv(
        tmp_path / "valid.csv",
        ["  SKU-001 ,  Anker 充电器  ,129.90,15,数码配件,2026-05-01 10:20:30"],
    )

    valid, errors = clean_csv(csv_file)

    assert len(valid) == 1
    assert errors == []
    item = valid[0]
    assert item.sku == "SKU-001"
    assert item.title == "Anker 充电器"
    assert item.price == 129.9
    assert item.stock == 15
    assert item.category == "数码配件"
    assert item.updated_at == datetime(2026, 5, 1, 10, 20, 30)


def test_missing_sku_recorded_as_invalid_sku(tmp_path: Path) -> None:
    """2. 缺 SKU：空值被拦截为 INVALID_SKU，且保留物理行号。"""
    csv_file = _write_csv(
        tmp_path / "missing_sku.csv",
        [",绿联扩展坞,99.00,10,数码配件,2026-05-01 10:00:00"],
    )

    valid, errors = clean_csv(csv_file)

    assert valid == []
    assert len(errors) == 1
    err = errors[0]
    assert err.row_num == 2
    assert err.sku == ""
    assert err.error_code == "INVALID_SKU"
    assert err.raw_value == ""


def test_negative_price_recorded_as_invalid_price(tmp_path: Path) -> None:
    """3. 负价格：违反 gt=0 校验，拦截为 INVALID_PRICE。"""
    csv_file = _write_csv(
        tmp_path / "negative_price.csv",
        ["SKU-002,倍思快充线,-19.90,20,数码配件,2026-05-01 11:00:00"],
    )

    valid, errors = clean_csv(csv_file)

    assert valid == []
    assert len(errors) == 1
    err = errors[0]
    assert err.row_num == 2
    assert err.sku == "SKU-002"
    assert err.error_code == "INVALID_PRICE"
    assert err.raw_value == "-19.90"


def test_text_price_na_recorded_as_invalid_price(tmp_path: Path) -> None:
    """4. 文本价格 "N/A"：无法转为浮点数，拦截为 INVALID_PRICE。"""
    csv_file = _write_csv(
        tmp_path / "na_price.csv",
        ["SKU-003,小米移动电源,N/A,8,数码配件,2026-05-01 12:00:00"],
    )

    valid, errors = clean_csv(csv_file)

    assert valid == []
    assert len(errors) == 1
    err = errors[0]
    assert err.row_num == 2
    assert err.sku == "SKU-003"
    assert err.error_code == "INVALID_PRICE"
    assert err.raw_value == "N/A"


def test_duplicate_sku_keeps_latest_updated_at(tmp_path: Path) -> None:
    """5. 重复 SKU：同时覆盖“旧在前”和“新在前”两种顺序，均保留最新。"""
    csv_file = _write_csv(
        tmp_path / "dup_sku.csv",
        [
            # 组 A：旧行在前（第 2 行），新行在后（第 3 行）
            "SKU-A,维达抽纸,49.90,10,家居日用,2026-05-01 08:00:00",
            "SKU-A,维达抽纸,52.90,20,家居日用,2026-05-03 08:00:00",
            # 组 B：新行在前（第 4 行），旧行在后（第 5 行）
            "SKU-B,农夫山泉,32.00,50,零食饮品,2026-05-05 09:00:00",
            "SKU-B,农夫山泉,29.00,40,零食饮品,2026-05-02 09:00:00",
        ],
    )

    valid, errors = clean_csv(csv_file)

    assert len(valid) == 2
    assert len(errors) == 2

    by_sku = {item.sku: item for item in valid}
    assert by_sku["SKU-A"].price == 52.9
    assert by_sku["SKU-A"].updated_at == datetime(2026, 5, 3, 8, 0, 0)
    assert by_sku["SKU-B"].price == 32.0
    assert by_sku["SKU-B"].updated_at == datetime(2026, 5, 5, 9, 0, 0)

    # 被淘汰的应为两行旧记录：第 2 行（SKU-A）和第 5 行（SKU-B）
    err_by_sku = {err.sku: err for err in errors}
    assert err_by_sku["SKU-A"].error_code == "DUP_SKU"
    assert err_by_sku["SKU-A"].row_num == 2
    assert err_by_sku["SKU-B"].error_code == "DUP_SKU"
    assert err_by_sku["SKU-B"].row_num == 5


def test_utf8_bom_header_is_parsed_cleanly(tmp_path: Path) -> None:
    """6. 带 UTF-8 BOM 头：模拟 Excel 导出，表头 sku 不应变成 \\ufeffsku。"""
    csv_file = _write_csv(
        tmp_path / "with_bom.csv",
        ["SKU-BOM,蓝月亮洗衣液,45.00,12,家居日用,2026-05-02 15:30:00"],
        encoding="utf-8-sig",
    )
    # 确认写入的文件确实带 BOM（EF BB BF），防止测成无 BOM 的普通文件
    assert csv_file.read_bytes().startswith(b"\xef\xbb\xbf")

    valid, errors = clean_csv(csv_file)

    assert len(valid) == 1
    assert errors == []
    assert valid[0].sku == "SKU-BOM"