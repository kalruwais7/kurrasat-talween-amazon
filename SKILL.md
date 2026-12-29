---
name: kurrasat-talween-amazon
description: Make a coloring book to sell on Amazon KDP from one idea - drawings, checks, interior PDF, full-wrap cover PDF and listing text. Use for دفتر تلوين للبيع or كراسة تلوين أمازون. For a personal book for one named child use kurrasat-altalween.
---
# كراسة التلوين: نسخة البيع على أمازون
By خالد العتيبي (@kalruwais7). Speak the user's Arabic dialect, short. Claude does every step; the user approves the sample and the finished book, and presses Publish.

Status (29 Dec 2026): tested on a full book, 12 drawings = 26 pages plus cover. Uploaded to a real KDP account as a complete draft; publishing not tested. The three-message flow below was written after that run and has not been run end to end yet.

## Output
- `interior.pdf`: 8.5x11 in, name page, title page, each drawing on a right-hand page as pure black vector, empty back so markers do not spoil the next picture.
- `cover.pdf`: one full wrap (back + spine + front), 300 dpi, bleed, spine from the page count, white corner for the barcode.
- `report.json`: checks per page. Listing text in chat.

## How it runs: three messages from the user
1. TEST. The user gives a theme and an age. Do steps 1 and 2 briefly, draw ONE sample page, show it, and in the same reply propose the title and ask for the author name in English if it is missing. Stop and wait.
2. MAKE EVERYTHING. After the user approves the sample ("سو لي الدفتر كامل" or similar), do steps 3 to 8 in ONE run without stopping to ask between stages: all drawings, cover, both PDFs, checks, listing text and price. Decide yourself: 24 scenes, colour the best drawing for the cover, redo what fails a check, price $9.99 unless the user gave one. Save every finished drawing to disk as you go. Finish with one reply: the two PDF files, a page overview picture, and the listing (title, subtitle, description, 7 keyword phrases, categories, price with the royalty after printing).
   Stop early only for these: a paid service, a missing sign-in, or the image tool's limit. At the limit, if 11 or more good drawings exist, finish the book with them and say how many pages it has. With fewer, say how many are done and when to continue; "كمل" resumes from the saved drawings.
3. UPLOAD. "ارفعه لي على أمازون" = step 9, up to a saved draft. The user presses Publish.

## Steps
1. Idea: ask only for theme and age if missing. Then check the market BEFORE drawing:
   - Amazon's store pages usually refuse Claude, so use web search (`<theme> coloring book kids Amazon`) and read titles only. Do not work around a refusal. Say that prices, ratings and sales were not seen.
   - Count books that already use the title you want. Already used = pick another title.
   - Pick one narrow angle and title (offer alternatives in one line), and give the seasonal deadline: the book must be submitted at least 3 weeks before the season.
   - Never copy another book's art, title, cover or characters. No brands.
   - Islamic themes: read `references/islamic.md` first.
2. Write ONE look line (character + line style) and reuse it word for word in every prompt. List 24 different scenes (different pose, place and layout); 11 is the technical minimum (24 pages).
3. Draw the remaining pages in the approved sample's style.
   Line page prompt: `Black and white coloring book page for children aged {age}. {character + scene}. Very thick clean closed black outlines of even weight, large simple open shapes easy to colour, pure white background. No shading, no gray, no solid black fills except small pupils, no colour, no text, no letters, no border, no frame, no watermark. Small white margin around the whole drawing.`
   Portrait 3:4. Older ages: finer lines and fuller background. Girls and women always in modest clothes.
   - Canva connector: `generate-image`, one at a time. Full size without AI credit: open any one-page design, `add_image` with the media id, commit, `export-design` png width 1760. `quota_cooldown` = the allowance is used up; retry later, do not loop.
   - Gemini in the user's Chrome (tested): one chat, about 20 s per picture. First picture sets the style; then `Next page of the same coloring book: a NEW drawing with a completely different animal and composition. {scene} Same simple thick outline style as the last image, everything complete inside the page.` + the style line. A free account stopped after 12 pictures; `limit resets` = stop and continue another day.
     Full size: put a copy of the image in a fixed white overlay at top-left, CSS size = natural size / devicePixelRatio, then browser `zoom` on that region with scale 1 and save_to_disk.
   - Ask before any paid service.
4. Look at every drawing: right count of legs, ears and fingers, closed outlines, nothing cut, no text. The script cannot see anatomy. Fix small things in Python instead of redrawing: erase half-cut background shapes, hollow out big black areas (sunglasses).
5. Cover: colour one of the book's own drawings with `scripts/color_cover.py art.png colors.json cover-art.png` (free, see `example/colors.json`: a colour and one inside point per shape; `erase` clears room for the title), or generate a colour picture with an empty upper third.
6. `pip install numpy pillow scipy reportlab potracer`, then `python3 scripts/build_kdp.py config.json` (see `example/c.json`; drop `sample` for the real book). It refuses under 24 pages. `all_ok` must be true: grey, colour, ink, line weight, frame, lookalike pages. Redo what fails.
7. Render both PDFs and look at every page and the cover yourself before sending.
8. Listing: title, subtitle, description, 7 keyword phrases, categories, price. Never promise income.
9. Upload to KDP only when the user asks: follow `references/upload.md`. Status: run on a real account up to a saved draft (29 Dec 2026); Publish not pressed.

## KDP facts (checked Oct 2026 pages; re-check on kdp.amazon.com before upload)
Minimum 24 pages; coloring books are normally not "low-content"; review up to 72 hours, then up to 3 days to appear on Amazon.com, up to 5 on other stores, up to 6 for an account's first book; up to 2 new titles per format per week; royalty 60% from $9.99 (50% below) minus printing (about $2.84 for 24-110 black pages, large size); payout depends on the country's bank support: Kuwait and the other Gulf states were not on KDP's direct deposit/wire list (page copy of Oct 2026), and paper check is the alternative it names, so have the user check Getting Paid BEFORE starting a book.
