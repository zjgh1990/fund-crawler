from decimal import Decimal, ROUND_HALF_UP


def format_two_scale_of_float(num):
    # 将 float 转为 string 再转 Decimal 以避免初始精度丢失
    decimal_num = Decimal(str(num))

    # ROUND_HALF_UP 就是我们要的“四舍五入”
    result = decimal_num.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)

    # print(result)  # 输出: 3.14
    # print(type(result))  # <class 'decimal.Decimal'>

    return float(result)