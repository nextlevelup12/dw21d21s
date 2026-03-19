import discord
from discord import app_commands
from datetime import datetime
import os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CANAL_ANUNCIOS_ID = int(os.getenv("CANAL_ANUNCIOS_ID", "1464100692250726432"))

intents = discord.Intents.default()
intents.message_content = True

class BotAnuncios(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

client = BotAnuncios()

# ── NOVIDADE ──
@client.tree.command(name="novidade", description="Anuncia uma novidade do servidor")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(titulo="Título da novidade", descricao="Descrição completa", imagem="URL de imagem (opcional)")
async def novidade(interaction, titulo: str, descricao: str, imagem: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"🆕  {titulo}", description=descricao, color=0x5865F2, timestamp=datetime.now())
    embed.set_author(name="Novidade do Servidor")
    embed.set_footer(text=f"Anunciado por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    if imagem:
        embed.set_image(url=imagem)
    await canal.send(content="📢 **@everyone**", embed=embed)
    await interaction.response.send_message("✅ Novidade postada!", ephemeral=True)

# ── PROMOÇÃO ──
@client.tree.command(name="promocao", description="Anuncia uma promoção ou oferta")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(titulo="Título", descricao="Descrição", preco_original="Preço original", preco_promocional="Preço promocional", validade="Válido até", imagem="URL de imagem (opcional)")
async def promocao(interaction, titulo: str, descricao: str, preco_original: str, preco_promocional: str, validade: str, imagem: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"🏷️  {titulo}", description=descricao, color=0xFEE75C, timestamp=datetime.now())
    embed.set_author(name="🔥 PROMOÇÃO ESPECIAL")
    embed.add_field(name="💸 De", value=f"~~{preco_original}~~", inline=True)
    embed.add_field(name="✅ Por", value=f"**{preco_promocional}**", inline=True)
    embed.add_field(name="⏳ Válido até", value=validade, inline=True)
    embed.set_footer(text=f"Anunciado por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    if imagem:
        embed.set_image(url=imagem)
    await canal.send(content="🔥 **@everyone** Promoção rolando!", embed=embed)
    await interaction.response.send_message("✅ Promoção postada!", ephemeral=True)

# ── PRODUTO ──
@client.tree.command(name="produto", description="Anuncia um produto à venda")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(nome="Nome do produto", descricao="Descrição", preco="Preço", estoque="Estoque disponível", contato="Como comprar", imagem="URL de imagem (opcional)")
async def produto(interaction, nome: str, descricao: str, preco: str, estoque: str, contato: str, imagem: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"🛒  {nome}", description=descricao, color=0x57F287, timestamp=datetime.now())
    embed.set_author(name="Produto à Venda")
    embed.add_field(name="💰 Preço", value=preco, inline=True)
    embed.add_field(name="📦 Estoque", value=estoque, inline=True)
    embed.add_field(name="🛍️ Como comprar", value=contato, inline=False)
    embed.set_footer(text=f"Anunciado por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    if imagem:
        embed.set_image(url=imagem)
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="🛍️ Quero comprar!", style=discord.ButtonStyle.green, custom_id="comprar"))
    await canal.send(content="🛒 **@everyone** Novo produto disponível!", embed=embed, view=view)
    await interaction.response.send_message("✅ Produto postado!", ephemeral=True)

# ── SORTEIO ──
@client.tree.command(name="sorteio", description="Anuncia um sorteio")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(premio="Prêmio", ganhadores="Qtd de ganhadores", dia="Dia (ex: 25/12/2024)", hora="Hora (ex: 20:00)", descricao="Descrição (opcional)")
async def sorteio(interaction, premio: str, ganhadores: int, dia: str, hora: str, descricao: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"🎉  SORTEIO — {premio}", color=0xFF73FA, timestamp=datetime.now())
    embed.set_author(name="🎊 Sorteio Especial!")
    if descricao:
        embed.description = descricao
    embed.add_field(name="🎁 Prêmio", value=premio, inline=False)
    embed.add_field(name="🏆 Ganhadores", value=f"{ganhadores} pessoa(s)", inline=True)
    embed.add_field(name="👥 Participando", value="0 pessoa(s)", inline=True)
    embed.add_field(name="⏰ Encerra em", value=f"{dia} às {hora}", inline=False)
    embed.set_footer(text="Clique no botão para participar!")
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="🎉 Participar!", style=discord.ButtonStyle.blurple, custom_id="participar_sorteio"))
    await canal.send(content="🎊 **@everyone** Sorteio rolando!", embed=embed, view=view)
    await interaction.response.send_message("✅ Sorteio postado!", ephemeral=True)

