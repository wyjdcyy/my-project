import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# 输出路径固定在项目根目录的 data/raw_products.csv（不受当前工作目录影响）
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "raw_products.csv"
FIELDNAMES: tuple[str, ...] = (
    "sku",
    "title",
    "price",
    "stock",
    "category",
    "updated_at",
)
TIME_FMT = "%Y-%m-%d %H:%M:%S"
BASE_TIME = datetime(2026, 1, 1, 9, 0, 0)

# 5 大品类 × 18 款商品 = 90 条基础数据；元素格式：(商品名, 最低价, 最高价)
CATALOG: dict[str, list[tuple[str, float, float]]] = {
    "数码配件": [
        ("Anker 65W 氮化镓三口充电器", 119, 179),
        ("绿联 Type-C 扩展坞 六合一 4K60Hz", 89, 149),
        ("小米 20000mAh 自带线移动电源 33W", 99, 139),
        ("倍思 编织快充数据线 C-to-C 100W 2米", 25, 49),
        ("罗技 Lift 人体工学无线鼠标", 349, 459),
        ("雷蛇 黑寡妇蜘蛛V3 机械键盘 青轴", 399, 599),
        ("闪迪 至尊高速 128GB MicroSD 存储卡", 59, 99),
        ("图拉斯 钢化膜 适用 iPhone 16 Pro 2片装", 49, 89),
        ("漫步者 Lolli3 蓝牙无线降噪耳机", 199, 299),
        ("贝尔金 MagSafe 磁吸车载手机支架", 169, 249),
        ("飞利浦 八位防雷插线板 分控开关 3米", 69, 109),
        ("三星 T7 移动固态硬盘 1TB USB 3.2", 549, 699),
        ("绿联 高清 HDMI 2.1 视频线 2米", 35, 65),
        ("摩米士 折叠铝合金笔记本散热支架", 79, 129),
        ("索尼 MDR-EX155AP 有线入耳式耳机", 69, 119),
        ("米家 台灯1S 增强版 护眼阅读灯", 149, 199),
        ("倍思 磁吸无线充电宝 10000mAh 20W", 119, 169),
        ("毕亚兹 六类千兆扁平网线 5米", 19, 39),
    ],
    "家居日用": [
        ("维达 超韧 3层抽纸 120抽×24包", 49, 79),
        ("蓝月亮 深层洁净洗衣液 薰衣草香 3kg", 39, 59),
        ("膳魔师 不锈钢真空保温杯 500ml", 129, 199),
        ("网易严选 泰国天然乳胶枕 护颈款", 169, 259),
        ("水星家纺 全棉四件套 1.8米床 浅灰", 249, 399),
        ("宜家 瓦瑞拉 桌面分隔收纳盒 白色", 25, 45),
        ("妙洁 加厚点断式垃圾袋 100只装", 15, 29),
        ("全棉时代 100%纯棉洗脸巾 100抽×3包", 59, 89),
        ("乐扣乐扣 玻璃保鲜盒 840ml 三件套", 69, 109),
        ("苏泊尔 304不锈钢电热水壶 1.7L", 89, 149),
        ("太力 真空压缩收纳袋 大号 6只装", 39, 69),
        ("威露士 多用途家用消毒液 1L", 45, 75),
        ("小林制药 活性炭冰箱除味剂 160g", 19, 35),
        ("得力 按动中性笔 黑色 0.5mm 12支装", 18, 32),
        ("米家 声波电动牙刷 T302 含4个刷头", 159, 229),
        ("洁丽雅 新疆长绒棉毛巾 3条装 素色", 39, 69),
        ("名创优品 双层隔热玻璃水杯 350ml", 22, 39),
        ("3M 无痕承重挂钩 厨房卫生间 6枚装", 25, 45),
    ],
    "服饰鞋包": [
        ("优衣库 男装 舒爽圆领短袖T恤 纯棉", 59, 99),
        ("波司登 轻薄立领羽绒服 女款", 299, 499),
        ("李宁 越影3 减震透气跑步鞋 男款", 259, 399),
        ("耐克 经典款帆布双肩背包 24L", 189, 279),
        ("海澜之家 直筒弹力牛仔长裤 深蓝", 149, 229),
        ("蕉内 500E 无痕冰丝男士内裤 3条装", 79, 119),
        ("回力 经典低帮小白鞋 情侣帆布鞋", 69, 109),
        ("新秀丽 20英寸万向轮登机拉杆箱", 499, 799),
        ("北面 经典款抓绒立领外套 黑色", 449, 699),
        ("迪卡侬 户外防水冲锋衣 男女同款", 249, 399),
        ("无印良品 有机棉条纹长袖衬衫 女款", 159, 249),
        ("金利来 头层牛皮自动扣男士腰带", 139, 219),
        ("UR 复古腋下斜挎单肩小包 米白", 169, 269),
        ("芬腾 纯棉长袖家居服睡衣套装 女款", 119, 189),
        ("恒源祥 精梳棉中筒运动袜 5双装", 39, 65),
        ("巴拉巴拉 儿童加绒连帽卫衣 藏青", 99, 159),
        ("蕉下 大帽檐防晒渔夫帽 UPF50+", 79, 129),
        ("斯凯奇 一脚蹬健步休闲鞋 灰色", 269, 389),
    ],
    "美妆个护": [
        ("适乐肤 神经酰胺修护润肤乳 473ml", 119, 169),
        ("安热沙 小金瓶防晒乳 SPF50+ 60ml", 169, 249),
        ("芙丽芳丝 氨基酸净润洗面霜 100g", 99, 149),
        ("理肤泉 B5多效修复霜 100ml", 159, 229),
        ("海飞丝 清爽去屑洗发露 750ml", 49, 79),
        ("欧莱雅 复颜玻尿酸水光眼霜 30ml", 179, 259),
        ("雅诗兰黛 小棕瓶修护精华 50ml", 599, 899),
        ("珂润 润浸保湿滋养乳霜 40g", 119, 169),
        ("多芬 深层营润滋养沐浴露 1kg", 39, 59),
        ("兰蔻 持妆轻透粉底液 PO-01 30ml", 329, 469),
        ("贝德玛 舒妍多效洁肤液 粉水 500ml", 99, 149),
        ("曼秀雷敦 什果冰保湿润唇膏 柠檬味", 25, 42),
        ("凡士林 经典修护润体乳 400ml", 39, 65),
        ("高露洁 氨基酸抗敏牙膏 120g×2支", 35, 55),
        ("资生堂 芬浓透润美容液发膜 230g", 49, 79),
        ("完美日记 小细跟雾面哑光口红 L04", 59, 99),
        ("敷尔佳 透明质酸钠修复贴 5片装", 89, 139),
        ("欧舒丹 乳木果护手霜 30ml", 65, 95),
    ],
    "零食饮品": [
        ("三只松鼠 每日坚果 750g 30袋装", 79, 129),
        ("农夫山泉 饮用天然水 550ml×24瓶", 26, 39),
        ("元气森林 白桃味气泡水 480ml×15瓶", 49, 79),
        ("奥利奥 原味夹心饼干家庭装 485g", 22, 35),
        ("雀巢 醇品黑咖啡速溶 1.8g×100条", 69, 109),
        ("乐事 无限罐装薯片 三连罐组合", 24, 38),
        ("王老吉 植物凉茶饮料 310ml×12罐", 32, 48),
        ("卫龙 魔芋爽 香辣素毛肚 18g×20包", 19, 32),
        ("百草味 炭烧腰果罐装零食 500g", 59, 89),
        ("东方树叶 无糖茉莉花茶 500ml×15瓶", 49, 75),
        ("良品铺子 自然片猪肉脯 150g×2袋", 39, 59),
        ("德芙 丝滑牛奶巧克力碗装 252g", 32, 49),
        ("蒙牛 特仑苏纯牛奶 250ml×16盒", 49, 75),
        ("洽洽 焦糖味香瓜子 160g×5袋", 35, 55),
        ("旺旺 雪饼家庭分享装 400g", 25, 39),
        ("星巴克 即饮摩卡星冰乐 281ml×6瓶", 69, 99),
        ("好丽友 巧克力味派 12枚装 408g", 19, 32),
        ("徐福记 蛋黄味沙琪玛 480g", 21, 35),
    ],
}


