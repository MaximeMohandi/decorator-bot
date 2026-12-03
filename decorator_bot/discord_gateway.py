"""GuildGateway adapter on discord.py.

The decoration service is synchronous and runs in a worker thread; reads use
discord.py's cache and renames are scheduled on the bot's event loop.
"""
from __future__ import annotations

import asyncio
import concurrent.futures
import logging

import discord

from decorator_bot.failures import RenameForbidden, RenameTimedOut, forbidden_cause
from decorator_bot.ports import ElementKind, ElementRef

_log = logging.getLogger(__name__)

MEMBER_NICK_MAX = 32
RENAME_TIMEOUT_SECONDS = 60
NAME_MAX = 100


class DiscordGuildGateway:
    def __init__(self, client: discord.Client, loop: asyncio.AbstractEventLoop,
                 rename_timeout: float = RENAME_TIMEOUT_SECONDS):
        self._client = client
        self._loop = loop
        self._rename_timeout = rename_timeout

    def _guild(self, guild_id: int) -> discord.Guild:
        guild = self._client.get_guild(guild_id)
        if guild is None:
            raise LookupError(f"Serveur {guild_id} introuvable.")
        return guild

    def _element(self, ref: ElementRef):
        guild = self._guild(ref.guild_id)
        element = (guild.get_member(ref.id) if ref.kind == ElementKind.MEMBER
                   else guild.get_role(ref.id) if ref.kind == ElementKind.ROLE
                   else guild.get_channel(ref.id))
        if element is None:
            raise LookupError("Élément introuvable.")
        return element

    def list_elements(self, guild_id: int) -> list[ElementRef]:
        guild = self._guild(guild_id)
        if not guild.chunked:  # an incomplete member list would make bulk runs purge records
            raise RuntimeError("La liste des membres n'est pas complètement chargée.")
        refs = [ElementRef(guild_id, ElementKind.MEMBER, m.id) for m in guild.members]
        refs += [ElementRef(guild_id, ElementKind.TEXT_CHANNEL, c.id) for c in guild.text_channels]
        refs += [ElementRef(guild_id, ElementKind.VOICE_CHANNEL, c.id) for c in guild.voice_channels]
        refs += [ElementRef(guild_id, ElementKind.CATEGORY, c.id) for c in guild.categories]
        refs += [ElementRef(guild_id, ElementKind.ROLE, r.id) for r in guild.roles
                 if not r.is_default()]
        return refs

    def get_name(self, ref: ElementRef) -> str | None:
        element = self._element(ref)
        return element.nick if ref.kind == ElementKind.MEMBER else element.name

    def rename(self, ref: ElementRef, name: str | None) -> None:
        element = self._element(ref)
        _log.info("Renommage %s %s → %r", ref.kind.value, ref.id, name)

        async def _edit():
            try:
                if ref.kind == ElementKind.MEMBER:
                    await element.edit(nick=name)
                else:
                    await element.edit(name=name)
            except discord.Forbidden as error:
                cause = self._forbidden_cause(ref, element)
                _log.warning("403 sur %s %s (%r) : %s", ref.kind.value, ref.id,
                             getattr(element, "name", "?"), cause.value if cause else "cause inconnue")
                raise RenameForbidden(cause) from error

        future = asyncio.run_coroutine_threadsafe(_edit(), self._loop)
        try:
            future.result(timeout=self._rename_timeout)
        except concurrent.futures.TimeoutError:
            future.cancel()
            _log.warning("Délai dépassé sur %s %s", ref.kind.value, ref.id)
            raise RenameTimedOut() from None

    @staticmethod
    def _forbidden_cause(ref: ElementRef, element):
        """Why Discord refused: owner, missing permission, or role hierarchy (None: unknown)."""
        guild = element.guild
        me = guild.me
        perms = me.guild_permissions
        if ref.kind == ElementKind.MEMBER:
            is_self = element.id == me.id
            return forbidden_cause(
                target_is_owner=element.id == guild.owner_id,
                has_permission=perms.change_nickname if is_self else perms.manage_nicknames,
                bot_top_position=None if is_self else me.top_role.position,
                target_top_position=None if is_self else element.top_role.position)
        if ref.kind == ElementKind.ROLE:
            return forbidden_cause(
                target_is_owner=False, has_permission=perms.manage_roles,
                target_is_own_role=element == guild.self_role,
                bot_top_position=me.top_role.position, target_top_position=element.position)
        return forbidden_cause(
            target_is_owner=False, has_permission=element.permissions_for(me).manage_channels)

    def normalize_name(self, kind: ElementKind, name: str) -> str:
        if kind == ElementKind.TEXT_CHANNEL:
            return name.lower().replace(" ", "-")
        return name

    def max_name_length(self, kind: ElementKind) -> int:
        return MEMBER_NICK_MAX if kind == ElementKind.MEMBER else NAME_MAX
