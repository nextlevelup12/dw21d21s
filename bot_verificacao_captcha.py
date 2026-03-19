import discord
from discord import app_commands
from datetime import datetime
import random
import string
import asyncio
import os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CANAL_VERIFICACAO_ID = int(os.getenv("CANAL_VERIFICACAO_ID", "0"))
CARGO_VERIFICADO_ID  = int(os.getenv("CARGO_VERIFICADO_ID", "0"))

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

class BotVerificacao(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.captchas = {}

    async def setup_hook(self):
        await self.tree.sync()

client = BotVerificacao()

def gerar_captcha():
    chars = string.ascii_uppercase + string.digits
    for c in "0O1IL":
        chars = chars.replace(c, "")
    codigo = "".join(random.choices(chars, k=6))
    return codigo, " ".join(list(codigo))

def embed_verificacao():
    embed = discord.Embed(
        title="🛡️  Verificação de Membro",
        description=(
            "Bem-vindo ao servidor! Para ter acesso aos canais, "
            "você precisa se verificar.\n\n"
            "**Como funciona:**\n"
            "1️⃣ Clique no botão **Verificar** abaixo\n"
            "2️⃣ Resolva o captcha que aparecerá\n"
            "3️⃣ Receba o cargo e acesse o servidor!\n\n"
            "*A verificação protege o servidor contra bots e raids.*"
        ),
        color=0x5865F2,
        timestamp=datetime.now()
    )
    embed.set_footer(text="✅ Rápido e seguro • Leva menos de 1 minuto")
    return embed

class VerificacaoView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅  Verificar agora", style=discord.ButtonStyle.green, custom_id="iniciar_verificacao")
    async def verificar(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user
        guild = interaction.guild
        cargo = guild.get_role(CARGO_VERIFICADO_ID)
        if cargo in user.roles:
            await interaction.response.send_message("✅ Você já está verificado!", ephemeral=True)
            return
        codigo, _ = gerar_captcha()
        client.captchas[user.id] = {
            "codigo": codigo,
            "tentativas": 0,
            "expira": asyncio.get_event_loop().time() + 120
        }
        await interaction.response.send_modal(CaptchaModal(codigo))

class CaptchaModal(discord.ui.Modal, title="🔐 Verificação de Segurança"):
    def __init__(self, codigo):
        super().__init__()
        self.codigo = codigo

    resposta = discord.ui.TextInput(
        label="Digite o código exibido",
        placeholder="Ex: A3B7KX",
        min_length=6,
        max_length=6,
        style=discord.TextStyle.short
    )

    async def on_submit(self, interaction: discord.Interaction):
        user = interaction.user
        dados_captcha = client.captchas.get(user.id)
        if not dados_captcha:
            await interaction.response.send_message("❌ Captcha expirado! Clique em verificar novamente.", ephemeral=True)
            return
        if asyncio.get_event_loop().time() > dados_captcha["expira"]:
            del client.captchas[user.id]
            await interaction.response.send_message("⏰ Captcha expirado! Clique em verificar novamente.", ephemeral=True)
            return
        dados_captcha["tentativas"] += 1
        if dados_captcha["tentativas"] > 3:
            del client.captchas[user.id]
            await interaction.response.send_message("🚫 Muitas tentativas! Aguarde 1 minuto.", ephemeral=True)
            return
        if self.resposta.value.upper().strip() == dados_captcha["codigo"]:
            del client.captchas[user.id]
            cargo = interaction.guild.get_role(CARGO_VERIFICADO_ID)
            try:
                await user.add_roles(cargo)
                embed = discord.Embed(
                    title="🎉  Verificação concluída!",
                    description=f"Bem-vindo(a) {user.mention}!\n✅ Cargo **{cargo.name}** atribuído!\n🎊 Acesse todos os canais!",
                    color=0x57F287,
                    timestamp=datetime.now()
                )
                embed.set_thumbnail(url=user.display_avatar.url)
                await interaction.response.send_message(embed=embed, ephemeral=True)
            except discord.Forbidden:
                await interaction.response.send_message("❌ Erro ao dar o cargo. Contate um admin.", ephemeral=True)
        else:
            restantes = 3 - dados_captcha["tentativas"]
            await interaction.response.send_message(f"❌ Código incorreto! **{restantes}** tentativa(s) restante(s).", ephemeral=True)

@client.tree.command(name="setup_verificacao", description="Posta a mensagem de verificação")
@app_commands.checks.has_permissions(administrator=True)
async def setup_verificacao(interaction):
    canal = client.get_channel(CANAL_VERIFICACAO_ID)
    async for msg in canal.history(limit=10):
        if msg.author == client.user:
            await msg.delete()
    await canal.send(embed=embed_verificacao(), view=VerificacaoView())
    await interaction.response.send_message("✅ Mensagem de verificação postada!", ephemeral=True)

@client.event
async def on_member_join(member):
    canal = client.get_channel(CANAL_VERIFICACAO_ID)
    await canal.send(f"👋 Bem-vindo(a) {member.mention}! Clique no botão abaixo para se verificar.", delete_after=30)

@client.event
async def on_ready():
    client.add_view(VerificacaoView())
    print(f"✅ Bot online como {client.user}")


