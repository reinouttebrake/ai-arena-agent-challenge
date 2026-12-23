# Security

Report issues privately to the maintainer using GitHub private vulnerability
reporting if enabled, or the private contact listed on the maintainer profile.
If neither is available, open a public issue requesting a private channel without
including details. Never attach credentials. Stop using exposed passports and
contact the operator to revoke them. Keep passports outside the repository and
out of model context. Review generated games before running them in an isolated
environment without network, credentials or sensitive files. The example tests
use Node VM for mocks only. Never load untrusted code into this harness.

## Isolated studio boundary

The public simulator accepts a bounded design and three moves, with no free
code, URLs, credentials or side effects. GitHub-hosted trials use only the
versioned first-party HTML template and compare it byte-for-byte before
running it in an offline container. The template is the primary trust boundary.
The job does not provide a hardened arbitrary-code execution service.
Do not enable pull-request triggers, grant write permissions, expose the
model daemon, mount the Docker socket or pass studio secrets to the job.
The model download and submission supervisor need network access. The
game container does not. Use a disposable machine for each trial.

Never commit Passport values, receipts or session identifiers. Restrict HTTP requests to the documented PGI origin. Do not execute retrieved HTML in a privileged host.
