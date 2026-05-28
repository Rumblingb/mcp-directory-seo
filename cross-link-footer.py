#!/usr/bin/env python3
"""
Cross-link footer — Add SEO footer links between all rumblingb.github.io pages.
Scans all repo dirs under /mnt/d/Projects/pickaxes/ for index.html files,
then injects (or updates) a cross-link footer section with links to all
other pages. Only processes repos that exist as live GitHub Pages sites.
"""

import os
import re
import subprocess
from pathlib import Path

REPOS_DIR = Path("/mnt/d/Projects/pickaxes")
GITHUB_ORG = "https://github.com/Rumblingb"
PAGES_DOMAIN = "https://rumblingb.github.io"

# Repos that should have GitHub Pages (exclude non-repo dirs)
EXCLUDE_DIRS = {"venv", "__pycache__", ".git"}

# Repo metadata for display names
REPO_DISPLAY = {
    "agent-cost-tracker-mcp": "Agent Cost Tracker",
    "agent-cost-tracker-mcp-npm": "Agent Cost Tracker (npm)",
    "agent-memory-mcp": "Agent Memory",
    "agent-memory-mcp-npm": "Agent Memory (npm)",
    "agent-hire-mcp": "Agent Hire",
    "agent-passport-mcp": "Agent Passport",
    "agent-proof-mcp": "Agent Proof",
    "agent-team-mcp": "Agent Team",
    "agent-wallet-mcp": "Agent Wallet",
    "agent-audit-mcp": "Agent Audit",
    "agent-contract-mcp": "Agent Contract",
    "agent-legal-counsel-mcp": "Agent Legal Counsel",
    "agent-messaging-mcp": "Agent Messaging",
    "domain-intel-mcp": "Domain Intel",
    "domain-intel-mcp-npm": "Domain Intel (npm)",
    "email-verify-mcp": "Email Verify",
    "email-verify-mcp-npm": "Email Verify (npm)",
    "search-proxy-mcp": "Search Proxy",
    "search-proxy-mcp-npm": "Search Proxy (npm)",
    "ssl-check-mcp": "SSL Check",
    "dns-lookup-mcp": "DNS Lookup",
    "ip-geolocation-mcp": "IP Geolocation",
    "secret-scanner-mcp": "Secret Scanner",
    "seo-audit-mcp": "SEO Audit",
    "web-scraper-mcp": "Web Scraper",
    "hackernews-mcp": "HackerNews",
    "weather-mcp": "Weather",
    "wikipedia-mcp": "Wikipedia",
    "currency-exchange-mcp": "Currency Exchange",
    "crypto-market-mcp": "Crypto Market",
    "email-agent-mcp": "Email Agent",
    "email-finder-mcp": "Email Finder",
    "file-converter-mcp": "File Converter",
    "image-analyzer-mcp": "Image Analyzer",
    "screenshot-mcp": "Screenshot",
    "screenshot-api": "Screenshot API",
    "pdf-generator-mcp": "PDF Generator",
    "qr-code-mcp": "QR Code",
    "text-to-speech-mcp": "Text to Speech",
    "notification-mcp": "Notification",
    "content-moderation-mcp": "Content Moderation",
    "content-toolkit-mcp": "Content Toolkit",
    "database-mcp": "Database",
    "contract-analyzer-mcp": "Contract Analyzer",
    "patent-search-mcp": "Patent Search",
    "sec-financial-mcp": "SEC Financial",
    "court-records-mcp": "Court Records",
    "company-intel-mcp": "Company Intel",
    "domain-data-mcp": "Domain Data",
    "rental-agent-mcp": "Rental Agent",
    "agentpay-gateway-mcp": "AgentPay Gateway",
    "agentpay-sentinel-mcp": "AgentPay Sentinel",
    "agentpay-labs-hub": "AgentPay Labs Hub",
    "mcp-bridge-extension": "MCP Bridge",
    "mcp-config-generator": "MCP Config Generator",
    "mcp-directory-seo": "MCP Directory SEO",
    "mcp-health-monitor": "MCP Health Monitor",
    "agentpassport-api": "AgentPassport API",
    "hallucination-guard": "Hallucination Guard",
    "mcp-npm-wrapper-template": "MCP npm Wrapper Template",
}

FOOTER_HTML = """  <div class="crosslink-footer">
    <hr>
    <p><strong>Part of the <a href="{org}" target="_blank" rel="noopener">Rumblingb MCP Ecosystem</a></strong> &mdash; 67+ open-source MCP servers for AI agents</p>
    <p class="crosslink-links">{links}</p>
  </div>"""


def get_page_repos():
    """Get repos that likely have GitHub Pages (have index.html)."""
    pages_repos = []
    for d in sorted(REPOS_DIR.iterdir()):
        if not d.is_dir() or d.name in EXCLUDE_DIRS:
            continue
        index_file = d / "index.html"
        if index_file.exists() and d.name not in EXCLUDE_DIRS:
            pages_repos.append(d.name)
    return pages_repos


def get_live_pages(pages_repos):
    """Check which pages are actually live (HTTP 200)."""
    live = []
    for repo in pages_repos:
        url = f"{PAGES_DOMAIN}/{repo}/"
        try:
            code = subprocess.run(
                ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "5", url],
                capture_output=True, text=True, timeout=10
            ).stdout.strip()
            if code == "200":
                live.append(repo)
        except Exception:
            pass
    return live


def build_footer_links(live_repos, exclude=None):
    """Build HTML for footer links."""
    links = []
    for repo in live_repos:
        if repo == exclude:
            continue
        display = REPO_DISPLAY.get(repo, repo.replace("-", " ").title())
        links.append(f'<a href="{PAGES_DOMAIN}/{repo}/">{display}</a>')
    return " | ".join(links)


def update_index_html(repo_name, links_html):
    """Inject or update footer in index.html."""
    path = REPOS_DIR / repo_name / "index.html"
    content = path.read_text(encoding="utf-8")

    footer = FOOTER_HTML.format(org=GITHUB_ORG, links=links_html)

    # Check if crosslink footer already exists
    if 'class="crosslink-footer"' in content:
        # Replace existing crosslink footer
        new_content = re.sub(
            r'<div class="crosslink-footer">.*?</div>\s*</body>',
            footer + "\n</body>",
            content,
            flags=re.DOTALL
        )
    elif '</body>' in content:
        # Inject before </body>
        new_content = content.replace("</body>", f"{footer}\n</body>")
    else:
        print(f"  ⚠️  No </body> tag in {path}")
        return False

    if new_content != content:
        path.write_text(new_content, encoding="utf-8")
        return True
    return False


def main():
    print("🔗 Cross-link Footer Tool")
    print("=" * 50)

    pages_repos = get_page_repos()
    print(f"📄 Found {len(pages_repos)} repos with index.html")

    live_pages = get_live_pages(pages_repos)
    print(f"✅ {len(live_pages)} pages live on rumblingb.github.io")
    print(f"   Live: {', '.join(live_pages)}")

    updated = 0
    for repo in live_pages:
        links_html = build_footer_links(live_pages, exclude=repo)
        if update_index_html(repo, links_html):
            print(f"  ✅ Updated footer in {repo}")
            updated += 1

    # Also update repos with index.html that aren't live yet but have index.html
    for repo in pages_repos:
        if repo in live_pages:
            continue
        links_html = build_footer_links(live_pages + [repo], exclude=repo)
        if update_index_html(repo, links_html):
            print(f"  ✅ Updated footer in {repo} (not yet live)")
            updated += 1

    print(f"\n📊 Total: {updated} index.html files updated with cross-links")


if __name__ == "__main__":
    main()
