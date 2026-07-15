#!/usr/bin/env python3
"""Re-verify dead links, then unlink them in classic post raw content. Verify after."""
import os, json, re, base64, urllib.request, urllib.error, urllib.parse, time

USER=os.environ["WP_API_USERNAME"]; PWD=os.environ["WP_API_PASSWORD"]
A=base64.b64encode(f"{USER}:{PWD}".encode()).decode()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
B="https://www.kitamen.my/wp-json/wp/v2"
H={"Authorization":f"Basic {A}","Content-Type":"application/json","Accept":"application/json","User-Agent":UA}

items={it["id"]:it for it in json.load(open("posts.json"))+json.load(open("pages.json"))}
res=json.load(open("link-results.json"))
candidates=[u for u,s in res.items() if s=="404" or s.startswith("ERR")]

# --- re-verify: confirm truly dead ---
def recheck(url):
    try:
        req=urllib.request.Request(url, method="GET", headers={"User-Agent":UA,"Accept":"*/*"})
        with urllib.request.urlopen(req,timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"ERR:{type(e).__name__}"

dead=[]
alive=[]
for u in candidates:
    s=recheck(u)
    # dead = 404/410, or DNS/connection failure (URLError). Alive = any real HTTP code incl 401/403.
    if s in (404,410) or (isinstance(s,str) and s.startswith("ERR")):
        dead.append(u)
    else:
        alive.append((u,s))
print(f"candidates={len(candidates)} -> dead(unlink)={len(dead)} | now-alive(keep)={len(alive)}")
for u,s in alive: print("  KEEP",s,u)

# --- map dead url -> posts that contain it ---
HREF=re.compile(r'href=["\']([^"\']+)["\']', re.I)
dead_set=set(dead)
post_urls={}
for pid,it in items.items():
    found=[u for u in dead_set if u in it["content"]["rendered"]]
    if found: post_urls[pid]=found

WA="https://wa.me/YOUR-WHATSAPP-NUMBER"

def unlink(raw, url, remove_all=False):
    pat=re.compile(r'<a\b[^>]*href=["\']'+re.escape(url)+r'["\'][^>]*>(.*?)</a>', re.I|re.S)
    if remove_all:
        return pat.sub("", raw)
    return pat.sub(lambda m: m.group(1), raw)

changed={}
for pid,urls in post_urls.items():
    # fetch raw
    req=urllib.request.Request(f"{B}/posts/{pid}?context=edit&_fields=content", headers=H)
    try:
        raw=json.load(urllib.request.urlopen(req,timeout=30))["content"]["raw"]
    except Exception as e:
        changed[pid]=f"FETCH_ERR:{e}"; continue
    new=raw
    for u in urls:
        new=unlink(new, u, remove_all=(u==WA))
    if new==raw:
        changed[pid]="NO_MATCH(href pattern differs)"; continue
    # write back raw
    body=json.dumps({"content":new}).encode()
    req=urllib.request.Request(f"{B}/posts/{pid}", data=body, method="POST", headers=H)
    try:
        urllib.request.urlopen(req,timeout=45).read()
    except Exception as e:
        changed[pid]=f"WRITE_ERR:{e}"; continue
    # verify dead urls gone from rendered
    time.sleep(0.3)
    req=urllib.request.Request(f"{B}/posts/{pid}?_fields=content", headers=H)
    rend=json.load(urllib.request.urlopen(req,timeout=30))["content"]["rendered"]
    still=[u for u in urls if f'href="{u}"' in rend or f"href='{u}'" in rend]
    changed[pid]="OK" if not still else f"STILL_PRESENT:{still}"

ok=sum(1 for v in changed.values() if v=="OK")
print(f"\nposts edited: {len(changed)} | OK={ok}")
for pid,v in changed.items():
    if v!="OK": print(f"  #{pid}: {v}")
json.dump({"dead":dead,"alive":[u for u,_ in alive],"changed":changed}, open("unlink-results.json","w"))
print(f"\nunlinked {sum(len(v) for v in post_urls.values())} dead links across {len(post_urls)} posts")
print("kept (false positives):", [u for u,_ in alive])
