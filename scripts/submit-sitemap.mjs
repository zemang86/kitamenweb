// Tells Google to re-download https://home.kitamen.my/sitemap.xml, then reads
// the result back as evidence.
//
//   node scripts/submit-sitemap.mjs          # resubmit, then verify
//   node scripts/submit-sitemap.mjs --check  # verify only, no write
//
// Ported from the Pawa repo (edventure/simple/scripts/submit-sitemap.mjs),
// 2026-11-29. Run it AFTER a deploy is verified live, not in the build: Vercel
// has no Google credentials, and Google re-reads a sitemap on its own schedule
// (on Pawa it was 13 days stale until one resubmit closed the gap).
//
// Property: sc-domain:kitamen.my (a Domain property covers home.kitamen.my AND
// the WordPress apex). The service account in KEY_PATH must be added in Search
// Console as an Owner/Full user of that property. The WordPress sitemap
// (https://kitamen.my/sitemap_index.xml) is submitted once in the GSC UI.
//
// Deliberately NOT here: the Indexing API. Google documents it for JobPosting
// and BroadcastEvent only; for ordinary URLs a 200 from it proves nothing.

import { createSign } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { homedir } from 'node:os'
import path from 'node:path'

const SITE = 'sc-domain:kitamen.my'
const FEED = 'https://home.kitamen.my/sitemap.xml'

// Shared with the claude-seo plugin rather than duplicated into the repo: this
// is a private key and it should live in exactly one place, outside git.
const KEY_PATH =
  process.env.GOOGLE_SERVICE_ACCOUNT ||
  path.join(homedir(), '.config/claude-seo/service_account.json')

const SCOPE = 'https://www.googleapis.com/auth/webmasters'

const b64url = (input) =>
  Buffer.from(input).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')

/**
 * Mint a Google access token from the service-account key.
 *
 * Hand-rolled rather than pulling in googleapis: this is the only thing in the
 * repo that needs Google auth, and a signed JWT exchange is ~20 lines against
 * node:crypto. Adding a dependency the size of googleapis to avoid them is a
 * bad trade.
 */
async function getAccessToken() {
  let sa
  try {
    sa = JSON.parse(await readFile(KEY_PATH, 'utf8'))
  } catch (e) {
    throw new Error(
      `Could not read service account at ${KEY_PATH} (${e.code || e.message}).\n` +
        `Set GOOGLE_SERVICE_ACCOUNT to override the path.`
    )
  }
  if (!sa.client_email || !sa.private_key) {
    throw new Error(`${KEY_PATH} is missing client_email / private_key`)
  }

  const now = Math.floor(Date.now() / 1000)
  const claim = {
    iss: sa.client_email,
    scope: SCOPE,
    aud: 'https://oauth2.googleapis.com/token',
    iat: now,
    exp: now + 3600,
  }
  const unsigned = `${b64url(JSON.stringify({ alg: 'RS256', typ: 'JWT' }))}.${b64url(
    JSON.stringify(claim)
  )}`
  const signature = createSign('RSA-SHA256').update(unsigned).sign(sa.private_key, 'base64')
  const jwt = `${unsigned}.${signature.replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')}`

  const res = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
      assertion: jwt,
    }),
  })
  const body = await res.json()
  if (!res.ok) {
    throw new Error(`Token exchange failed (${res.status}): ${body.error_description || body.error}`)
  }
  return { token: body.access_token, email: sa.client_email }
}

const feedUrl = () =>
  `https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(
    SITE
  )}/sitemaps/${encodeURIComponent(FEED)}`

/** What the live file actually contains — the number Google's count is measured against. */
async function liveUrlCount() {
  const res = await fetch(FEED, { headers: { 'Cache-Control': 'no-cache' } })
  if (!res.ok) throw new Error(`Live sitemap fetch failed: ${res.status}`)
  const xml = await res.text()
  return (xml.match(/<loc>/g) || []).length
}

async function fetchStatus(token) {
  const res = await fetch(feedUrl(), { headers: { Authorization: `Bearer ${token}` } })
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`Sitemap status read failed (${res.status}): ${body.slice(0, 300)}`)
  }
  return res.json()
}

function report(status, live) {
  const seen = Number(status.contents?.[0]?.submitted ?? 0)
  console.log(`  lastSubmitted   ${status.lastSubmitted ?? '-'}`)
  console.log(`  lastDownloaded  ${status.lastDownloaded ?? '(never)'}`)
  console.log(`  isPending       ${status.isPending ?? false}`)
  console.log(`  errors          ${status.errors ?? 0}   warnings ${status.warnings ?? 0}`)
  console.log(`  URLs: Google ${seen}  |  live file ${live}`)

  if (status.isPending) {
    console.log('\n  Queued. Google has not re-read it yet — re-run with --check later.')
    return 0
  }
  if (seen !== live) {
    // Not a hard failure: Google may still be mid-refresh. But a stale count is
    // exactly how new pages go unseen for weeks, so it never passes silently.
    console.log(`\n  MISMATCH: Google has ${seen} URLs, the live file has ${live}.`)
    return 1
  }
  console.log('\n  In sync.')
  return 0
}

const checkOnly = process.argv.includes('--check')

const [{ token, email }, live] = await Promise.all([getAccessToken(), liveUrlCount()])
console.log(`Service account: ${email}`)
console.log(`Property:        ${SITE}\n`)

if (!checkOnly) {
  const res = await fetch(feedUrl(), {
    method: 'PUT',
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) {
    const body = await res.text()
    if (res.status === 403) {
      console.error(
        `Resubmit forbidden (403). The service account needs at least Full permission\n` +
          `on ${SITE} in Search Console.\n${body.slice(0, 300)}`
      )
    } else {
      console.error(`Resubmit failed (${res.status}): ${body.slice(0, 300)}`)
    }
    process.exit(1)
  }
  console.log(`Resubmitted ${FEED}\n`)
}

process.exit(report(await fetchStatus(token), live))