# ── EVENTO ──
@client.tree.command(name="evento", description="Anuncia um evento")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(nome="Nome do evento", descricao="Descrição", data="Data", horario="Horário", local="Local", link="Link (opcional)")
async def evento(interaction, nome: str, descricao: str, data: str, horario: str, local: str, link: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"📅  {nome}", description=descricao, color=0x00B0F4, timestamp=datetime.now())
    embed.set_author(name="📣 Evento Anunciado!")
    embed.add_field(name="📆 Data", value=data, inline=True)
    embed.add_field(name="🕐 Horário", value=horario, inline=True)
    embed.add_field(name="📍 Local", value=local, inline=True)
    if link:
        embed.add_field(name="🔗 Link", value=f"[Clique aqui]({link})", inline=False)
    embed.set_footer(text=f"Organizado por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="✅ Vou participar!", style=discord.ButtonStyle.blurple, custom_id="confirmar_evento"))
    if link:
        view.add_item(discord.ui.Button(label="🔗 Acessar evento", url=link, style=discord.ButtonStyle.link))
    await canal.send(content="📅 **@everyone** Novo evento!", embed=embed, view=view)
    await interaction.response.send_message("✅ Evento postado!", ephemeral=True)

# ── PARCERIA ──
@client.tree.command(name="parceria", description="Anuncia uma parceria")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(nome="Nome do parceiro", descricao="Descrição", beneficios="Benefícios", link="Link", logo="URL da logo (opcional)")
async def parceria(interaction, nome: str, descricao: str, beneficios: str, link: str, logo: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"🤝  Parceria — {nome}", description=descricao, color=0x1D9E75, timestamp=datetime.now())
    embed.set_author(name="🌟 Nova Parceria!")
    embed.add_field(name="🎁 Benefícios", value=beneficios, inline=False)
    embed.add_field(name="🔗 Acesse", value=f"[{nome}]({link})", inline=False)
    embed.set_footer(text=f"Parceria fechada por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    if logo:
        embed.set_thumbnail(url=logo)
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="🔗 Visitar parceiro", url=link, style=discord.ButtonStyle.link))
    await canal.send(content="🤝 **@everyone** Nova parceria!", embed=embed, view=view)
    await interaction.response.send_message("✅ Parceria postada!", ephemeral=True)

# ── VAGA ──
@client.tree.command(name="vaga", description="Anuncia uma vaga de staff")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(cargo="Cargo", descricao="Descrição", requisitos="Requisitos", como_aplicar="Como aplicar", vagas="Qtd de vagas", diferenciais="Diferenciais (opcional)")
async def vaga(interaction, cargo: str, descricao: str, requisitos: str, como_aplicar: str, vagas: str = "1", diferenciais: str = ""):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    embed = discord.Embed(title=f"💼  Vaga — {cargo}", description=descricao, color=0xF0997B, timestamp=datetime.now())
    embed.set_author(name="📢 Estamos contratando!")
    embed.add_field(name="✅ Requisitos", value=requisitos, inline=False)
    if diferenciais:
        embed.add_field(name="⭐ Diferenciais", value=diferenciais, inline=False)
    embed.add_field(name="📬 Como aplicar", value=como_aplicar, inline=False)
    embed.add_field(name="🪑 Vagas", value=vagas, inline=True)
    embed.set_footer(text=f"Publicado por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="📬 Me candidatar!", style=discord.ButtonStyle.blurple, custom_id="candidatar_vaga"))
    await canal.send(content="💼 **@everyone** Vaga aberta!", embed=embed, view=view)
    await interaction.response.send_message("✅ Vaga postada!", ephemeral=True)

# ── AVISO ──
NIVEIS = {
    "info":    {"cor": 0x5865F2, "emoji": "ℹ️",  "label": "INFORMAÇÃO"},
    "alerta":  {"cor": 0xFEE75C, "emoji": "⚠️",  "label": "ATENÇÃO"},
    "critico": {"cor": 0xED4245, "emoji": "🚨",  "label": "CRÍTICO"},
}

@client.tree.command(name="aviso", description="Envia um aviso importante")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(titulo="Título", mensagem="Mensagem", nivel="Nível: info, alerta ou critico")
@app_commands.choices(nivel=[
    app_commands.Choice(name="ℹ️  Info",    value="info"),
    app_commands.Choice(name="⚠️  Alerta",  value="alerta"),
    app_commands.Choice(name="🚨  Crítico", value="critico"),
])
async def aviso(interaction, titulo: str, mensagem: str, nivel: app_commands.Choice[str]):
    canal = client.get_channel(CANAL_ANUNCIOS_ID)
    n = NIVEIS[nivel.value]
    embed = discord.Embed(title=f"{n['emoji']}  {titulo}", description=mensagem, color=n["cor"], timestamp=datetime.now())
    embed.set_author(name=f"📋 AVISO — {n['label']}")
    embed.set_footer(text=f"Emitido por {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)
    mencao = "@everyone" if nivel.value == "critico" else "@here"
    await canal.send(content=f"{n['emoji']} **{mencao}**", embed=embed)
    await interaction.response.send_message("✅ Aviso enviado!", ephemeral=True)

@client.event
async def on_interaction(interaction):
    if interaction.type == discord.InteractionType.component:
        respostas = {
            "comprar":          "✅ Interesse registrado! Um admin entrará em contato.",
            "confirmar_evento": "✅ Presença confirmada! Te vemos lá!",
            "candidatar_vaga":  "📬 Candidatura registrada! Aguarde contato da equipe.",
        }
        msg = respostas.get(interaction.data.get("custom_id"))
        if msg:
            await interaction.response.send_message(msg, ephemeral=True)

@client.event
async def on_ready():
    print(f"✅ Bot online como {client.user}")


