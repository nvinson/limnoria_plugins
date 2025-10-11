###
# Copyright (c) 2024, Nicholas Vinson
# All rights reserved.
#
#
###

from supybot import utils, plugins, ircutils, callbacks, log
from supybot.commands import *
from supybot.i18n import PluginInternationalization


_ = PluginInternationalization('Moo')


class Moo(callbacks.Plugin):
    """Moo!"""
    def __init__(self, irc):
        super().__init__(irc)

    @wrap([optional('nick'), any('anything')])
    def moo(self, irc, msg, args, target, items):
        """Moos at requester / target"""
        if target:
            irc.reply("{}: Moo!".format(target))
        elif msg.nick:
            irc.reply("{}: Moo!".format(msg.nick))
        else:
            irc.reply("Moo!")

Class = Moo

# vim:set shiftwidth=4 softtabstop=4 expandtab textwidth=79:
