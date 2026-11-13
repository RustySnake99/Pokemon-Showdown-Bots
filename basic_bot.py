import asyncio
from poke_env.player import Player
from poke_env import AccountConfiguration, ShowdownServerConfiguration
from dotenv import load_dotenv
from os import environ

class MaxDamagePlayer(Player):
    def choose_move(self, battle):
        if battle.available_moves:
            best = max(battle.available_moves, key=lambda m: m.base_power)
            return self.create_order(best)
        return self.choose_random_move(battle)

async def main(username: str):
    load_dotenv()
    bot = MaxDamagePlayer(account_configuration=AccountConfiguration(environ["BOT_USERNAME"], environ["BOT_PASSWORD"]), server_configuration=ShowdownServerConfiguration, battle_format="gen9randombattle")
    await bot.send_challenges(username, n_challenges=1)

if __name__ == "__main__":
    print("[STARING RANDOM CHOICE BOT]")
    x = input("Enter the username to challenge: ").strip()
    print(f"- Challenge sent to @{x}.")
    asyncio.run(main(x))
    print("- Battle Completed!")