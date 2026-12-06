"""Расчет контрольного примера с журналом"""

import argparse
import json
from pathlib import Path
from time import perf_counter

from app.src.bellman import Day, solve_bellman
from app.src.lagrange import allocate_water
from app.src.model import Crop, remaining_water


def main():
    parser = argparse.ArgumentParser(description="Расчет плана полива по данным JSON")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        stock, loss = data["initial_water"], data["hot_day_loss"]
        remaining_water(stock, 0, loss)
        days = [Day(**day) for day in data["days"]]
        if not days:
            raise ValueError("Нужен хотя бы один день")
        crops = tuple(Crop(**data["crops"][name]) for name in ("tomato", "basil"))
        allocations = [allocate_water(q, *crops) for q in range(stock + 1)]
        for criterion in ("expected", "guaranteed"):
            start = perf_counter()
            plan = solve_bellman(stock, days, loss, lambda q: allocations[q][2], criterion=criterion)
            print(f"Критерий: {criterion}")
            for (day, water), decision in sorted(plan.items()):
                q = decision.daily_water
                tomato, basil, harvest = allocations[q]
                valid = 0 <= q <= water and min(tomato, basil) >= 0 and abs(tomato + basil - q) < 1e-9
                minimum = harvest + 1e-12 >= days[day].min_harvest
                print(f"День {day + 1}, запас {water}, расход {q}, томаты {tomato:.6g}, базилик {basil:.6g}, "
                      f"урожай {harvest:.6g}, допустимость {valid}, минимум {minimum}, "
                      f"оценка дней {decision.successful_days:.6g}, остаток {decision.checkpoint_water:.6g}")
            candidates = len(days) * (stock + 1) * (stock + 2) // 2
            print(f"Проверено расходов по всем состояниям: {candidates}. Время расчета: {perf_counter() - start:.6f} с")
    except (OSError, TypeError, KeyError, ValueError) as error:
        parser.exit(2, f"Ошибка исходных данных: {error}\n")
    print(f"Общее время: {perf_counter() - started:.6f} с")


if __name__ == "__main__":
    main()
