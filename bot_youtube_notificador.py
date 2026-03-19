import discord
import feedparser
import asyncio
import json
import os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CANAL_ID = int(os.getenv("CANAL_YOUTUBE_ID", "0"))
YOUTUBE_CHANNEL_ID = os.getenv("YOUTUBE_CHANNEL_ID", "UCxxxxxxxxxxxxxx")
ARQUIVO_CACHE = "ultimo_video.json"

intents = discord.Intents.default()
client = discord.Client(intents=intents)

def get_ultimo_video():
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={YOUTUBE_CHANNEL_ID}"
    feed = feedparser.parse(url)
    if feed.entries:
        video = feed.entries[0]
        return {
            "id": video.yt_videoid,
            "titulo": video.title,
            "link": video.link,
            "thumbnail": f"https://img.youtube.com/vi/{video.yt_videoid}/maxresdefault.jpg"
        }
    return None

def carregar_cache():
    if os.path.exists(ARQUIVO_CACHE):
        with open(ARQUIVO_CACHE, "r") as f:
            return json.load(f)
    return {}

def salvar_cache(video):
    with open(ARQUIVO_CACHE, "w") as f:
        json.dump(video, f)

async def verificar_novo_video():
    await client.wait_until_ready()
    canal = client.get_channel(CANAL_ID)

    while not client.is_closed():
        video = get_ultimo_video()
        cache = carregar_cache()

        if video and video["id"] != cache.get("id"):
            salvar_cache(video)

            embed = discord.Embed(
                title=f"🎬 {video['titulo']}",
                url=video["link"],
                description="Novo vídeo acabou de sair! Vai lá assistir 🔥",
                color=0xFF0000
            )
            embed.set_image(url=video["thumbnail"])
            embed.set_footer(text="YouTube • Clique no título para assistir")

            view = discord.ui.View()
            view.add_item(discord.ui.Button(
                label="▶ Assistir agora",
                url=video["link"],
                style=discord.ButtonStyle.link
            ))

            await canal.send(
                content="@everyone 🚨 **Novo vídeo no canal!**",
                embed=embed,
                view=view
            )

        await asyncio.sleep(300)

@client.event
async def on_ready():
    print(f"Bot online como {client.user}")
    client.loop.create_task(verificar_novo_video())


