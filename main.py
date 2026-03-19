import threading
import os

import bot_anuncios
import bot_downloads
import bot_sorteio_avancado
import bot_verificacao_captcha
import bot_youtube_notificador

TOKEN = os.getenv("DISCORD_TOKEN")

def rodar(bot_module):
    bot_module.client.run(TOKEN)

bots = [
    bot_anuncios,
    bot_downloads,
    bot_sorteio_avancado,
    bot_verificacao_captcha,
    bot_youtube_notificador,
]

threads = []
for bot in bots:
    t = threading.Thread(target=rodar, args=(bot,), daemon=True)
    t.start()
    threads.append(t)

for t in threads:
    t.join()
