CREATE TABLE `ozon_products`
(
    `id`                        BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',

    `current_price`             VARCHAR(50)        DEFAULT NULL COMMENT '当前价格',
    `original_price`            VARCHAR(50)        DEFAULT NULL COMMENT '原价',
    `discount`                  VARCHAR(50)        DEFAULT NULL COMMENT '折扣',

    `title`                     VARCHAR(1000)      DEFAULT NULL COMMENT '商品标题',

    `rating`                    VARCHAR(20)        DEFAULT NULL COMMENT '评分',
    `review_count`              VARCHAR(50)        DEFAULT NULL COMMENT '评价数',

    `category`                  VARCHAR(255)       DEFAULT NULL COMMENT '商品类目',
    `brand`                     VARCHAR(255)       DEFAULT NULL COMMENT '品牌',

    `rfbs_commission`           VARCHAR(50)        DEFAULT NULL COMMENT 'rFBS佣金',
    `fbp_commission`            VARCHAR(50)        DEFAULT NULL COMMENT 'FBP佣金',

    `monthly_sales`             VARCHAR(50)        DEFAULT NULL COMMENT '月销量',
    `monthly_revenue`           VARCHAR(100)       DEFAULT NULL COMMENT '月销售额',

    `daily_sales`               VARCHAR(50)        DEFAULT NULL COMMENT '日销量',
    `daily_revenue`             VARCHAR(100)       DEFAULT NULL COMMENT '日销售额',

    `monthly_sales_trend`       VARCHAR(100)       DEFAULT NULL COMMENT '月销售动态',

    `card_views`                VARCHAR(100)       DEFAULT NULL COMMENT '商品卡片浏览量',
    `card_add_to_cart_rate`     VARCHAR(50)        DEFAULT NULL COMMENT '商品卡片加购率',

    `search_views`              VARCHAR(100)       DEFAULT NULL COMMENT '搜索和目录浏览量',
    `search_add_to_cart_rate`   VARCHAR(50)        DEFAULT NULL COMMENT '搜索和目录加购率',

    `click_rate`                VARCHAR(50)        DEFAULT NULL COMMENT '点击率',

    `promotion_days`            VARCHAR(50)        DEFAULT NULL COMMENT '参与促销天数',
    `promotion_discount`        VARCHAR(50)        DEFAULT NULL COMMENT '参与促销折扣',
    `promotion_conversion_rate` VARCHAR(50)        DEFAULT NULL COMMENT '促销转化率',

    `paid_promotion_days`       VARCHAR(50)        DEFAULT NULL COMMENT '付费推广天数',
    `ad_share`                  VARCHAR(50)        DEFAULT NULL COMMENT '广告份额',

    `conversion_rate`           VARCHAR(50)        DEFAULT NULL COMMENT '成交率',
    `return_cancel_rate`        VARCHAR(50)        DEFAULT NULL COMMENT '退货取消率',

    `avg_price`                 VARCHAR(50)        DEFAULT NULL COMMENT '平均价格',

    `package_weight`            VARCHAR(100)       DEFAULT NULL COMMENT '包装重量',
    `dimensions`                VARCHAR(255)       DEFAULT NULL COMMENT '长宽高',

    `shipping_mode`             VARCHAR(100)       DEFAULT NULL COMMENT '发货模式',

    `competitors`               VARCHAR(100)       DEFAULT NULL COMMENT '跟卖者数量',
    `lowest_competitor_price`   VARCHAR(50)        DEFAULT NULL COMMENT '跟卖最低价',

    `listing_date`              VARCHAR(100)       DEFAULT NULL COMMENT '上架时间',

    `sku`                       VARCHAR(255)       DEFAULT NULL COMMENT 'SKU',

    `source_url`                VARCHAR(500)       DEFAULT NULL COMMENT '采集来源URL',

    `create_time`               TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time`               TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

    PRIMARY KEY (`id`),

    KEY                         `idx_sku` (`sku`),
    KEY                         `idx_brand` (`brand`),
    KEY                         `idx_category` (`category`)
) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci
COMMENT='Ozon商品数据表';