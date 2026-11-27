import asyncio
from os import environ
import numpy as np
from dotenv import load_dotenv
from scipy.optimize import linprog

from poke_env import AccountConfiguration, ShowdownServerConfiguration
from poke_env.battle import MoveCategory, Status
from poke_env.player import Player

def boost_multiplier(stage: int) -> float:
    return (2 + stage) / 2 if stage >= 0 else 2 / (2 - stage)
def is_own(pkmn) -> bool:
    return bool(pkmn.stats and pkmn.stats.get("atk"))
def stat(pkmn, key: str) -> float:
    if is_own(pkmn):
        val = pkmn.stats[key]
    else:
        val = int((2 * pkmn.base_stats[key] * 31 + 21) * pkmn.level / 100) + 5
    return val * boost_multiplier(pkmn.boosts.get(key, 0))
def max_hp(pkmn) -> float:
    if is_own(pkmn):
        return pkmn.max_hp
    else:
        return int((2 * pkmn.base_stats["hp"] + 52) * pkmn.level / 100) + pkmn.level + 10
def damage_fraction(move, attacker, defender) -> float:
    if move.category == MoveCategory.STATUS or move.base_power == 0:
        return 0.0
    phy = move.category == MoveCategory.PHYSICAL
    atk = stat(attacker, "atk" if phy else "spa")
    dfn = stat(defender, "def" if phy else "spd")
    damage = ((2 * attacker.level / 5 + 2) * move.base_power * atk / dfn) / 50 + 2
    damage *= 0.925
    damage *= 1.5 if move.type in attacker.types else 1.0
    damage *= defender.damage_multiplier(move)

    if phy and attacker.status == Status.BRN:
        damage *= 0.5
    damage *= move.expected_hits * move.accuracy
    return damage / max_hp(defender)

def generic_stab_fraction(attacker, defender, ptype) -> float:
    a = max(stat(attacker, "atk"), stat(attacker, "spa"))
    d = (stat(defender, "def") + stat(defender, "spd")) / 2
    bp = 80 * 1.5 * defender.damage_multiplier(ptype)
    damage = (((2 * attacker.level / 5 + 2) * bp * a / d) / 50 + 2) * 0.925
    return damage / max_hp(defender)

def solve_matrix_game(A: np.ndarray) -> np.ndarray:
    n, m = A.shape
    c = np.zeros(n + 1)
    c[-1] = -1.0
    
    A_ub = np.hstack([-A.T, np.ones((m, 1))])
    b_ub = np.zeros(m)
    A_eq = np.hstack([np.ones((1, n)), np.zeros((1, 1))])
    b_eq = np.array([1.0])

    bounds = [(0, 1)] * n + [(None, None)]
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")

    if not res.success:
        x = np.zeros(n)
        x[int(np.argmax(A.min(axis=1)))] = 1.0
        return x
    x = np.clip(res.x[:n], 0, None)
    return x / x.sum()

SWITCH_COST = 0.05
KO_BONUS = 0.5

class HybridBot(Player):
    def my_actions(self, battle, me):
        acts = []
        for i in battle.available_moves:
            acts.append({"kind": "move", "order": i, "priority": i.priority, "damage": lambda target, i=i: damage_fraction(i, me, target)})
        for i in battle.available_switches:
            acts.append({"kind": "switch", "order": i, "pkmn": i})
        return acts

    def opponent_actions(self, battle, me, opponent):
        acts = []
        for i in opponent.moves.values():
            acts.append({"kind": "move", "priority": i.priority, "damage": lambda target, i=i: damage_fraction(i, opponent, target)})
        if len(opponent.moves) < 4:
            for j in opponent.types:
                if j is None:
                    continue
                acts.append({"kind": "move", "priority": 0, "damage": lambda target, j=j: generic_stab_fraction(opponent, target, j)})

        for j in battle.opponent_team.values():
            if not j.active and not j.fainted:
                acts.append({"kind": "switch", "pkmn": j})
        return acts

    def payoff(self, a, b, me, opp) -> float:
            if a["kind"] == "switch":
                if b["kind"] == "switch":
                    return -SWITCH_COST
                s = a["pkmn"]
                hp = s.current_hp_fraction
                taken = min(b["damage"](s), hp)
                v = -taken - SWITCH_COST
                if taken >= hp:
                    v -= KO_BONUS
                return v
            
            if b["kind"] == "switch":
                t = b["pkmn"]
                hp = t.current_hp_fraction
                dealt = min(a["damage"](t), hp)
                return dealt + (KO_BONUS if dealt >= hp else 0.0)

            # both attack: priority first, then speed
            my_hp, opp_hp = me.current_hp_fraction, opp.current_hp_fraction
            my_d, op_d = a["damage"](opp), b["damage"](me)
            i_go_first = (a["priority"], stat(me, "spe")) > (b["priority"], stat(opp, "spe"))
            if i_go_first:
                dealt = min(my_d, opp_hp)
                taken = 0.0 if dealt >= opp_hp else min(op_d, my_hp)
            else:
                taken = min(op_d, my_hp)
                dealt = 0.0 if taken >= my_hp else min(my_d, opp_hp)
            v = dealt - taken
            if dealt >= opp_hp:
                v += KO_BONUS
            if taken >= my_hp:
                v -= KO_BONUS
            return v

        # ----- forced switch (our pkmn fainted: opponent does not act) -----

    def choose_forced_switch(self, battle):
        opp = battle.opponent_active_pokemon

        def matchup(s):
            if opp is None:
                return 0.0
            offense = max((damage_fraction(m, s, opp) for m in s.moves.values()), default=0.0)
            defense = max(
                [damage_fraction(m, opp, s) for m in opp.moves.values()]
                + [generic_stab_fraction(opp, s, t) for t in opp.types if t is not None]
            )
            return offense - defense
        return self.create_order(max(battle.available_switches, key=matchup))

    def choose_move(self, battle):
        if battle.force_switch and battle.available_switches:
            return self.choose_forced_switch(battle)
        me, opp = battle.active_pokemon, battle.opponent_active_pokemon
        if me is None or opp is None:
            return self.choose_random_move(battle)

        mine = self.my_actions(battle, me)
        theirs = self.opponent_actions(battle, me, opp)
        if not mine or not theirs:
            return self.choose_random_move(battle)

        A = np.array([[self.payoff(a, b, me, opp) for b in theirs] for a in mine])
        strategy = solve_matrix_game(A)

        choice = mine[int(np.random.choice(len(mine), p=strategy))]
        return self.create_order(choice["order"])


async def main(username: str):
    load_dotenv()
    bot = HybridBot(account_configuration=AccountConfiguration(environ["BOT_USERNAME"], environ["BOT_PASSWORD"]), server_configuration=ShowdownServerConfiguration, battle_format="gen9randombattle")
    await bot.send_challenges(username, n_challenges=1)


if __name__ == "__main__":
    print("[STARTING MIXED STRATEGY BOT]")
    x = input("Enter the username to challenge: ").strip()
    print(f"- Challenge sent to @{x}.")
    asyncio.run(main(x))
    print("- Battle Completed!")
