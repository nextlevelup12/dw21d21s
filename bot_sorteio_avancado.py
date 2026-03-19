import discord
from discord import app_commands
from datetime import datetime
import asyncio
import random
import json
import os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CANAL_ANUNCIOS_ID = int(os.getenv("CANAL_ANUNCIOS_ID", "0"))

ARQUIVO_SORTEIOS = "sorteios.json"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

class BotSorteio(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        self.loop.create_task(verificar_sorteios())

client = BotSorteio()

def carregar_sorteios():
    if os.path.exists(ARQUIVO_SORTEIOS):
        with open(ARQUIVO_SORTEIOS, "r") as f:
            return json.load(f)
    return {}

def salvar_sorteios(dados):
    with open(ARQUIVO_SORTEIOS, "w") as f:
        json.dump(dados, f, indent=2)

def montar_embed(premio, descricao, ganhadores, encerra_em, participantes, encerrado=False):
    total = len(participantes)
    cor = 0x87898c if encerrado else 0xFF73FA
    status = "🔒 Encerrado" if encerrado else "✅ Aberto"
    titulo = f"🎉  SORTEIO {'ENCERRADO' if encerrado else '—'} {premio}"

    embed = discord.Embed(title=titulo, color=cor, timestamp=datetime.now())
    embed.set_author(name="🎊 Sorteio — Todos têm chances iguais!")

    if descricao:
        embed.description = descricao

    embed.add_field(name="🎁 Prêmio",       value=premio,                    inline=False)
    embed.add_field(name="🏆 Ganhadores",    value=f"{ganhadores} pessoa(s)", inline=True)
    embed.add_field(name="👥 Participando",  value=f"{total} pessoa(s)",      inline=True)
    embed.add_field(name="🔔 Status",        value=status,                    inline=True)
    embed.add_field(name="⏰ Encerra em",    value=encerra_em,                inline=False)
    embed.add_field(
        name="⚖️ Fairness",
        value="Sorteio 100% aleatório — todos têm a mesma chance independente de cargo ou tempo no servidor.",
        inline=False
    )
    embed.set_footer(text="Clique para participar • Boa sorte a todos!")
    return embed

class SorteioView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎉  Participar!", style=discord.ButtonStyle.blurple, custom_id="entrar_sorteio")
    async def participar(self, interaction: discord.Interaction, button: discord.ui.Button):
        dados = carregar_sorteios()
        msg_id = str(interaction.message.id)

        if msg_id not in dados:
            await interaction.response.send_message("❌ Sorteio não encontrado.", ephemeral=True)
            return

        sorteio = dados[msg_id]

        if sorteio["encerrado"]:
            await interaction.response.send_message("🔒 Este sorteio já foi encerrado!", ephemeral=True)
            return

        user_id = str(interaction.user.id)

        if user_id in sorteio["participantes"]:
            sorteio["participantes"].remove(user_id)
            salvar_sorteios(dados)
            await interaction.message.edit(embed=montar_embed(
                sorteio["premio"], sorteio.get("descricao",""),
                sorteio["ganhadores"], sorteio["encerra_em"],
                sorteio["participantes"], sorteio["encerrado"]
            ))
            await interaction.response.send_message("😢 Você saiu do sorteio.", ephemeral=True)
        else:
            sorteio["participantes"].append(user_id)
            salvar_sorteios(dados)
            await interaction.message.edit(embed=montar_embed(
                sorteio["premio"], sorteio.get("descricao",""),
                sorteio["ganhadores"], sorteio["encerra_em"],
                sorteio["participantes"], sorteio["encerrado"]
            ))
            await interaction.response.send_message(
                f"🎉 Você entrou no sorteio de **{sorteio['premio']}**!\n"
                f"⚖️ Todos têm a mesma chance — boa sorte!",
                ephemeral=True
            )

    @discord.ui.button(label="👥  Participantes", style=discord.ButtonStyle.gray, custom_id="ver_part_sorteio")
    async def ver_participantes(self, interaction: discord.Interaction, button: discord.ui.Button):
        dados = carregar_sorteios()
        sorteio = dados.get(str(interaction.message.id), {})
        participantes = sorteio.get("participantes", [])

        if not participantes:
            await interaction.response.send_message("👥 Nenhum participante ainda.", ephemeral=True)
            return

        lista = "\n".join([f"• <@{uid}>" for uid in participantes[:20]])
        if len(participantes) > 20:
            lista += f"\n*...e mais {len(participantes)-20} pessoa(s)*"

        await interaction.response.send_message(
            f"👥 **{len(participantes)} participante(s):**\n{lista}",
            ephemeral=True
        )

    @discord.ui.button(label="🎲  Minha chance", style=discord.ButtonStyle.gray, custom_id="chance_sorteio")
    async def minha_chance(self, interaction: discord.Interaction, button: discord.ui.Button):
        dados = carregar_sorteios()
        sorteio = dados.get(str(interaction.message.id), {})
        participantes = sorteio.get("participantes", [])
        total = len(participantes)
        user_id = str(interaction.user.id)

        if user_id not in participantes:
            await interaction.response.send_message(
                "⚠️ Você ainda não está participando!", ephemeral=True
            )
            return

        ganhadores = sorteio.get("ganhadores", 1)
        chance = round((ganhadores / total) * 100, 1) if total > 0 else 0

        await interaction.response.send_message(
            f"🎲 **Suas chances:**\n"
            f"👥 Participantes: **{total}**\n"
            f"🏆 Vagas de ganhador: **{ganhadores}**\n"
            f"📊 Sua chance: **{chance}%**\n"
            f"⚖️ Igual à de todos os outros!",
            ephemeral=True
        )

@client.tree.command(name="sorteio", description="Cria um sorteio justo — todos com chances iguais")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(
    premio="O que será sorteado",
    ganhadores="Quantas pessoas vão ganhar",
    dia="Dia do encerramento (ex: 25/12/2024)",
    hora="Hora do encerramento (ex: 20:00)",
    descricao="Descrição extra (opcional)"
)
async def sorteio(interaction, premio: str, ganhadores: int, dia: str, hora: str, descricao: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    encerra_em = f"{dia} às {hora}"

    embed = montar_embed(
        premio=premio, descricao=descricao,
        ganhadores=ganhadores, encerra_em=encerra_em,
        participantes=[], encerrado=False
    )

    view = SorteioView()
    msg = await canal.send(
        content="🎊 **@everyone** Sorteio rolando! Participe agora!",
        embed=embed, view=view
    )

    dados = carregar_sorteios()
    dados[str(msg.id)] = {
        "premio": premio, "descricao": descricao,
        "ganhadores": ganhadores, "encerra_em": encerra_em,
        "dia": dia, "hora": hora,
        "canal_id": CANAL_ANUNCIOS_ID,
        "participantes": [], "encerrado": False
    }
    salvar_sorteios(dados)
    await interaction.response.send_message(f"✅ Sorteio criado! Encerra em {encerra_em}", ephemeral=True)

async def verificar_sorteios():
    await client.wait_until_ready()
    while not client.is_closed():
        dados = carregar_sorteios()
        for msg_id, sorteio in dados.items():
            if sorteio["encerrado"]:
                continue
            try:
                encerra = datetime.strptime(f"{sorteio['dia']} {sorteio['hora']}", "%d/%m/%Y %H:%M")
            except:
                continue

            if datetime.now() >= encerra:
                canal = client.get_channel(sorteio["canal_id"])
                participantes = sorteio["participantes"]

                if not participantes:
                    await canal.send(f"😢 O sorteio de **{sorteio['premio']}** encerrou sem participantes.")
                else:
                    qtd = min(sorteio["ganhadores"], len(participantes))
                    # Sorteio puro — random.sample = todos com mesma chance
                    ganhadores = random.sample(participantes, qtd)
                    mencoes = " ".join([f"<@{uid}>" for uid in ganhadores])

                    embed_resultado = discord.Embed(
                        title=f"🏆 Resultado — {sorteio['premio']}",
                        description=f"🎊 Parabéns aos ganhadores!\n\n{mencoes}",
                        color=0xFFD700,
                        timestamp=datetime.now()
                    )
                    embed_resultado.add_field(name="👥 Participantes", value=str(len(participantes)), inline=True)
                    embed_resultado.add_field(name="🏆 Ganhadores",    value=str(qtd),               inline=True)
                    embed_resultado.set_footer(text="⚖️ Sorteio 100% aleatório e justo")

                    await canal.send(content="🎊 **@everyone**", embed=embed_resultado)

                sorteio["encerrado"] = True
                salvar_sorteios(dados)

                try:
                    msg = await canal.fetch_message(int(msg_id))
                    await msg.edit(embed=montar_embed(
                        sorteio["premio"], sorteio.get("descricao",""),
                        sorteio["ganhadores"], sorteio["encerra_em"],
                        sorteio["participantes"], encerrado=True
                    ), view=None)
                except:
                    pass

        await asyncio.sleep(30)

@client.event
async def on_ready():
    client.add_view(SorteioView())
    print(f"✅ Bot online como {client.user}")

