"""GuildGateway adapter on discord.py.

The decoration service is synchronous and runs in a worker thread; reads use
discord.py's cache and renames are scheduled on the bot's event loop.
"""
from __future__ import annotations

import asyncio

import discord

from decorator_bot.messages import RenameForbidden
from decorator_bot.ports import ElementRef

MEMBER_NICK_MAX = 32
NAME_MAX = 100


class DiscordGuildGateway:
    def __init__(self, client: discord.Client, loop: asyncio.AbstractEventLoop):
        self._client = client
        self._loop = loop

    def _guild(self, guild_id: int) -> discord.Guild:
        guild = self._client.get_guild(guild_id)
        if guild is None:
            raise LookupError(f"Serveur {guild_id} introuvable.")
        return guild

    def _element(self, ref: ElementRef):
        guild = self._guild(ref.guild_id)
        element = (guild.get_member(ref.id) if ref.kind == "member"
                   else guild.get_role(ref.id) if ref.kind == "role"
                   else guild.get_channel(ref.id))
        if element is None:
            raise LookupError("Élément introuvable.")
        return element

    def list_elements(self, guild_id: int) -> list[ElementRef]:
        guild = self._guild(guild_id)
        refs = [ElementRef(guild_id, "member", m.id) for m in guild.members]
        refs += [ElementRef(guild_id, "text_channel", c.id) for c in guild.text_channels]
        refs += [ElementRef(guild_id, "voice_channel", c.id) for c in guild.voice_channels]
        refs += [ElementRef(guild_id, "category", c.id) for c in guild.categories]
        refs += [ElementRef(guild_id, "role", r.id) for r in guild.roles
                 if not r.is_default()]
        return refs

    def get_name(self, ref: ElementRef) -> str | None:
        element = self._element(ref)
        return element.nick if ref.kind == "member" else element.name

    def rename(self, ref: ElementRef, name: str | None) -> None:
        element = self._element(ref)

        async def _edit():
            try:
                if ref.kind == "member":
                    await element.edit(nick=name)
                else:
                    await element.edit(name=name)
            except discord.Forbidden as error:
                raise RenameForbidden() from error

        asyncio.run_coroutine_threadsafe(_edit(), self._loop).result()

    def max_name_length(self, kind: str) -> int:
        return MEMBER_NICK_MAX if kind == "member" else NAME_MAX
