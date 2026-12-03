"""Discord glue: French slash commands, kept thin. All behaviour is in DecorationService."""
from __future__ import annotations

import asyncio
import logging
import os
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import discord
from discord import app_commands

from decorator_bot import messages
from decorator_bot.failures import BulkAlreadyRunning, BulkGuard
from decorator_bot.discord_gateway import DiscordGuildGateway
from decorator_bot.ports import ElementKind, ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore


class _SystemClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


def _ref_of(guild_id: int, membre, role, salon) -> ElementRef | None:
    """The Élément picked by exactly one of the three options, or None."""
    chosen = [o for o in (membre, role, salon) if o is not None]
    if len(chosen) != 1:
        return None
    element = chosen[0]
    if element is membre:
        kind = ElementKind.MEMBER
    elif element is role:
        kind = ElementKind.ROLE
    elif isinstance(element, discord.CategoryChannel):
        kind = ElementKind.CATEGORY
    elif isinstance(element, discord.VoiceChannel):
        kind = ElementKind.VOICE_CHANNEL
    elif isinstance(element, discord.TextChannel):
        kind = ElementKind.TEXT_CHANNEL
    else:
        return None
    return ElementRef(guild_id, kind, element.id)


class DecoratorBot(discord.Client):
    def __init__(self, db_path: str):
        intents = discord.Intents.default()
        intents.members = True  # privileged: required to list and read nicknames
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self._db_path = db_path
        # One worker thread: the service is synchronous and SQLite stays on its thread.
        self._worker = ThreadPoolExecutor(max_workers=1)
        self.service: DecorationService | None = None
        self.bulk_guard = BulkGuard()
        _register_commands(self)

    async def setup_hook(self):
        loop = asyncio.get_running_loop()
        gateway = DiscordGuildGateway(self, loop)

        def build():
            store = SqliteDecorationStore(self._db_path)
            logging.getLogger(__name__).info(
                "Base de données : %s (%d décoration(s) enregistrée(s))",
                os.path.abspath(self._db_path) if self._db_path != ":memory:" else ":memory:",
                store.count())
            return DecorationService(gateway, store, random, _SystemClock())

        self.service = await loop.run_in_executor(self._worker, build)
        await self.tree.sync()

    async def run_service(self, fn, *args):
        return await asyncio.get_running_loop().run_in_executor(self._worker, fn, *args)


def _register_commands(bot: DecoratorBot):
    tree = bot.tree

    def guarded(command):
        return app_commands.guild_only()(
            app_commands.default_permissions(manage_guild=True)(
                app_commands.checks.has_permissions(manage_guild=True)(command)))

    async def element_command(interaction, membre, role, salon, action, render):
        ref = _ref_of(interaction.guild_id, membre, role, salon)
        if ref is None:
            await interaction.response.send_message(
                "Indiquez exactement un élément : membre, rôle ou salon (catégorie incluse).",
                ephemeral=True)
            return
        await interaction.response.defer()
        try:
            result = await bot.run_service(action, ref)
        except messages.RenameForbidden as error:
            await interaction.followup.send(str(error), ephemeral=True)
            return
        await interaction.followup.send(render(result))

    options = dict(
        membre="Le membre à traiter", role="Le rôle à traiter",
        salon="Le salon ou la catégorie à traiter")

    @tree.command(name="décorer", description="Décore un élément avec une icône")
    @app_commands.describe(**options)
    @guarded
    async def decorer(i: discord.Interaction, membre: discord.Member | None = None,
                      role: discord.Role | None = None,
                      salon: discord.abc.GuildChannel | None = None):
        await element_command(i, membre, role, salon, bot.service.decorate, messages.decoration_message)

    @tree.command(name="restaurer", description="Restaure le nom original d'un élément")
    @app_commands.describe(**options)
    @guarded
    async def restaurer(i: discord.Interaction, membre: discord.Member | None = None,
                        role: discord.Role | None = None,
                        salon: discord.abc.GuildChannel | None = None):
        await element_command(i, membre, role, salon, bot.service.restore, messages.restoration_message)

    @tree.command(name="redécorer", description="Change l'icône d'un élément (une fois par heure)")
    @app_commands.describe(**options)
    @guarded
    async def redecorer(i: discord.Interaction, membre: discord.Member | None = None,
                        role: discord.Role | None = None,
                        salon: discord.abc.GuildChannel | None = None):
        await element_command(i, membre, role, salon, bot.service.redecorate,
                              messages.redecoration_message)

    async def bulk_command(interaction, action, render):
        log = logging.getLogger(__name__)
        name = interaction.command.name if interaction.command else "?"
        try:
            with bot.bulk_guard.acquire(interaction.guild_id):
                log.info("/%s lancé sur le serveur %s", name, interaction.guild_id)
                await interaction.response.defer()
                await interaction.guild.chunk()
                report = await bot.run_service(action, interaction.guild_id)
        except BulkAlreadyRunning as error:
            log.info("/%s refusé : traitement de masse déjà en cours", name)
            await interaction.response.send_message(str(error), ephemeral=True)
            return
        log.info("/%s terminé : %d traité(s), %d ignoré(s), %d échec(s), %d purgé(s)", name,
                 report.decorated + report.restored, report.skipped, report.failed, report.purged)
        await interaction.followup.send(render(report))

    @tree.command(name="décorer-tout", description="Décore tous les éléments du serveur")
    @guarded
    async def decorer_tout(i: discord.Interaction):
        await bulk_command(i, bot.service.decorate_all, messages.decorate_all_message)

    @tree.command(name="restaurer-tout", description="Restaure tous les éléments décorés")
    @guarded
    async def restaurer_tout(i: discord.Interaction):
        await bulk_command(i, bot.service.restore_all, messages.restore_all_message)

    @tree.error
    async def on_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            text = messages.PERMISSION_REFUSED_MESSAGE
        else:
            logging.getLogger(__name__).error(
                "Commande en échec : %s", interaction.command.name if interaction.command else "?",
                exc_info=error)
            text = f"Erreur inattendue : {error}"
        if interaction.response.is_done():
            await interaction.followup.send(text, ephemeral=True)
        else:
            await interaction.response.send_message(text, ephemeral=True)
