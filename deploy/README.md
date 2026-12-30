# Deployment of vault.pencel.dev

`.github/workflows/deploy-vault.yml` runs daily and deploys the newest upstream
release tag that is at least 3 days old. It builds straight from upstream, so
deploys do not depend on this fork being synced. `make-config.py` derives the Wrangler
config from upstream's `wrangler.kv.toml`.

The same workflow merges upstream's `main` into this fork. If upstream changed a
workflow file or there is a conflict, it shows a warning instead: review the
change, then use **Sync fork** on GitHub.

## One-time setup

1. Create a Cloudflare API token with **Workers Scripts: Edit** and **D1: Read**,
   limited to this account. Save it as the repository secret `CLOUDFLARE_API_TOKEN`.
2. Enable workflows on the fork's **Actions** tab.
3. Run **Deploy vault** with the web vault **on**. Cloudflare Access must cover
   `vault.pencel.dev`, because the first person to register becomes admin.
4. Open the site, register, turn on TOTP two-factor login, save the recovery code
   and set up backups.
5. Run **Deploy vault** with the web vault **off**, enable the `NodeWarden lockdown`
   firewall rule, then delete the `vault setup (temporary)` Access application.
   Bitwarden apps cannot pass Access, so they connect only after this step.

## Reopening the web vault

Do this to change two-factor, backup or user settings. Put an Access application
back on `vault.pencel.dev`, disable the `NodeWarden lockdown` rule, and run the
workflow with the web vault **on**. Then repeat step 5. The next scheduled run
turns the web vault off again, but does not change Access or the firewall rule.

## Without the web vault

- Security-key and passkey two-factor login does not work in clients, because it
  needs pages the web vault hosts. Use TOTP.
- Send links have no page to open.

## If an update breaks something

Roll back in Cloudflare under Workers > nodewarden > Deployments. Each run's
summary holds a D1 restore point from just before the deploy.
