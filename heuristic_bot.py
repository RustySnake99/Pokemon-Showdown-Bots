import asyncio
from poke_env.player import Player
from poke_env import AccountConfiguration, ShowdownServerConfiguration
from dotenv import load_dotenv
from os import environ

class HeuristicBot(Player):
    switch_threshold = 40

    def score_move(self, move, user, opponent):
        score = move.base_power
        score *= opponent.damage_multiplier(move)
        score *= move.accuracy
        if move.type in user.types:
            score *= 1.5
        return score
    def is_threat_to(self, user_pkmn, opp_pkmn):
        opp_types = [t for t in opp_pkmn.types if t is not None]
        return max(user_pkmn.damage_multiplier(t) for t in opp_types)
    def choose_move(self, battle):
        user = battle.active_pokemon
        opponent = battle.opponent_active_pokemon
        best_move, best_score = None, 0

        for i in battle.available_moves:
            s = self.score_move(i, user, opponent)
            if s > best_score:
                best_move, best_score = i, s

        if battle.available_switches and best_score < self.switch_threshold:
            current_threat = self.is_threat_to(user, opponent)
            best_switch = min(battle.available_switches, key=lambda m: self.is_threat_to(m, opponent))

            if self.is_threat_to(best_switch, opponent) < current_threat:
                return self.create_order(best_switch)
        if best_move is not None:
            return self.create_order(best_move)
        return self.choose_random_move(battle)

async def main(username: str):
    load_dotenv()
    bot = HeuristicBot(account_configuration=AccountConfiguration(environ["BOT_USERNAME"], environ["BOT_PASSWORD"]),
                          server_configuration=ShowdownServerConfiguration, battle_format="gen9randombattle")
    await bot.send_challenges(username, n_challenges=1)

if __name__ == "__main__":
    print("[STARTING HEURISTIC BOT]")
    x = input("Enter the username to challenge: ").strip()
    print(f"- Challenge sent to @{x}.")
    asyncio.run(main(x))
    print("- Battle Completed!")