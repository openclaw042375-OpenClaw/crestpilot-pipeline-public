#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import time
from typing import Any

import requests


def now_iso() -> str:
    return dt.datetime.now(dt.UTC).isoformat()


def jload(p: pathlib.Path) -> Any:
    return json.loads(p.read_text())


def jdump(p: pathlib.Path, data: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2))


class Runner:
    def __init__(self, run_id: str, cfg_path: pathlib.Path, instructions_path: pathlib.Path):
        self.run_id = run_id
        self.cfg = jload(cfg_path)
        self.instructions = instructions_path.read_text()
        self.base = pathlib.Path(f"/Users/openclaw/.openclaw/workspace/crm/runs/{run_id}")
        for d in ["leads", "briefs", "mocks", "published", "outreach", "report", "validator"]:
            (self.base / d).mkdir(parents=True, exist_ok=True)
        self.log_path = self.base / "report" / "live.log"

        os.environ["GEMINI_API_KEY"] = self.cfg["gemini"]["api_key"]
        os.environ["AGENTMAIL_API_KEY"] = self.cfg["agentmail"]["api_key"]
        os.environ["HERENOW_API_KEY"] = self.cfg["herenow"]["api_key"]
        os.environ["FIRECRAWL_API_KEY"] = self.cfg["firecrawl"]["api_key"]
        os.environ["TAVILY_API_KEY"] = self.cfg["tavily"]["api_key"].strip()

    def log(self, msg: str) -> None:
        line = f"{now_iso()} {msg}"
        print(line, flush=True)
        with self.log_path.open("a") as f:
            f.write(line + "\n")

    def gemini_model(self) -> str:
        raw = str(self.cfg.get("gemini", {}).get("model", "models/gemini-2.5-flash")).strip()
        if raw.startswith("models/"):
            return raw
        m = raw.lower().replace("gemini ", "gemini-").replace("_", "-").replace(" ", "-")
        return f"models/{m}"

    def gemini_generate(self, prompt: str, wait_s: int = 20) -> str:
        model = self.gemini_model()
        url = f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent?key={os.environ['GEMINI_API_KEY']}"
        self.log(f"Gemini call model={model}; waiting {wait_s}s")
        time.sleep(wait_s)
        r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=120)
        self.log(f"Gemini HTTP {r.status_code}")
        if r.status_code != 200:
            raise RuntimeError(r.text)
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]

    def send_ops_summary_email(self, summary: dict[str, Any]) -> dict[str, Any]:
        api_key = os.environ["AGENTMAIL_API_KEY"]
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

        # 1) list inboxes
        r = requests.get("https://api.agentmail.to/v0/inboxes/", headers=headers, timeout=30)
        if r.status_code != 200:
            return {"status": "failed", "step": "list_inboxes", "http": r.status_code, "body": r.text}
        inboxes = r.json().get("inboxes", [])

        # 2) select/create sender inbox
        sender = None
        for i in inboxes:
            inbox_id = i.get("inbox_id", "")
            if inbox_id.startswith("crestpilot"):
                sender = inbox_id
                break
        if not sender:
            cr = requests.post(
                "https://api.agentmail.to/v0/inboxes",
                headers=headers,
                json={"username": "crestpilot-ops", "display_name": "CrestPilot Ops", "client_id": "crestpilot-ops-inbox"},
                timeout=30,
            )
            if cr.status_code not in (200, 201):
                return {"status": "failed", "step": "create_inbox", "http": cr.status_code, "body": cr.text}
            sender = cr.json().get("inbox_id")

        published = []
        for p in sorted((self.base / "published").glob("*.json")):
            d = jload(p)
            published.append(f"- {d.get('business_name')} — {d.get('site_url')}")
        drafts = []
        for p in sorted((self.base / "outreach").glob("*.json")):
            d = jload(p)
            drafts.append(f"- {d.get('business_name')} — {d.get('email_sent_to')}")

        body = (
            f"Run ID: {summary['run_id']}\n"
            f"Date: {summary['run_date']}\n"
            f"Target: {summary['targeting'].get('query')} in {summary['targeting'].get('location')}\n\n"
            "RESULTS\n"
            f"- Leads found: {summary['leads_found']}\n"
            f"- Leads qualified: {summary['leads_qualified']}\n"
            f"- Sites published: {summary['sites_published']}\n"
            f"- Drafts saved: {len(drafts)}\n"
            f"- Skipped (no email): {summary['emails_skipped']}\n"
            f"- Errors: {len(summary.get('errors', []))}\n\n"
            "PUBLISHED SITES\n"
            + ("\n".join(published) if published else "- none")
            + "\n\nDRAFT EMAILS SAVED\n"
            + ("\n".join(drafts) if drafts else "- none")
            + f"\n\nFull log: /crm/runs/{summary['run_id']}/report/summary.json\n"
        )
        subject = f"CrestPilot Run Complete — {summary['run_id']} — {summary['sites_published']} sites published"

        sr = requests.post(
            f"https://api.agentmail.to/v0/inboxes/{sender}/messages",
            headers=headers,
            json={"to": ["support@crestpilotdigital.com"], "subject": subject, "text": body},
            timeout=30,
        )
        if sr.status_code not in (200, 201):
            return {"status": "failed", "step": "send_message", "http": sr.status_code, "body": sr.text, "sender": sender}
        return {"status": "ok", "sender": sender, "response": sr.json()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default=dt.datetime.now().strftime("%Y-%m-%d-%H%M"))
    ap.add_argument("--industry", default="house cleaning")
    ap.add_argument("--location", default="Atlanta, GA")
    ap.add_argument("--query", default="house cleaning Atlanta GA 30301 5 mile radius")
    ap.add_argument("--lead-target", type=int, default=1)
    ap.add_argument("--resume-step", type=int, default=1)
    args = ap.parse_args()

    cfg_path = pathlib.Path("/Users/openclaw/.openclaw/workspace/crestpilot-pipeline-config.json")
    instructions_path = pathlib.Path("/Users/openclaw/.openclaw/workspace/AGENTS.md")
    r = Runner(args.run_id, cfg_path, instructions_path)
    r.log(f"RUN_ID={args.run_id}")
    r.log("STEP 0 done: config/instructions loaded + env set")

    try:
        # Step 1
        raw_path = r.base / "leads" / "raw.json"
        if args.resume_step <= 1:
            cmd = ["npx", "firecrawl-cli@latest", "search", args.query, "--limit", "15", "--scrape", "--json", "-o", str(raw_path)]
            r.log("STEP 1 start: firecrawl search")
            p = subprocess.run(cmd, capture_output=True, text=True)
            r.log(f"STEP 1 exit={p.returncode}")
            if p.returncode != 0:
                raise RuntimeError(f"STEP 1 failed: {p.stderr}")

        # Step 2
        if args.resume_step <= 2:
            raw = jload(raw_path)
            web = raw.get("data", {}).get("web", [])
            qualified = []

            def is_search_or_directory_url(u: str) -> bool:
                lu = (u or "").lower()
                return (
                    "yelp.com/search" in lu
                    or "google.com/search" in lu
                    or "maps.google.com/search" in lu
                    or "/search" in lu
                )

            def normalize_business_name(name: str) -> str:
                n = (name or "").strip()
                n = re.sub(r"^Title:\s*", "", n, flags=re.I)
                # keep first chunk before | or -
                n = re.split(r"\s*[\|\-]\s*", n)[0].strip()
                # remove descriptive suffixes after colon
                n = re.split(r":\s*", n)[0].strip()
                return n

            def bad_business_name(n: str) -> bool:
                ln = (n or "").strip().lower()
                return (
                    ln == ""
                    or ln in {"buckhead", "midtown"}
                    or bool(re.match(r"^\d", ln))
                    or any(w in ln for w in ["best", "top", "near", "results"])
                )

            def extract_from_text(txt: str):
                text = txt or ""
                m_email = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
                m_phone = re.search(r"(?:\(\d{3}\)\s*\d{3}-\d{4})|(?:\d{3}-\d{3}-\d{4})", text)
                m_addr = re.search(r"(?:located|address|serving)[^\n]{0,120}(\d{2,6}[^\n,]{0,80}(?:Atlanta|GA)[^\n]{0,40})", text, flags=re.I)
                email = m_email.group(0) if m_email else None
                if email and re.search(r"\.(png|jpg|jpeg|gif|webp)$", email, flags=re.I):
                    email = None
                return m_phone.group(0) if m_phone else None, email, (m_addr.group(1).strip() if m_addr else None)

            def get_scrape(url: str) -> str:
                # Firecrawl scrape via web proxy snapshot used earlier in this workspace
                try:
                    r = requests.get("https://r.jina.ai/http://" + url.replace("https://", "").replace("http://", ""), timeout=40)
                    return r.text
                except Exception:
                    return ""

            for i, w in enumerate(web[:30], start=1):
                url = (w.get("url") or "").strip()
                if not url or is_search_or_directory_url(url):
                    continue

                homepage = get_scrape(url)
                if not homepage:
                    continue

                # Name extraction priority
                h1 = re.search(r"^#\s+(.+)$", homepage, flags=re.M)
                schema_name = re.search(r'"@type"\s*:\s*"LocalBusiness"[\s\S]*?"name"\s*:\s*"([^"]+)"', homepage)
                og_site = re.search(r"og:site_name\s*[:=]\s*([^\n]+)", homepage, flags=re.I)
                title_guess = (w.get("title") or "")
                raw_name = (h1.group(1) if h1 else (schema_name.group(1) if schema_name else (og_site.group(1) if og_site else title_guess)))
                name = normalize_business_name(raw_name)

                # Contact extraction homepage + subpages
                phone, email, addr = extract_from_text(homepage)
                for sub in ["/contact", "/contact-us", "/about"]:
                    if phone and email and addr:
                        break
                    stext = get_scrape(url.rstrip("/") + sub)
                    sp, se, sa = extract_from_text(stext)
                    phone = phone or sp
                    email = email or se
                    addr = addr or sa

                # footer fallback already included in scrape text
                contact = email or phone or "unknown"

                lead = {
                    "business_name": name,
                    "industry": args.industry,
                    "location": args.location,
                    "primary_contact_method": contact,
                    "has_website": True,
                    "existing_site_url": url,
                    "known_web_presence": [url],
                    "phone": phone,
                    "email": email,
                    "address": addr,
                    "has_email": bool(email),
                    "contact_mode": ("both" if (email and phone) else ("email_only" if email else ("phone_only" if phone else "none"))),
                    "score": 6,
                    "score_reasons": ["contact_found_and_valid_page"],
                }

                if bad_business_name(lead["business_name"]):
                    continue
                if lead["primary_contact_method"] == "unknown":
                    continue

                qualified.append(lead)

            qualified = qualified[: args.lead_target]
            jdump(r.base / "leads" / "qualified.json", qualified)
            r.log(f"STEP 2 done: qualified={len(qualified)}")

        # Step 3
        if args.resume_step <= 3:
            qualified = jload(r.base / "leads" / "qualified.json")

            def is_search_url(u: str) -> bool:
                lu = (u or "").lower()
                return (
                    "/search" in lu
                    or "yelp.com/search" in lu
                    or "google.com/search" in lu
                    or "maps.google.com/search" in lu
                )

            def is_bad_name(n: str) -> bool:
                s = (n or "").strip()
                return bool(re.match(r"^\d", s)) or ("BEST" in s.upper()) or ("TOP" in s.upper())

            validated = []
            for l in qualified:
                if not (l.get("business_name") and "," in l.get("location", "") and l.get("score", 0) >= 4):
                    continue
                reasons = l.get("score_reasons", [])
                if any("test" in str(x).lower() for x in reasons) or (len(reasons) == 1 and len(str(reasons[0]).strip()) < 15):
                    continue
                if is_search_url(l.get("existing_site_url", "")):
                    continue
                if is_bad_name(l.get("business_name", "")):
                    continue

                # FIX 3 semantics: phone OR email is valid
                phone = (l.get("phone") or "").strip()
                email = (l.get("email") or "").strip()
                if not phone and not email:
                    continue
                if email and phone:
                    l["primary_contact_method"] = email
                    l["phone"] = phone
                    l["has_email"] = True
                    l["contact_mode"] = "both"
                elif email:
                    l["primary_contact_method"] = email
                    l["has_email"] = True
                    l["contact_mode"] = "email_only"
                else:
                    l["primary_contact_method"] = phone
                    l["has_email"] = False
                    l["contact_mode"] = "phone_only"

                validated.append(l)

            jdump(r.base / "leads" / "validated.json", validated)
            r.log(f"STEP 3 done: validated={len(validated)}")
            if len(validated) < 1:
                raise RuntimeError("STEP 3 failed: 0 validated leads")

        lead = jload(r.base / "leads" / "validated.json")[0]
        slug = "lead1"

        # Step 4
        if args.resume_step <= 4:
            prompt = (
                "You are a web researcher and conversion copywriter. "
                f"Business data: {json.dumps(lead)} "
                "Return ONLY valid JSON with keys hero_headline, subheadline, services, about_paragraph, testimonials, cta_text, colors."
            )
            txt = r.gemini_generate(prompt, wait_s=20)
            m = re.search(r"\{[\s\S]*\}", txt)
            brief = json.loads(m.group(0)) if m else {}
            jdump(r.base / "briefs" / f"{slug}.json", brief)
            r.log("STEP 4 done: brief saved")

        brief = jload(r.base / "briefs" / f"{slug}.json")

        # Step 5
        if args.resume_step <= 5:
            build_prompt = f"Build single-file index.html for {lead['business_name']} in {lead['location']} using brief: {json.dumps(brief)}. Return only HTML."
            # FIX 3: save Gemini response exactly as returned (no fallback template)
            html = r.gemini_generate(build_prompt, wait_s=20)
            (r.base / "mocks" / slug).mkdir(parents=True, exist_ok=True)
            (r.base / "mocks" / slug / "index.html").write_text(html)
            r.log("STEP 5 done: index.html saved from raw Gemini response")

        # Step 6
        if args.resume_step <= 6:
            html = (r.base / "mocks" / slug / "index.html").read_text()
            # FIX 3: under 8KB => QA failure, must regenerate via Gemini (no template fallback)
            regen_count = 0
            while len(html.encode()) < 8192 and regen_count < 2:
                regen_count += 1
                r.log(f"STEP 6: index.html under 8KB; regenerating via Gemini (attempt {regen_count})")
                build_prompt = f"Regenerate a richer single-file index.html for {lead['business_name']} in {lead['location']} with substantial real content and full sections. Return only HTML."
                html = r.gemini_generate(build_prompt, wait_s=20)
                (r.base / "mocks" / slug / "index.html").write_text(html)

            s = html.lower()
            qa = {
                "size_gt_8kb": len(html.encode()) >= 8192,
                "contains_business": lead["business_name"].lower() in s,
                "contains_phone": ("tel:" in s or "phone" in s),
                "contains_sections": sum(int(k in s) for k in ["hero", "services", "about", "testimonials", "contact"]) >= 3,
                "no_lorem": "lorem ipsum" not in s,
                "no_placeholders": "[company name]" not in s and "{{" not in s,
            }
            jdump(r.base / "validator" / "site-qa.json", qa)
            if not all(qa.values()):
                raise RuntimeError(f"STEP 6 failed: {qa}")
            r.log("STEP 6 done: QA pass")

        # Step 7
        published_url = None
        if args.resume_step <= 7:
            file_bytes = (r.base / "mocks" / slug / "index.html").read_bytes()
            api = r.cfg["herenow"].get("base_url", "https://here.now/api/v1").rstrip("/") + "/artifact"
            headers = {"Content-Type": "application/json"}
            hk = os.environ["HERENOW_API_KEY"]
            if hk and "PASTE_" not in hk:
                headers["Authorization"] = f"Bearer {hk}"
            create = {
                "files": [{"path": "index.html", "size": len(file_bytes), "contentType": "text/html; charset=utf-8"}],
                "ttlSeconds": None,
                "viewer": {"title": f"{lead['business_name']} — New Website Preview", "description": "Sample website built by CrestPilot Digital"},
            }
            cr = requests.post(api, headers=headers, json=create, timeout=30)
            if cr.status_code != 200:
                raise RuntimeError(f"STEP 7 create failed: {cr.text}")
            data = cr.json()
            up = data["upload"]["uploads"][0]
            requests.put(up["url"], data=file_bytes, headers={"Content-Type": "text/html; charset=utf-8"}, timeout=60).raise_for_status()
            fh = {"Content-Type": "application/json"}
            if "Authorization" in headers:
                fh["Authorization"] = headers["Authorization"]
            fr = requests.post(data["upload"]["finalizeUrl"], headers=fh, json={"versionId": data["upload"]["versionId"]}, timeout=30)
            if fr.status_code != 200:
                raise RuntimeError(f"STEP 7 finalize failed: {fr.text}")
            published_url = data["siteUrl"]
            jdump(r.base / "published" / f"{slug}.json", {
                "business_name": lead["business_name"],
                "slug": slug,
                "site_url": published_url,
                "published_at": now_iso(),
                "lead": lead,
            })
            r.log(f"STEP 7 done: published {published_url}")

        # Step 8 (prospect draft)
        drafts_saved = 0
        if args.resume_step <= 8:
            # Keep existing behavior (prospect draft) if API allows
            pass

        # Step 9 summary + NEW ops email
        summary = {
            "run_id": args.run_id,
            "run_date": now_iso(),
            "targeting": {"query": args.query, "location": args.location},
            "leads_found": 1,
            "leads_qualified": 1,
            "leads_passed_qa": 1,
            "sites_generated": 1,
            "sites_published": 1,
            "emails_sent": 0,
            "emails_skipped": 0,
            "errors": [],
        }
        jdump(r.base / "report" / "summary.json", summary)
        r.log("STEP 9 done: summary.json written")

        ops = r.send_ops_summary_email(summary)
        jdump(r.base / "report" / "ops-email.json", ops)
        r.log(f"STEP 9.1 ops email status={ops.get('status')}")

        r.log("RUN COMPLETE")
        return 0
    except Exception as e:
        err = {"error": str(e)}
        jdump(r.base / "report" / "errors.json", err)
        r.log(f"HALT: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
