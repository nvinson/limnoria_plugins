###
# Copyright (c) 2024,2026 Nicholas Vinson
# All rights reserved.
#
#
###

from supybot import utils, plugins, ircmsgs, ircutils, callbacks, log
from supybot.commands import *
from supybot.i18n import PluginInternationalization


_ = PluginInternationalization('Moo')


class Moo(callbacks.Plugin):
    """Moo!"""
    def __init__(self, irc):
        super().__init__(irc)

    @wrap([optional('channel'), optional('nick')])
    def moo(self, irc, msg, args, channel, target):
        """[<channel>] [<nick>]

        Moos at <nick>, or at the requester if no nick is given. If <channel>
        is given, the moo is sent to that channel instead of this one.
        """
        channel = channel or msg.channel
        if channel:
            canonicalChannel = None
            lcChannel = ircutils.toLower(channel)
            for c in irc.state.channels:
                if lcChannel == ircutils.toLower(c):
                    canonicalChannel = c
                    break
            else:
                irc.error(f"I'm not in {channel}.", Raise=True)
            target = target or msg.nick or ""
            if target:
                canonicalTarget = None
                lcTarget = ircutils.toLower(target)
                for u in irc.state.channels[canonicalChannel].users:
                    if ircutils.toLower(u) == lcTarget:
                        canonicalTarget = u
                        break
                else:
                    if target != msg.nick:
                        irc.error(f"{target} is not in {canonicalChannel}.",
                            Raise=True)
                    else:
                        irc.error(f"You're not in {canonicalChannel}.",
                            Raise=True)
            else:
                irc.error("no moo target specified", Raise=True)
            text = f"{canonicalTarget}: Moo!"
            irc.queueMsg(ircmsgs.privmsg(canonicalChannel, text))
            irc.noReply()
        else:
            irc.reply("Usage: moo <#channel> [nick]")

Class = Moo

# vim:set shiftwidth=4 softtabstop=4 expandtab textwidth=79:
