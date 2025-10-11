###
# Copyright (c) 2025, Nicholas Vinson
# All rights reserved.
#
#
###

import csv
import datetime
import io
import pytz
import requests

from supybot import callbacks, ircmsgs, log, schedule
from supybot.i18n import PluginInternationalization

_ = PluginInternationalization('Progress')


class Progress(callbacks.Plugin):
    _EVENT_NAME='Progress_EMITTER'
    _NOTIFICATION_CHANNEL="#gentoo-chat"
    _LTO_TRACKER_ID='618550'
    _MODERN_C_TRACKER_ID='870412'
    _MODERN_C23_TRACKER_ID='880545'
    _URL_TEMPLATE='https://bugs.gentoo.org/report.cgi?bug_status=UNCONFIRMED&bug_status=CONFIRMED&bug_status=IN_PROGRESS&bug_status=RESOLVED&bug_status=VERIFIED&f1=blocked&o1=equals&resolution=---&resolution=FIXED&resolution=INVALID&resolution=WONTFIX&resolution=LATER&resolution=REMIND&resolution=DUPLICATE&resolution=WORKSFORME&resolution=CANTFIX&resolution=NEEDINFO&resolution=TEST-REQUEST&resolution=UPSTREAM&resolution=OBSOLETE&resolution=PKGREMOVED&v1={}&x_axis_field=bug_status&width=1024&height=600&action=wrap&ctype=csv&format=table'

    """Progress"""
    def __init__(self, irc):
        super().__init__(irc)
        self.irc = irc
        now = datetime.datetime.now(pytz.UTC)
        next_emission = now.replace(hour=23,minute=30,second=0,microsecond=0)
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
        try:
            rsp = requests.get(self._URL_TEMPLATE.format(tracker_id))
            if rsp.status_code // 100 != 2:
                return 0
            dictReader = csv.DictReader(io.StringIO(rsp.text))
            resolved = 0;
            total = 0;
            for row in dictReader:
                if row['Status'] == 'RESOLVED':
                    resolved += int(row['Number of bugs'])
                total += int(row['Number of bugs'])
            return resolved / total
        except Exception as e:
            self.log.error(f"Failed to get {stat_type} stats: {e}")
            return 0

    def get_progress_stats(self):
        return (self.get_lto_progress_stat(), self.get_modern_c_progress_stat())

    def emitStats(self):
        lto_progress = self.get_progress(self._LTO_TRACKER_ID, "LTO")
        modern_c_progress = self.get_progress(self._MODERN_C_TRACKER_ID,
            "MODERN C")
        modern_c23_progress = self.get_progress(self._MODERN_C23_TRACKER_ID,
            "MODERN C23")

        header_msg = ircmsgs.privmsg(self._NOTIFICATION_CHANNEL,
            'Selected Gentoo Tracker Update:')
        lto_msg = ircmsgs.privmsg(self._NOTIFICATION_CHANNEL,
            f"Today we are at {lto_progress:.1%} LTO bugs resolved")
        modern_c_msg = ircmsgs.privmsg(self._NOTIFICATION_CHANNEL,
            f"and {modern_c_progress:.1%} Modern C bugs resolved")
        modern_c23_msg = ircmsgs.privmsg(self._NOTIFICATION_CHANNEL,
            f"and {modern_c23_progress:.1%} Modern C23 bugs resolved")

        try:
            self.irc.queueMsg(header_msg)
            self.irc.queueMsg(lto_msg)
            self.irc.queueMsg(modern_c_msg)
            self.irc.queueMsg(modern_c23_msg)
        except Exception as e:
            self.log.error(f'{e}')

    def die(self):
        try:
            schedule.removeEvent(self._EVENT_NAME)
        except:
            pass
        super().die()

Class = Progress

# vim:set shiftwidth=4 softtabstop=4 expandtab textwidth=79:
