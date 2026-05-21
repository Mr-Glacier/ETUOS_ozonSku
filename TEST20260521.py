import re

from bs4 import BeautifulSoup
from ozon_product_dao import OzonProductDao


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
            print(f"商品折扣为: {discount_text}")
        # 查找商品名称
        product_name_tag = line.find('span', class_=re.compile(r'tsBody500Medium'))
        if product_name_tag:
            product_name = product_name_tag.get_text(strip=True)
            print(f"商品名称: {product_name}")
        # 查询商品评分
        rating_tag = line.find('span', class_=re.compile(r'tsBodyControl300XSmall'))
        if rating_tag:
            rating_text = rating_tag.get_text(strip=True)
            print(f"商品评分为: {rating_text}")
        # 查询商品评价
        review_span = line.find_all('span', class_=re.compile(r'tsBodyControl300XSmall'))
        if len(review_span) > 1:
            review_text = review_span[1].get_text(strip=True)
            review_text = clean_review_count(review_text)
            print(f"商品评价为: {review_text}")
        ozon_bang_item = line.find('div', class_=re.compile(r'ozon-bang-item'))
        if ozon_bang_item:
            list_items = ozon_bang_item.find('ul').find_all('li')
            for item in list_items:
                base_text = item.get_text(strip=True)
                print(base_text)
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
        print(product)
        products.append(product)

    return products


if __name__ == '__main__':
    file_path = "exaple.html"
    # 假设这是您提供的HTML内容
    with open(file_path, 'r', encoding="utf-8") as f:
        html_content = f.read()
    products = analysis_htmp_out_products(html_content)

    if products:
        print(f"\n📋 共采集到 {len(products)} 个商品")

        with OzonProductDao() as dao:
            saved_count = dao.save_batch(products)
            print(f"💾 已保存 {saved_count} 条数据到数据库")

        print("\n✅ 保存完成!")
    else:
        print("❌ 未采集到任何商品数据")
