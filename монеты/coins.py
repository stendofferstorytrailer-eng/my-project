"""Расстановка монет."""

import math

from настройки.config import GROUND_Y


def build_coins(ground, logs, lv):
    coins = []
    for rx, rw in lv["rivers"]:
        if any(rx <= l.centerx <= rx + rw for l in logs):
            continue
        n = 5 if rw >= 150 else 3
        for i in range(n):
            k = (i + 1) / (n + 1)
            coins.append([rx + rw * k, GROUND_Y - 60 - 80 * math.sin(math.pi * k), False])
    for l in logs:
        coins.append([l.centerx, l.top - 40, False])
    for g in ground:
        if g.left == 0:
            continue
        mid = g.left + g.width / 2
        for k in (-1, 0, 1):
            coins.append([mid + k * 40, GROUND_Y - 40, False])
    return coins
