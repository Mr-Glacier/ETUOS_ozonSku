import json
import time
import random
import re
from typing import Dict, List, Optional
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync
from bs4 import BeautifulSoup
from openpyxl import load_workbook

from ozon_product_dao import OzonProductDao
from product_category_dao import ProductCategoryDao


def parse_excel_categories(file_path: str) -> List[Dict[str, str]]:
    """
    解析Excel文件中的商品分类数据
    
    Excel表结构：
    - 列1：一级标题
    - 列2：二级标题
    - 列3：三级标题（包含超链接URL）
    
    Args:
        file_path: Excel文件路径
        
    Returns:
        分类数据列表，每个元素包含 level1_title, level2_title, level3_title, level3_url
    """
    categories = []

    try:
        wb = load_workbook(file_path, data_only=True)
        sheet = wb.active

        for row_idx, row in enumerate(sheet.iter_rows(min_row=2), start=2):
            level1_cell = row[0] if len(row) > 0 else None
            level2_cell = row[1] if len(row) > 1 else None
            level3_cell = row[2] if len(row) > 2 else None

            level1_title = level1_cell.value if level1_cell else None
            level2_title = level2_cell.value if level2_cell else None
            level3_title = None
            level3_url = None

            if level3_cell:
                if hasattr(level3_cell, 'hyperlink') and level3_cell.hyperlink:
                    level3_url = level3_cell.hyperlink.target if level3_cell.hyperlink.target else str(
                        level3_cell.value)
                    level3_title = str(level3_cell.value) if level3_cell.value else None
                else:
                    level3_title = str(level3_cell.value) if level3_cell.value else None

            if level1_title and level2_title and level3_title:
                category = {
                    'level1_title': str(level1_title).strip(),
                    'level2_title': str(level2_title).strip(),
                    'level3_title': str(level3_title).strip(),
                    'level3_url': level3_url if level3_url else ''
                }
                categories.append(category)

        wb.close()

    except Exception as e:
        print(f"❌ 解析Excel文件失败: {e}")
        import traceback
        traceback.print_exc()

    return categories


def import_categories_to_db(file_path: str) -> int:
    """
    将Excel中的分类数据导入数据库

    Args:
        file_path: Excel文件路径

    Returns:
        导入成功的数量
    """
    print(f"📂 正在读取Excel文件: {file_path}")
    categories = parse_excel_categories(file_path)

    if not categories:
        print("❌ 未找到有效的分类数据")
        return 0

    print(f"📊 共找到 {len(categories)} 个分类")

    imported_count = 0
    with ProductCategoryDao() as dao:
        for category in categories:
            try:
                if not dao.exists(
                        category['level1_title'],
                        category['level2_title'],
                        category['level3_title']
                ):
                    dao.create(
                        category['level1_title'],
                        category['level2_title'],
                        category['level3_title'],
                        category['level3_url']
                    )
                    imported_count += 1
                    print(
                        f"✅ 已导入: {category['level1_title']} > {category['level2_title']} > {category['level3_title']}")
                else:
                    print(
                        f"⏭️  跳过（已存在）: {category['level1_title']} > {category['level2_title']} > {category['level3_title']}")
            except Exception as e:
                print(f"❌ 导入失败: {e}")
                continue

    return imported_count


def get_all_categories() -> List[Dict]:
    """
    查询所有分类数据

    Returns:
        所有分类数据的列表
    """
    with ProductCategoryDao() as dao:
        categories = dao.get_all()
    return categories


def display_categories_table():
    """
    以表格形式显示所有分类数据
    """
    categories = get_all_categories()

    if not categories:
        print("❌ 数据库中没有分类数据")
        return

    print("\n" + "=" * 100)
    print(f"📦 商品分类数据 (共 {len(categories)} 条)")
    print("=" * 100)
    print(f"{'ID':<6} {'一级分类':<20} {'二级分类':<20} {'三级分类':<25} {'URL':<30}")
    print("-" * 100)

    for cat in categories:
        print(
            f"{cat.get('id', ''):<6} "
            f"{str(cat.get('level1_title', '')):<20} "
            f"{str(cat.get('level2_title', '')):<20} "
            f"{str(cat.get('level3_title', '')):<25} "
            f"{str(cat.get('level3_url', '')):<30}"
        )

    print("=" * 100)
    print(f"✅ 显示完成，共 {len(categories)} 条分类数据\n")


