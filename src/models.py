from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PartItem(BaseModel):
    """清洗并通过校验的记录模型（Pydantic v2）。"""

    # [库用法] 先对所有 str 字段去首尾空格，再执行下面的 min_length 校验
    model_config = ConfigDict(str_strip_whitespace=True)

    # [工程实践] 字段名与 CSV 表头一致，直接用 model_validate(row) 校验整行
    sku: str = Field(min_length=1)
    title: str = Field(min_length=1)
    # [工程实践] allow_inf_nan=False 防止 "nan" / "inf" 绕过 gt=0 校验
    price: float = Field(gt=0, allow_inf_nan=False)
    stock: int = Field(ge=0)
    category: str = Field(min_length=1)
    updated_at: datetime


class ErrorRecord(BaseModel):
    """校验失败或被去重淘汰的异常行记录。"""

    row_num: int = Field(ge=2)  # CSV 物理行号（第 1 行是表头）
    sku: str
    error_code: str
    raw_value: str
    message: str