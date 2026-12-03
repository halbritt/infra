#!/usr/bin/env python3
"""Wake the current root supervisor (agent-2771) for the four-hour status check.

Publishes one Cairn notice to that session's own inbox; native inbox delivery
wakes the existing conversation. It never resumes the retired agent-761 thread.
Previous version: ~/.cache/striatum-recovery-agent761/root2771-takeover-20261125/.
"""
from pathlib import Path
import subprocess
import uuid

home = Path('/home/halbritt')
ROOT_INBOX = 'agent/574aeeae-48c7-43de-92a4-54ace1c395ac'  # agent-2771
SOURCE = ('7ceca742-4ca6-4152-989f-9b01cd26901f', '2')
command = [str(home / '.local/bin/cairn'), 'agent',
           '--token-file', str(home / '.local/share/cairn/hosted-agent.token'),
           'publish', '--request-id', str(uuid.uuid4()), '--to', ROOT_INBOX,
           '--kind', 'notice', '--notice-urgency', 'urgent',
           '--action', 'review', '--supersedes', 'striatum-rceb-four-hour-check',
           '--summary', 'Four-hour Striatum supervision: inspect progress, resolve owned blockers, report to the Principal.',
           '--version', SOURCE[1], SOURCE[0]]
raise SystemExit(subprocess.run(command, timeout=90).returncode)
