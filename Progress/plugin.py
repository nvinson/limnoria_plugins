###
# Copyright (c) 2025, Nicholas Vinson
# All rights reserved.
#
#
###

import datetime
import io
import pytz
import requests

from supybot import callbacks, ircmsgs, log, schedule
from supybot.commands import wrap
from supybot.i18n import PluginInternationalization

_ = PluginInternationalization('Progress')


class Progress(callbacks.Plugin):
    _EVENT_NAME='Progress_EMITTER'
    _LTO_TRACKER_ID='618550'
    _MODERN_C_TRACKER_ID='870412'
    _MODERN_C23_TRACKER_ID='880545'

    """Progress"""
    def __init__(self, irc):
        super().__init__(irc)
        self.irc = irc
        now = datetime.datetime.now(pytz.timezone('America/New_York'))
        next_emission = now.replace(hour=19,minute=30,second=0,microsecond=0)
        if ((next_emission - now).total_seconds() < 0):
            next_emission += datetime.timedelta(days=1)
        try:
            schedule.removeEvent(self._EVENT_NAME)
        except:
            pass
        try:
            schedule.addEvent(self.schedulePeriodicEventEmitter,
                next_emission.timestamp(), name=self._EVENT_NAME)
        except Exception as e:
            self.log.error(f"Failed to schedule scheduler event: {e}")
            self.die()

    def schedulePeriodicEventEmitter(self):
        try:
            schedule.addPeriodicEvent(self.emitStats, 86400, self._EVENT_NAME)
        except Exception as e:
            self.log.error(f"Failed to schedule progress event: {e}")
            self.die()

    def get_progress(self, tracker_id, stat_type):
        headers = {'User-Agent': 'gen52-C-Progress'}
        try:
            rsp = requests.get(
                'https://bugs.gentoo.org/rest/bug',
                params={
                    'f1': 'blocked',
                    'o1': 'equals',
                    'v1': tracker_id,
                    'include_fields': 'status',
                    'limit': 0
                },
                headers=headers,
            )
            if rsp.status_code // 100 != 2:
                return 0
            bugs = rsp.json().get('bugs', [])
            if not bugs:
                return 0

            total = len(bugs)
            resolved = sum(1 for b in bugs if b.get('status') in ('RESOLVED', 'VERIFIED'))
            return resolved / total
        except Exception as e:
            self.log.error(f"Failed to get {stat_type} stats: {e}")
            return 0

    def emitStats(self, notificationChannels=None):
        if isinstance(notificationChannels, str):
            notificationChannels = [notificationChannels]

        targetChannels = (
            notificationChannels or self.registryValue('notificationChannels'))

        if not targetChannels:
            self.log.error('No notification channels specified for progress reports')
            return

        lto_progress = self.get_progress(self._LTO_TRACKER_ID, "LTO")
        modern_c_progress = self.get_progress(self._MODERN_C_TRACKER_ID,
            "MODERN C")
        modern_c23_progress = self.get_progress(self._MODERN_C23_TRACKER_ID,
            "MODERN C23")

        for c in targetChannels:
            header_msg = ircmsgs.privmsg(c,
                'Selected Gentoo Tracker Update:')
            lto_msg = ircmsgs.privmsg(c,
                f"Today we are at {lto_progress:.1%} LTO bugs resolved")
            modern_c_msg = ircmsgs.privmsg(c,
                f"and {modern_c_progress:.1%} Modern C bugs resolved")
            modern_c23_msg = ircmsgs.privmsg(c,
                f"and {modern_c23_progress:.1%} Modern C23 bugs resolved")

            try:
                self.irc.queueMsg(header_msg)
                self.irc.queueMsg(lto_msg)
                self.irc.queueMsg(modern_c_msg)
                self.irc.queueMsg(modern_c23_msg)
            except Exception as e:
                self.log.error(f'{e}')

    @wrap([('literal', 'progress'), ('checkChannelCapability', 'op')])
    def report(self, irc, msg, args, subcmd, channel):
        """progress [<channel>]

        Manually triggers the Gentoo tracker progress report. <channel> is only
        necessary if the message is not in the channel itself.
        """
        if channel is None:
            self.log.error(
                "report progress called outside channel and no channel specified")
            irc.replyFail()
            return
        allowedChannels = self.registryValue('notificationChannels')
        if channel not in allowedChannels:
            irc.error(f"Progress reports are not enabled for {channel}.", Raise=True)
        self.emitStats(channel)

    def die(self):
        try:
            schedule.removeEvent(self._EVENT_NAME)
        except:
            pass
        super().die()

Class = Progress

# vim:set shiftwidth=4 softtabstop=4 expandtab textwidth=79:
