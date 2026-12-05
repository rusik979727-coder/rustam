"""Бұқа бордақылау есептегіші. Мәндерді өзгертіп іске қосыңыз: python3 tools/fattening_calc.py"""

P = dict(
    start_kg=300,          # бастапқы тірі салмақ
    buy_price=1700,        # сатып алу, ₸/кг тірі салмақ
    days=150,              # бордақылау мерзімі
    adg=1.0,               # тәулігіне салмақ қосу, кг
    hay_kg=7, hay_price=40,        # шөп, кг/күн және ₸/кг
    grain_kg=4, grain_price=100,   # жем, кг/күн және ₸/кг
    other_day=20,          # тұз, премикс, ₸/күн
    vet_other=15000,       # ветеринар және басқа шығын, ₸
    dressing=0.55,         # сойыс шығымы
    live_sell=1700,        # тірідей сату, ₸/кг
    carcass_wholesale=3000,  # ұшаны көтерме сату, ₸/кг
    carcass_retail=3300,   # тікелей сату, ₸/кг (Рустамның постындағы баға)
    slaughter_cost=20000,  # сою және тасымал, ₸
)


def calc(p):
    end_kg = p["start_kg"] + p["adg"] * p["days"]
    buy = p["start_kg"] * p["buy_price"]
    feed = p["days"] * (p["hay_kg"] * p["hay_price"] + p["grain_kg"] * p["grain_price"] + p["other_day"])
    cost = buy + feed + p["vet_other"]
    carcass = end_kg * p["dressing"]
    gain_cost = (feed + p["vet_other"]) / (end_kg - p["start_kg"])
    print(f"Соңғы салмақ: {end_kg:.0f} кг | ұша: {carcass:.1f} кг")
    print(f"Сатып алу: {buy:,.0f} ₸ | азық: {feed:,.0f} ₸ | барлық шығын: {cost:,.0f} ₸")
    print(f"1 кг салмақ қосудың құны: {gain_cost:,.0f} ₸")
    for name, rev, extra in [
        ("Тірідей", end_kg * p["live_sell"], 0),
        ("Ұша, көтерме", carcass * p["carcass_wholesale"], p["slaughter_cost"]),
        ("Ұша, тікелей бөлшек", carcass * p["carcass_retail"], p["slaughter_cost"]),
    ]:
        profit = rev - cost - extra
        print(f"{name:22} түсім {rev:>10,.0f} ₸ | пайда {profit:>9,.0f} ₸ | {profit / (cost + extra):.0%}")


if __name__ == "__main__":
    calc(P)
