"""
Скрипт для автоматизированного расчёта ТЭО проекта SecureTrust Container
Модели: COCOMO II, Путмана, Рэлея
Автор: Зайцева П.В.
"""

# Исходные данные
KSLOC = 1.8                     # Размер программы в тысячах строк кода
COCOMO_A = 2.94                 # Коэффициент A для COCOMO II
COCOMO_B = 1.0                  # Степенной коэффициент (согласовано с разделом 6.3)

# Коэффициенты EAF (из таблицы 9 отчёта)
EAF_factors = {
    "PERS": 0.83,
    "RCPX": 1.91,
    "RUSE": 1.07,
    "PDIF": 1.29,
    "PREX": 0.87,
    "FCIL": 0.87,
    "SCED": 1.3
}


def calculate_eaf(factors):
    """Расчёт общего коэффициента трудоёмкости EAF"""
    eaf = 1.0
    for value in factors.values():
        eaf *= value
    return eaf


def calculate_cocomo(KSLOC, A, B, EAF):
    """Расчёт трудоёмкости по модели COCOMO II"""
    PM_nominal = A * (KSLOC ** B)
    PM_adjusted = PM_nominal * EAF
    return {
        "PM_nominal": round(PM_nominal, 2),
        "PM_adjusted": round(PM_adjusted, 2),
        "EAF": round(EAF, 2)
    }


def calculate_putman(size, productivity, time, B):
    """Расчёт по модели Путмана (калиброванной)"""
    time_power = time ** 4.3
    denominator = productivity * time_power
    if denominator == 0:
        return float('inf')
    effort_unscaled = (size / denominator) ** 3
    return effort_unscaled * B


def calculate_rayleigh(PM_adjusted_months, total_months=3):
    """
    Распределение усилий по месяцам (модель Рэлея)
    PM_adjusted_months — трудоёмкость в человеко-месяцах
    """
    distribution = [0.15, 0.50, 0.35]
    person_hours = PM_adjusted_months * 140   # 140 часов в человеко-месяце
    return [person_hours * d for d in distribution]


def main():
    print("=" * 60)
    print(" ТЕХНИКО-ЭКОНОМИЧЕСКОЕ ОБОСНОВАНИЕ")
    print(" SecureTrust Container (УБИ.021)")
    print("=" * 60)

    # 1. Расчёт COCOMO II
    eaf = calculate_eaf(EAF_factors)
    cocomo = calculate_cocomo(KSLOC, COCOMO_A, COCOMO_B, eaf)

    print(f"\n1. ОЦЕНКА ПО МОДЕЛИ COCOMO II")
    print(f"   Размер программы: {KSLOC} KSLOC")
    print(f"   Коэффициент EAF: {cocomo['EAF']}")
    print(f"   Номинальные усилия: {cocomo['PM_nominal']} чел.-мес")
    print(f"   Скорректированные усилия: {cocomo['PM_adjusted']} чел.-мес")

    # 2. Расчёт затрат на персонал (из таблиц 6-7, а не по COCOMO)
    # ФОТ по штатному расписанию: 330 000 руб
    # Налоги 30%: 99 000 руб
    labor_cost = 330_000
    taxes = 99_000
    total_labor = labor_cost + taxes   # = 429 000 руб

    print(f"\n2. РАСЧЁТ ЗАТРАТ НА ПЕРСОНАЛ (по штатному расписанию)")
    print(f"   ФОТ (зарплата): {labor_cost:,} руб")
    print(f"   Налоги (30%): {taxes:,} руб")
    print(f"   ИТОГО: {total_labor:,} руб")

    # 3. Прочие расходы (из таблиц 2-5)
    hardware_cost = 135_000
    software_cost = 0
    maintenance_cost = 5_000
    training_cost = 23_000

    total_cost = total_labor + hardware_cost + software_cost + maintenance_cost + training_cost

    print(f"\n3. ОБЩАЯ СМЕТА ЗАТРАТ")
    print(f"   Аппаратные средства: {hardware_cost:,} руб")
    print(f"   Программное обеспечение: {software_cost} руб")
    print(f"   Обслуживание: {maintenance_cost:,} руб")
    print(f"   Обучение: {training_cost:,} руб")
    print(f"   Персонал с налогами: {total_labor:,} руб")
    print(f"   ИТОГО: {total_cost:,.0f} руб")

    # 4. Модель Путмана (калиброванная)
    # Для малых проектов используем B = 1 (как в разделе 7)
    putman_effort = calculate_putman(size=1800, productivity=500, time=0.5, B=1)
    print(f"\n4. МОДЕЛЬ ПУТМАНА (калиброванная, B=1)")
    print(f"   Усилия: {putman_effort:,.0f} чел.-лет")
    print(f"   (Применимость модели ограничена для проектов < 2 KSLOC)")

    # 5. Модель Рэлея (распределение по месяцам)
    rayleigh_hours = calculate_rayleigh(cocomo['PM_adjusted'], total_months=3)
    print(f"\n5. РАСПРЕДЕЛЕНИЕ ПО МЕСЯЦАМ (модель Рэлея)")
    for i, hours in enumerate(rayleigh_hours, 1):
        print(f"   Месяц {i}: {hours:.0f} чел.-ч")
    print(f"   Пик трудоёмкости: 2-й месяц ({rayleigh_hours[1]:.0f} чел.-ч)")

    print("\n" + "=" * 60)
    print(" РАСЧЁТ ЗАВЕРШЁН")
    print("=" * 60)


if __name__ == "__main__":
    main()
