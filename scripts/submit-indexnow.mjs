// Ported from the Pawa repo (edventure/simple/scripts/submit-indexnow.mjs), 2026-11-29.
// Scope: home.kitamen.my only. The WordPress host (kitamen.my) uses the
// Microsoft IndexNow plugin, which pings on publish.
//
// Pings IndexNow with every URL in the live sitemap, then reads the result back.
//
//   node scripts/submit-indexnow.mjs          # submit
//   node scripts/submit-indexnow.mjs --check  # verify the key file only, no write
//
// Run it AFTER a deploy is verified live, same rule as submit-sitemap.mjs: the
// protocol requires the key file to be reachable at the domain root, and the
// URLs you are announcing have to exist before you announce them.
//
// WHAT THIS IS NOT: this does nothing for Google. Google has never joined
// IndexNow and ignores it entirely — `npm run seo:sitemap` remains the
// lever for Google, and nothing here replaces it.
//
// Why bother, then: IndexNow is Bing, Yandex, Seznam and Naver, and ChatGPT's
// web grounding runs on the Bing index. So this is a GEO lever rather than a
// traffic one — it shortens the delay before a new page (e.g. a wiki entity) can be
// cited in an AI answer. Cheap to
// run and sanctioned by the search engines, unlike Google's Indexing API, which
// accepts ordinary URLs with a 200 and keeps no record of them (see the header
// of submit-sitemap.mjs).
//
// The key is PUBLIC by design — the protocol authenticates by having you host it
// at the domain root, which proves you control the domain. It is not a secret
// and it is correct for it to be committed. It must stay byte-identical to
// public/<key>.txt, so both live in this file's KEY constant and that file only.
//
// Zero dependencies on purpose, matching submit-sitemap.mjs: an earlier helper
// imported from a claude-seo plugin path containing a version number, which
// breaks on the next plugin update.

const KEY = '29ac7ed312c4527f155aaafa73668d59'
const HOST = 'home.kitamen.my'
const KEY_URL = `https://${HOST}/${KEY}.txt`
const SITEMAP = `https://${HOST}/sitemap.xml`
const ENDPOINT = 'https://api.indexnow.org/indexnow'

const checkOnly = process.argv.includes('--check')

/** The key file must serve the key and nothing else — no trailing newline. */
async function verifyKeyFile() {
  const res = await fetch(KEY_URL)
  if (!res.ok) {
    throw new Error(
      `key file ${KEY_URL} returned ${res.status}. It must be live BEFORE submitting; ` +
        `deploy public/${KEY}.txt first (push main -> Vercel).`,
    )
  }
  const body = await res.text()
  // Check the CONTENT, never just the status: a host fallback page can return
  // 200 for a missing file (this trap faked passing checks twice on Pawa).
  if (body.trim() !== KEY) {
    throw new Error(
      `key file ${KEY_URL} served ${JSON.stringify(body.slice(0, 60))}, expected the key. ` +
        `A 200 of text/html here means the file is absent and a fallback page was served.`,
    )
  }
  console.log(`key file OK  ${KEY_URL}`)
}

async function liveSitemapUrls() {
  const res = await fetch(SITEMAP)
  if (!res.ok) throw new Error(`sitemap ${SITEMAP} returned ${res.status}`)
  const xml = await res.text()
  const urls = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].trim())
  if (!urls.length) throw new Error('sitemap parsed to zero URLs')
  return urls
}

await verifyKeyFile()

if (checkOnly) {
  const urls = await liveSitemapUrls()
  console.log(`--check: key file valid, live sitemap has ${urls.length} URLs. Nothing submitted.`)
  process.exit(0)
}

const urlList = await liveSitemapUrls()
console.log(`submitting ${urlList.length} URLs from the live sitemap...`)

const res = await fetch(ENDPOINT, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify({ host: HOST, key: KEY, keyLocation: KEY_URL, urlList }),
})

// 200 accepted · 202 accepted, key validation pending · 400 bad request
// 403 key not valid · 422 URL does not match host · 429 too many requests
const body = await res.text()
if (res.status === 200 || res.status === 202) {
  console.log(`OK ${res.status} — ${urlList.length} URLs accepted${res.status === 202 ? ' (key validation pending)' : ''}`)
} else {
  console.error(`FAILED ${res.status} ${body.slice(0, 200)}`)
  process.exit(1)
}