def display_categories_by_level(level: int = 1, level1_title: str = None, level2_title: str = None):
    """
    按层级显示分类数据

    Args:
        level: 显示层级（1: 一级, 2: 二级, 3: 三级）
        level1_title: 指定一级分类名称
        level2_title: 指定二级分类名称
    """
    with ProductCategoryDao() as dao:
        if level == 1:
            categories = dao.get_all()
            level1_list = list(set([cat.get('level1_title', '') for cat in categories if cat.get('level1_title')]))
            print(f"\n📊 一级分类列表 (共 {len(level1_list)} 个)")
            print("-" * 50)
            for idx, l1 in enumerate(sorted(level1_list), 1):
                print(f"{idx}. {l1}")
            print()

        elif level == 2:
            if not level1_title:
                print("❌ 请指定一级分类名称 (level1_title)")
                return
            categories = dao.get_by_level1(level1_title)
            level2_list = list(set([cat.get('level2_title', '') for cat in categories if cat.get('level2_title')]))
            print(f"\n📊 二级分类列表 - {level1_title} (共 {len(level2_list)} 个)")
            print("-" * 50)
            for idx, l2 in enumerate(sorted(level2_list), 1):
                print(f"{idx}. {l2}")
            print()

        elif level == 3:
            if not level1_title or not level2_title:
                print("❌ 请指定一级和二级分类名称")
                return
            categories = dao.get_by_level2(level1_title, level2_title)
            print(f"\n📊 三级分类列表 - {level1_title} > {level2_title} (共 {len(categories)} 个)")
            print("-" * 100)
            print(f"{'ID':<6} {'三级分类':<30} {'URL':<60}")
            print("-" * 100)
            for cat in categories:
                print(
                    f"{cat.get('id', ''):<6} {str(cat.get('level3_title', '')):<30} {str(cat.get('level3_url', '')):<60}")
            print()


def clean_text(text: str) -> str:
    """清洗文本，去除多余字符"""
    if not text:
        return None
    text = text.replace('\xa0', ' ')
    text = re.sub(r'\s+', '', text)
    text = text.strip()
    return text


def clean_review_count(text: str) -> str:
    """清洗评价数，去除评价字样和特殊字符"""
    if not text:
        return None
    text = text.replace('\xa0', '')
    text = re.sub(r'[,，评价]', '', text)
    return text.strip()


