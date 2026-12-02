"""冒険者試験の戦闘（docs/design/starter.md）を多数回まわし、勝つ割合と残る HP を数える。

設計の数字を確かめるための道具。ゲームの実装ではない（AGENTS.md）。
手順は簡単にしてある：リオは毎ラウンド盾を伏せ、最初の手番で前に出る。
敵は全員リオを狙う。かばう・白紙のカードは使わない。数字は starter.md を見て手で合わせる。

使い方：python3 tools/battle_sim.py [回数]
"""
import random
import sys


def roll2d6():
    return random.randint(1, 6) + random.randint(1, 6)


def run(goblin_speed, start_hp=18):
    units = {
        "rio": dict(side="pc", spd=8, hp=start_hp, c=0),
        "mina": dict(side="pc", spd=6, hp=8, c=0),
        "head": dict(side="e", spd=7, hp=10, c=0, cost=4, dmg=3, ev=8),
        "g1": dict(side="e", spd=goblin_speed, hp=6, c=0, cost=3, dmg=2, ev=7),
        "g2": dict(side="e", spd=goblin_speed, hp=6, c=0, cost=3, dmg=2, ev=7),
    }
    enemies_all = ("head", "g1", "g2")
    first = {k: True for k in units}  # 最初の手番は近づく（1カウント）
    shield = False
    rnd = 0
    while rnd < 10:
        rnd += 1
        for u in units.values():
            if u["hp"] > 0:
                u["c"] += u["spd"]  # 持ち越し（DR-0021）
        shield_ready = True  # 盾はラウンド1回
        while True:
            ready = [k for k, u in units.items() if u["hp"] > 0 and u["c"] >= 1]
            if not ready:
                break
            top = max(units[k]["c"] for k in ready)
            k = sorted((k for k in ready if units[k]["c"] == top),
                       key=lambda k: (units[k]["side"] != "pc", k != "rio"))[0]
            u = units[k]
            enemies = [e for e in enemies_all if units[e]["hp"] > 0]
            if k == "rio":
                if shield_ready and not shield:
                    shield, shield_ready = True, False
                    u["c"] -= 1
                elif first[k]:
                    first[k] = False
                    u["c"] -= 1
                else:
                    t = units[enemies[0]]
                    u["c"] -= 4
                    if roll2d6() + 2 >= t["ev"]:
                        t["hp"] -= 5
            elif k == "mina":
                if first[k]:
                    first[k] = False
                    u["c"] -= 1
                else:
                    u["c"] -= 4
                    units[enemies[0]]["hp"] -= 3
            else:
                if first[k]:
                    first[k] = False
                    u["c"] -= 1
                    continue
                u["c"] -= u["cost"]
                d = u["dmg"]
                if shield:
                    d, shield = max(0, d - 3), False
                units["rio"]["hp"] -= d
                if units["rio"]["hp"] <= 0:
                    return "lose", 0, rnd
            if not [e for e in enemies_all if units[e]["hp"] > 0]:
                return "win", units["rio"]["hp"], rnd
    return "long", units["rio"]["hp"], rnd


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    print("ゴブリンの速さ | 入るときの HP | 勝つ割合 | 勝ったときの HP の平均 | 平均のラウンド | HP 3 以下で勝つ割合")
    for g in (6, 4):
        for hp in (18, 15):
            rs = [run(g, hp) for _ in range(n)]
            w = [r for r in rs if r[0] == "win"]
            print(f"{g} | {hp} | {len(w)/n:.0%} | {sum(r[1] for r in w)/len(w):.1f} | "
                  f"{sum(r[2] for r in w)/len(w):.1f} | {sum(1 for r in w if r[1] <= 3)/n:.0%}")


if __name__ == "__main__":
    main()
