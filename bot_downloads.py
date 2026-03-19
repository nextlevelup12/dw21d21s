import discord
import asyncio
import os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CANAL_ID = int(os.getenv("CANAL_DOWNLOADS_ID", "0"))

SOFTWARES = [
    {
        "nome": "Emulador Bluestaks",
        "descricao": "Emulador",
        "versao": "5.9",
        "categoria": "Utilitário",
        "sistema": "Windows",
        "link": "https://www.mediafire.com/file/04w9nbtvn5w4lgn/Bluestacks+5.9+wLnX.rar/file",
        "imagem": ""
    },
    {
        "nome": "Painel Cyclone",
        "descricao": "Painel Cyclone Atulizado",
        "versao": "1.0",
        "categoria": "Outros",
        "sistema": "Windows",
        "link": "https://code.visualstudio.com/",
        "imagem": ""
    },
]

intents = discord.Intents.default()
client = discord.Client(intents=intents)

CORES = {
    "Utilitário":      0x5865F2,
    "Segurança":       0xED4245,
    "Edição":          0xFEE75C,
    "Desenvolvimento": 0x57F287,
    "Outros":          0x87898c
}

def montar_embed(soft):
    cor = CORES.get(soft.get("categoria", "Outros"), 0x87898c)
    embed = discord.Embed(
        title=f"💿  {soft['nome']}",
        description=soft.get("descricao", ""),
        color=cor
    )
    embed.add_field(name="📦 Versão",     value=soft.get("versao", "N/A"),       inline=True)
    embed.add_field(name="🏷️ Categoria",  value=soft.get("categoria", "Outros"), inline=True)
    embed.add_field(name="💻 Sistema",    value=soft.get("sistema", "Windows"),  inline=True)
    embed.add_field(name="📥 Download",   value=f"[**Clique aqui para baixar**]({soft['link']})", inline=False)
    if soft.get("imagem"):
        embed.set_thumbnail(url=soft["imagem"])
    embed.set_footer(text="✅ Verificado pelo servidor • Baixe com segurança")
    return embed

@client.event
async def on_ready():
    print(f"✅ Bot online como {client.user}")
    canal = client.get_channel(CANAL_ID)

    async for msg in canal.history(limit=50):
        if msg.author == client.user:
            await msg.delete()

    await canal.send(
        "## 📂  Central de Downloads\n"
        "Todos os softwares abaixo foram verificados e são seguros para baixar.\n"
        "─────────────────────────────"
    )

    for soft in SOFTWARES:
        embed = montar_embed(soft)
        view = discord.ui.View()
        view.add_item(discord.ui.Button(
            label="📥  Baixar agora",
            url=soft["link"],
            style=discord.ButtonStyle.link
        ))
        await canal.send(embed=embed, view=view)

    await canal.send("─────────────────────────────\n*Atualizado automaticamente pelo bot.*")


