# Interpres website

The bilingual (English and Bangla) website for **Interpres: Institute for AI, Language & International Law**, based on the founding plan in `../Interpres_Founding_Plan_Chat (1).md`.

It's a static site made of plain HTML, CSS and a little JavaScript, with no framework and no server.

**Live site:** https://interpres-institute.vercel.app (hosted free on Vercel, which serves the `docs/` folder; settings in `vercel.json`)

## Folders

| Path | What it is |
|---|---|
| `config.json` | The name, domain, email, newsletter service and social media links. Change them here and every page updates. |
| `src/pages/en/` | English pages. **Edit these.** |
| `src/pages/bn/` | Bangla pages, one for each English page. |
| `src/i18n.json` | Header, footer and menu words in both languages. |
| `src/layout.html` | The header, footer and newsletter band that every page shares. |
| `src/assets/` | Stylesheet, script, logo and photos. |
| `photo-credits.json` | Photographer and licence for each photo. The Photo credits page is built from it. |
| `build.py` | Puts everything together. |
| `docs/` | **The finished website**, which Vercel serves. Don't edit it by hand: it is rebuilt each time. |

## Build and preview

```bash
python3 build.py
```

```bash
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000. The Bangla site is at http://localhost:8000/bn/.

## What's on the site

- **Home:** the manifesto headline, three key numbers, the evidence (with sources), real-life example questions, the four programmes, the first study, the founders' story, latest news and upcoming events.
- **Main pages:** About, Research, Projects, News (with 3 articles), Events, Our team, Get involved and Contact.
- **Other pages:** Privacy, Photo credits and a not-found page.
- **On every page:** a newsletter signup, social media icons and an English/বাংলা switch.

## Adding a news article

1. Copy `src/pages/en/news/introducing-interpres.html` to a new file name, then change the text and the lines at the top.
2. Make the Bangla version in `src/pages/bn/news/`, with the same file name.
3. Add a card for it to `news.html` in both languages, and to the "Latest news" section of `index.html` if you want it there.
4. Run `python3 build.py`, then publish (see below).

## Before you put it online

1. **Name:** interpres.ai belongs to a company called Interpres AI, which also works with AI and legal interpretation. Check the name before you commit to it. To change the name, edit `ORG` in `config.json`.
2. **Email:** `EMAIL` in `config.json` is empty for now, so the site shows "coming soon" and hides the contact form, the newsletter form and the apply-by-email box. Once you have an Interpres email address, put it in `EMAIL`, rebuild and publish. Everything reappears automatically.
3. **Social media:** create the accounts, then paste their links into `SOCIAL` in `config.json`. Until a link is added, its icon shows faded and says "coming soon".
4. **Newsletter:** without a mailing-list service, the Subscribe button opens the visitor's email app with a subscribe request. For a real list, make a free account at a service such as Buttondown or Mailchimp, then put its form address in `NEWSLETTER_ACTION` in `config.json`.
5. **Check the content:** the bios, the Bangla text, the promises on Get involved, and the article dates (9 December 2026) should all be read by both founders.
6. **Photos:** all 7 come from Wikimedia Commons under free licences. Keep the Photo credits page: the licences require it. To use your own photos, replace the files in `src/assets/img/photos/` and update `photo-credits.json`.

## Publish a change

After editing anything in `src/` or `config.json`:

```bash
python3 build.py
```

```bash
git add -A
```

```bash
git commit -m "Describe your change"
```

```bash
git push
```

Vercel updates the live site about a minute after the push.

## Your own domain (later)

If you buy a domain, set `DOMAIN` in `config.json` to it and rebuild. Then add the domain in Vercel under the project's Settings → Domains, and follow Vercel's instructions for the DNS records.
