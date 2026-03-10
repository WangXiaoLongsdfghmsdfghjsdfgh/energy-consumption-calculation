def calculate_total_vehicles(ev: int, gas: int, fuel: int, hydrogen: int, phev: int) -> int:
    """
    计算多能源类型的运营总车辆数
    :param ev: 纯电车辆数(辆)
    :param gas: 气驱车辆数(辆)
    :param fuel: 燃油车辆数(辆)
    :param hydrogen: 氢燃料车辆数(辆)
    :param phev: 插电混车辆数(辆)
    :return: 总车辆数(辆)
    """
    # 校验参数为非负整数
    for param in [ev, gas, fuel, hydrogen, phev]:
        if not isinstance(param, int) or param < 0:
            raise ValueError("车辆数必须为非负整数")
    return ev + gas + fuel + hydrogen + phev


def calculate_operation_mileage(route_plans: list) -> tuple[int, float]:
    """
    计算计划运营班次和计划总行驶里程(考虑往返，里程=班次数×线路长度×2)
    :param route_plans: 各线路计划信息，列表内每个元素为(线路计划班次数, 线路长度(公里))
    :return: (总运营班次, 计划总行驶里程(公里))
    """
    total_shifts = 0
    total_mileage = 0.0
    for shifts, length in route_plans:
        if shifts < 0 or length < 0:
            raise ValueError("班次数和线路长度必须为非负数")
        total_shifts += shifts
        total_mileage += shifts * length * 2
    return total_shifts, total_mileage


def calculate_electric_consumption(hist_kwh_per_km: float, plan_mileage: float, weather_road_correction: float,
                                   last_week_actual_kwh: float = None) -> dict:
    """
    测算电能消耗及变化率
    :param hist_kwh_per_km: 历史同期平均每公里电耗(kWh/公里)
    :param plan_mileage: 今日计划总里程(公里)
    :param weather_road_correction: 天气/路况修正系数
    :param last_week_actual_kwh: 上周同日实际电耗(kWh)，不传则不计算变化率
    :return: 包含预测电耗、变化率的字典
    """
    # 基础参数校验
    for param in [hist_kwh_per_km, plan_mileage, weather_road_correction]:
        if param < 0:
            raise ValueError("电耗基础参数不能为负数")
    predict_kwh = hist_kwh_per_km * plan_mileage * weather_road_correction
    result = {"预测电耗(kWh)": round(predict_kwh, 2)}
    # 计算变化率（避免除零错误）
    if last_week_actual_kwh is not None:
        if last_week_actual_kwh == 0:
            raise ZeroDivisionError("上周同日实际电耗不能为0，无法计算变化率")
        change_rate = (predict_kwh - last_week_actual_kwh) / last_week_actual_kwh * 100
        result["电耗变化率(%)"] = round(change_rate, 2)
    return result


def calculate_gas_consumption(hist_m3_per_km: float, plan_mileage: float, load_correction: float,
                              last_week_actual_m3: float = None) -> dict:
    """
    测算气体(LNG/CNG)消耗及变化率
    :param hist_m3_per_km: 历史同期平均每公里气耗(m³/公里)
    :param plan_mileage: 今日计划总里程(公里)
    :param load_correction: 车辆负载修正系数
    :param last_week_actual_m3: 上周同日实际气耗(m³)，不传则不计算变化率
    :return: 包含预测气耗、变化率的字典
    """
    for param in [hist_m3_per_km, plan_mileage, load_correction]:
        if param < 0:
            raise ValueError("气耗基础参数不能为负数")
    predict_m3 = hist_m3_per_km * plan_mileage * load_correction
    result = {"预测气耗(m³)": round(predict_m3, 2)}
    if last_week_actual_m3 is not None:
        if last_week_actual_m3 == 0:
            raise ZeroDivisionError("上周同日实际气耗不能为0，无法计算变化率")
        change_rate = (predict_m3 - last_week_actual_m3) / last_week_actual_m3 * 100
        result["气耗变化率(%)"] = round(change_rate, 2)
    return result


def calculate_fuel_consumption(hist_l_per_km: float, plan_mileage: float, road_correction: float,
                               last_week_actual_l: float = None) -> dict:
    """
    测算燃油消耗及变化率
    :param hist_l_per_km: 历史同期平均每公里油耗(L/公里)
    :param plan_mileage: 今日计划总里程(公里)
    :param road_correction: 路况修正系数
    :param last_week_actual_l: 上周同日实际油耗(L)，不传则不计算变化率
    :return: 包含预测油耗、变化率的字典
    """
    for param in [hist_l_per_km, plan_mileage, road_correction]:
        if param < 0:
            raise ValueError("油耗基础参数不能为负数")
    predict_l = hist_l_per_km * plan_mileage * road_correction
    result = {"预测油耗(L)": round(predict_l, 2)}
    if last_week_actual_l is not None:
        if last_week_actual_l == 0:
            raise ZeroDivisionError("上周同日实际油耗不能为0，无法计算变化率")
        change_rate = (predict_l - last_week_actual_l) / last_week_actual_l * 100
        result["油耗变化率(%)"] = round(change_rate, 2)
    return result


def calculate_hydrogen_consumption(hist_h2_per_km: float, plan_mileage: float, load_correction: float,
                                   last_week_actual_h2: float = None) -> dict:
    """
    测算氢燃料消耗及变化率
    :param hist_h2_per_km: 历史同期平均每公里氢耗(m³/公里)
    :param plan_mileage: 今日计划总里程(公里)
    :param load_correction: 车辆负载修正系数
    :param last_week_actual_h2: 上周同日实际氢耗(m³)，不传则不计算变化率
    :return: 包含预测氢耗、变化率的字典
    """
    for param in [hist_h2_per_km, plan_mileage, load_correction]:
        if param < 0:
            raise ValueError("氢耗基础参数不能为负数")
    predict_h2 = hist_h2_per_km * plan_mileage * load_correction
    result = {"预测氢耗(m³)": round(predict_h2, 2)}
    if last_week_actual_h2 is not None:
        if last_week_actual_h2 == 0:
            raise ZeroDivisionError("上周同日实际氢耗不能为0，无法计算变化率")
        change_rate = (predict_h2 - last_week_actual_h2) / last_week_actual_h2 * 100
        result["氢耗变化率(%)"] = round(change_rate, 2)
    return result