def build_rows(seed: int = 42) -> list[dict[str, str]]:
    """生成 100 行商品数据，互不重叠地混入 4 类脏数据。"""
    # 使用独立随机实例并固定种子，保证每次运行结果可复现
    rng = random.Random(seed)

    base_items: list[tuple[str, str, float, float]] = [
        (category, title, low, high)
        for category, items in CATALOG.items()
        for title, low, high in items
    ]
    rng.shuffle(base_items)

    # 先构建 90 条基础商品行（SKU-1001 ~ SKU-1090）
    rows: list[dict[str, str]] = []
    for idx, (category, title, low, high) in enumerate(base_items, start=1001):
        price = round(rng.uniform(low, high), 2)
        updated_at = BASE_TIME + timedelta(
            days=rng.randint(0, 240),
            hours=rng.randint(0, 23),
            minutes=rng.randint(0, 59),
            seconds=rng.randint(0, 59),
        )
        rows.append(
            {
                "sku": f"SKU-{idx}",
                "title": title,
                "price": f"{price:.2f}",
                "stock": str(rng.randint(5, 500)),
                "category": category,
                "updated_at": updated_at.strftime(TIME_FMT),
            }
        )

    # 脏数据 1：5 行缺 sku（索引 0..4）
    for row in rows[:5]:
        row["sku"] = ""

    # 脏数据 2：8 行异常 price，覆盖负数 / 0 / "N/A"（索引 5..12）
    dirty_prices = ("-19.90", "-5.00", "-129.00", "0", "0.00", "N/A", "N/A", "N/A")
    for row, bad_price in zip(rows[5:13], dirty_prices, strict=True):
        row["price"] = bad_price

    # 脏数据 3：5 行 title 前后带多余空格（索引 13..17）
    space_pads: tuple[tuple[str, str], ...] = (
        ("  ", "  "),
        (" ", ""),
        ("", "  "),
        ("  ", ""),
        ("", " "),
    )
    for row, (left, right) in zip(rows[13:18], space_pads, strict=True):
        row["title"] = f"{left}{row['title']}{right}"

    # 脏数据 4：10 行重复 sku 且 updated_at 不同（复制索引 18..27 的干净行）
    duplicate_rows: list[dict[str, str]] = []
    for src in rows[18:28]:
        dup = dict(src)
        orig_dt = datetime.strptime(src["updated_at"], TIME_FMT)
        shift = timedelta(
            days=rng.randint(1, 30),
            hours=rng.randint(1, 12),
            minutes=rng.randint(1, 59),
        )
        dup["updated_at"] = (orig_dt + shift).strftime(TIME_FMT)
        duplicate_rows.append(dup)

    rows.extend(duplicate_rows)
    rng.shuffle(rows)
    return rows


def main() -> None:
    # 自动创建 data/ 目录（已存在时不报错）
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = build_rows()

    # newline="" 避免 Windows 下 csv 模块多出空行；utf-8-sig 写入 BOM 兼容 Excel
    with OUTPUT_PATH.open(mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    print(f"已生成 {len(rows)} 行商品数据：{OUTPUT_PATH}")


if __name__ == "__main__":
    main()