def analysis_htmp_out_products(html_content: str):
    """ 输入content 内容,返回product 列表 """
    soup = BeautifulSoup(html_content, 'html.parser')
    element = soup.find(id='contentScrollPaginator')
    cards = element.select('div[data-index]')
    print(len(cards))
    products = []

    for line in cards:
        current_price = None
        original_price = None
        discount_text = None
        product_name = None
        rating_text = None
        review_text = None
        product_category = None
        product_brand = None
        rfbs_commission = None
        fbp_commission = None
        month_sales = None
        month_money = None
        day_sales = None
        day_money = None
        month_sales_dynamics = None
        product_card_views = None
        product_card_add_to_cart_rate = None
        search_and_directory_views = None
        search_and_directory_add_to_cart_rate = None
        click_rate = None
        promotion_days = None
        promotion_discount = None
        promotion_conversion_rate = None
        paid_promotion_days = None
        ad_share = None
        conversion_rate = None
        return_cancel_rate = None
        avg_price = None
        package_weight = None
        dimensions = None
        shipping_mode = None
        competitors = None
        lowest_competitor_price = None
        listing_date = None
        sku = None
        # 查找当前价格
        current_price_tag = line.find('span', class_=re.compile(r'c35_3_16-a1'))
        if current_price_tag:
            current_price = current_price_tag.get_text(strip=True)
            current_price = clean_text(current_price).replace(',', '.')
        # 查找折扣前原始价格
        price_spans = line.find_all('span', class_=re.compile(r'c35_3_16-a1'))
        if len(price_spans) > 1:
            original_price = price_spans[1].get_text(strip=True)
            original_price = clean_text(original_price).replace(',', '.')
        # 商品折扣
        # class="tsBodyControl400Small c35_3_16-a6 c35_3_16-b4"
        discount_tag = line.find('span', class_=re.compile(r'c35_3_16-b4'))
        if discount_tag:
            discount_text = discount_tag.get_text(strip=True)
        # 查找商品名称
        product_name_tag = line.find('span', class_=re.compile(r'tsBody500Medium'))
        if product_name_tag:
            product_name = product_name_tag.get_text(strip=True)
        # 查询商品评分
        rating_tag = line.find('span', class_=re.compile(r'tsBodyControl300XSmall'))
        if rating_tag:
            rating_text = rating_tag.get_text(strip=True)
        # 查询商品评价
        review_span = line.find_all('span', class_=re.compile(r'tsBodyControl300XSmall'))
        if len(review_span) > 1:
            review_text = review_span[1].get_text(strip=True)
            review_text = clean_review_count(review_text)
        ozon_bang_item = line.find('div', class_=re.compile(r'ozon-bang-item'))
        if ozon_bang_item:
            list_items = ozon_bang_item.find('ul').find_all('li')
            for item in list_items:
                base_text = item.get_text(strip=True)
                if base_text.startswith("类目"):
                    product_category = base_text.split("：")[1]
                    continue
                if base_text.startswith("品牌"):
                    product_brand = base_text.split("：")[1]
                    continue
                if base_text.startswith("rFBS佣金"):
                    rfbs_commission = base_text.split("：")[1]
                    continue
                if base_text.startswith("FBP佣金"):
                    fbp_commission = base_text.split("：")[1]
                    continue
                if base_text.startswith("月销量"):
                    month_sales = base_text.split("：")[1]
                    continue
                if base_text.startswith("月销售额"):
                    month_money = base_text.split("：")[1]
                    continue
                if base_text.startswith("日销量"):
                    day_sales = base_text.split("：")[1]
                    continue
                if base_text.startswith("日销售额"):
                    day_money = base_text.split("：")[1]
                    continue
                if base_text.startswith("月销售动态"):
                    month_sales_dynamics = base_text.split("：")[1]
                    continue
                if base_text.startswith("商品卡片浏览量"):
                    product_card_views = base_text.split("：")[1]
                    continue
                if base_text.startswith("商品卡片加购率"):
                    product_card_add_to_cart_rate = base_text.split("：")[1]
                    continue
                if base_text.startswith("搜索和目录浏览量"):
                    search_and_directory_views = base_text.split("：")[1]
                    continue
                if base_text.startswith("搜索和目录加购率"):
                    search_and_directory_add_to_cart_rate = base_text.split("：")[1]
                    continue
                if base_text.startswith("点击率"):
                    click_rate = base_text.split("：")[1]
                    continue
                if base_text.startswith("参与促销天数"):
                    promotion_days = base_text.split("：")[1]
                    continue
                if base_text.startswith("参与促销的折扣"):
                    promotion_discount = base_text.split("：")[1]
                    continue
                if base_text.startswith("促销活动的转化率"):
                    promotion_conversion_rate = base_text.split("：")[1]
                    continue
                if base_text.startswith("付费推广天数"):
                    paid_promotion_days = base_text.split("：")[1]
                    continue
                if base_text.startswith("广告份额"):
                    ad_share = base_text.split("：")[1]
                    continue
                if base_text.startswith("成交率"):
                    conversion_rate = base_text.split("：")[1]
                    continue
                if base_text.startswith("退货取消率"):
                    return_cancel_rate = base_text.split("：")[1]
                    continue
                if base_text.startswith("平均价格"):
                    avg_price = base_text.split("：")[1]
                    continue
                if base_text.startswith("包装重量"):
                    package_weight = base_text.split("：")[1]
                    continue
                if base_text.startswith("长宽高"):
                    dimensions = base_text.split("：")[1]
                    continue
                if base_text.startswith("发货模式"):
                    shipping_mode = base_text.split("：")[1]
                    continue
                if base_text.startswith("跟卖者"):
                    competitors = base_text.split("：")[1]
                    continue
                if base_text.startswith("跟卖最低价"):
                    lowest_competitor_price = base_text.split("：")[1]
                    continue
                if base_text.startswith("上架时间"):
                    listing_date = base_text.split("：")[1]
                    continue
                if base_text.startswith("SKU"):
                    sku = base_text.split("：")[1]
                    continue

        product = {
            "current_price": current_price,
            "original_price": original_price,
            "discount": discount_text,
            "title": product_name,
            "rating": rating_text,
            "review_count": review_text,
            "category": product_category,
            "brand": product_brand,
            "rfbs_commission": rfbs_commission,
            "fbp_commission": fbp_commission,
            "monthly_sales": month_sales,
            "monthly_revenue": month_money,
            "daily_sales": day_sales,
            "daily_revenue": day_money,
            "monthly_sales_trend": month_sales_dynamics,
            "card_views": product_card_views,
            "card_add_to_cart_rate": product_card_add_to_cart_rate,
            "search_views": search_and_directory_views,
            "search_add_to_cart_rate": search_and_directory_add_to_cart_rate,
            "click_rate": click_rate,
            "promotion_days": promotion_days,
            "promotion_discount": promotion_discount,
            "promotion_conversion_rate": promotion_conversion_rate,
            "paid_promotion_days": paid_promotion_days,
            "ad_share": ad_share,
            "conversion_rate": conversion_rate,
            "return_cancel_rate": return_cancel_rate,
            "avg_price": avg_price,
            "package_weight": package_weight,
            "dimensions": dimensions,
            "shipping_mode": shipping_mode,
            "competitors": competitors,
            "lowest_competitor_price": lowest_competitor_price,
            "listing_date": listing_date,
            "sku": sku
        }
        category = product["category"]
        if category is None or "非热销,无数据" in category:
            continue
        brand = product["brand"].replace(" ", "")
        if brand is None or "非热销,无数据" in brand:
            continue
        products.append(product)
    return products


