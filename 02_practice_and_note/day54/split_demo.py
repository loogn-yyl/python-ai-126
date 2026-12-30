DOCS = {
    '购书规则': (
        '青柠书店购书规则\n\n'
        '一、配送范围：全国大陆地区均可配送，港澳台及海外暂不支持。偏远地区指新疆、西藏、青海、内蒙古部分地区，以结算页提示为准。\n\n'
        '二、运费标准：单笔订单满 59 元包邮，偏远地区满 99 元包邮；未满包邮门槛收取基础运费 6 元。多笔订单合并发货时按合并后金额计算。\n\n'
        '三、发货时间：现货图书在下单后 24 小时内发出，节假日顺延；预售图书以页面标注的发货时间为准，发货后可在订单详情页查看物流单号。\n\n'
        '四、支付方式：支持微信支付与支付宝，暂不支持货到付款。订单提交后 30 分钟内未支付将自动取消，库存同时释放。\n\n'
        '五、发票说明：发票在订单完成后 3 个工作日内开具，电子发票可在订单详情页下载，抬头与税号提交后不可修改。\n\n'
        '六、价格保护：签收后 7 天内，同一商品若降价，可联系客服申请差价补偿，每个订单限申请一次。'),
    '退换货政策': (
        '退换货政策说明\n\n'
        '一、质量问题：签收后 7 天内，图书出现印刷模糊、装订脱落、缺页错页等质量问题，可申请换货或退款，来回运费由本店承担。\n\n'
        '二、非质量问题：不喜欢、买错了、重复购买等情况，在不影响二次销售的前提下，签收后 7 天内可申请退货，退货运费由买家承担。\n\n'
        '三、不支持退换的情形：已拆封的塑封图书、有明显翻阅或书写痕迹的图书、特价清仓图书、随书附赠的赠品单独退回。\n\n'
        '四、退款时效：收到退货并验收合格后，3 个工作日内原路退回；微信与支付宝到账时间以支付平台为准。\n\n'
        '五、换货时效：换货商品验收后 48 小时内重新发出，如遇缺货可改为退款或等待补货。\n\n'
        '六、申请方式：在订单详情页点击申请售后，上传问题照片与订单号，客服在 24 小时内审核并回复处理方案。'),
    '会员权益': (
        '青柠书店会员权益\n\n'
        '一、普通会员：注册即享，购书 1 元积 1 分，积分可在下单时抵扣现金，100 积分抵 1 元。\n\n'
        '二、银卡会员：累计消费满 500 元升级，积分 1.2 倍，每月赠送一张 5 元无门槛券，生日当月享受 9 折优惠。\n\n'
        '三、金卡会员：累计消费满 2000 元升级，积分 1.5 倍，每月赠送两张 10 元券，生日当月双倍积分，优先参与限量签名本预约。\n\n'
        '四、积分规则：积分在订单完成后到账，退货订单扣除对应积分；积分有效期为 24 个月，过期自动清零。\n\n'
        '五、等级核算：会员等级每年 1 月 1 日重新核算，按上一年度累计消费金额计算，降级后权益自当日起调整。\n\n'
        '六、权益变更：本店保留调整会员权益的权利，调整前 7 天在首页公告，已获得的优惠券在有效期内继续使用。'),
}

def split_text(text, separators, size):
    if len(text) <= size:
        return [text] if text.strip() else []
    sep = separators[0]
    if sep and sep in text:
        parts = text.split(sep)
        chunks, cur = [], ''
        for p in parts:
            add = p + sep if cur else p
            if len(cur) + len(add) <= size:
                cur += add
            else:
                if cur:
                    chunks.append(cur)
                cur = p + sep if len(p) <= size else p
        if cur:
            chunks.append(cur)
        out = []
        for c in chunks:
            if len(c) <= size:
                out.append(c)
            else:
                out.extend(split_text(c, separators[1:], size))
        return out
    return [text[i:i + size] for i in range(0, len(text), size)]

SEPS = ['\n\n', '\n', '。', '；', '，', ' ', '']
if __name__ == '__main__':
    all_lens = []
    for name, text in DOCS.items():
        chunks = split_text(text, SEPS, 150)
        lens = [len(c) for c in chunks]
        all_lens.extend(lens)
        print('%-6s 总字数 %d | 块数 %d | min %d max %d mean %.1f' % (
            name, len(text), len(chunks), min(lens), max(lens), sum(lens) / len(lens)))
    print('合并 9 块，长度直方图（每 50 字一档）:')
    for lo in range(0, 150, 50):
        n = sum(1 for x in all_lens if lo <= x < lo + 50 or (lo == 100 and x == 150))
        print('  %3d-%3d 字: %s %d' % (lo, lo + 50, '#' * n, n))
