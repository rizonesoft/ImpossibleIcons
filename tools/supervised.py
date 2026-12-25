"""Run a converter with bounded process lifetime."""
import os
import select
import shutil
import signal
import subprocess
import tempfile
from pathlib import Path


# The leader of the group. The kernel sends it TERM when the caller is gone, and then it takes the whole group along.
# A shell gives what it puts beside itself no input, so the input goes along by hand.
LEADER = 'trap "kill -KILL 0" TERM; exec 3<&0; "$@" <&3 3<&- & wait $!'


def supervised(command, source, timeout, *, env=None):
    """The command runs in a group of its own that ends with the caller, even on SIGKILL, and with the command itself.
    Starting it copies nothing of the caller, which may hold a lot of pictures."""
    guard = shutil.which('setpriv', path='/usr/bin:/bin')
    if not guard:
        raise ValueError('Install util-linux for setpriv')
    with tempfile.TemporaryFile() as stream, tempfile.TemporaryFile() as output:
        stream.write(source)
        stream.seek(0)
        process = subprocess.Popen([guard, '--pdeathsig', 'TERM', '--', '/bin/sh', '-c', LEADER, 'sh', *map(str, command)], stdin=stream, stdout=output,
                                   env=env, start_new_session=True)
        try:
            done = os.pidfd_open(process.pid)
            try:
                poll = select.poll()
                poll.register(done, select.POLLIN)
                ended = poll.poll(int(timeout * 1000))
            finally:
                os.close(done)
        finally:
            # Not waited for yet, so its number still names this group and no other.
            os.killpg(process.pid, signal.SIGKILL)
            status = process.wait()
        if not ended:
            raise subprocess.TimeoutExpired(command, timeout)
        if status:
            raise ValueError(f'{Path(command[0]).name} failed')
        output.seek(0)
        return output.read()