def one_batch_collection(url: str, max_products: int = 100) -> List[Dict]:
    collected = []
    collected_ids = set()

    with sync_playwright() as p:
        browser = None
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            default_context = browser.contexts[0]
            page = default_context.new_page()
            stealth_sync(page)

            print(f"🌐 正在访问: {url}")
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(5)

            scroll_count = 0
            max_scrolls = 50
            last_height = 0

            print(f"📦 开始采集商品数据...")

            while len(collected) < max_products and scroll_count < max_scrolls:
                scroll_count += 1

                time.sleep(random.uniform(10, 15))
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(random.uniform(15, 20))
                html_content = page.content()
                if html_content:
                    try:
                        products = analysis_htmp_out_products(html_content)

                        for product in products:
                            product_id = product.get('sku')
                            if product_id and product_id not in collected_ids:
                                collected_ids.add(product_id)
                                collected.append(product)
                                if len(collected) % 10 == 0:
                                    print(f"📊 已采集 {len(collected)} 个商品...")
                                if len(collected) >= max_products:
                                    break
                    except Exception as e:
                        print(f"⚠️ 解析页面时出错: {e}")
                        continue
                if scroll_count % 5 == 0:
                    print(f"🔄 已滚动 {scroll_count} 次，当前采集 {len(collected)} 个商品")
            print(f"✅ 采集完成: {len(collected)} 个商品")
            page.close()
            return collected

        except Exception as e:
            print(f"❌ 采集失败: {e}")
            import traceback
            traceback.print_exc()
            return collected
        finally:
            if browser:
                browser.close()


def function_insert_categories():
    excel_file = 'source_links.xlsx'
    imported = import_categories_to_db(excel_file)
    print(f"\n✅ 导入完成! 共导入 {imported} 条分类数据")


if __name__ == '__main__':
    # 导入 分类数据
    # function_insert_categories()

    # 数据爬取
    categories_list = get_all_categories()
    for category in categories_list:
        url = category['level3_url']
        print(f"开始爬取: {url}")

        products = one_batch_collection(url, max_products=100)
        if products:
            print(products[0])
            print(f"\n📋 共采集到 {len(products)} 个商品")
            with OzonProductDao() as dao:
                saved_count = dao.save_batch(products, source_url=url)
                print(f"💾 已保存 {saved_count} 条数据")

