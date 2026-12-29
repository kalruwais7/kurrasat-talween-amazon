# Uploading the book to KDP (paperback)
Needs: the user's own Chrome with Claude in Chrome (or a browser tool they are signed in to). No browser tool = give the user the two PDFs and the listing text, and guide them field by field.

The user does by hand: create the account, sign in, tax and bank details, accept terms, press Publish. Never type passwords, tax or bank numbers. Claude works only inside the user's own account, with the user present.

Before starting: `all_ok` true, user approved every page and the cover, listing text approved, not more than 2 new titles this week, payout method available in the user's country (check KDP's current bank list with the user).

1. kdp.amazon.com, Bookshelf, Create, Paperback.
2. Details: language, title and subtitle exactly as printed on the cover, author exactly as on the cover, description, publishing rights (the user confirms they own them), audience and reading age, categories, 7 keyword boxes, not low-content.
3. Content: free KDP ISBN; print options: black ink on WHITE paper, 8.5 x 11 in, NO bleed, cover finish of the user's choice. Upload `interior.pdf`, then "upload a cover you already have" with `cover.pdf` (each must be under the browser tool's upload limit; both are normally 1 to 5 MB). Barcode: let Amazon add it.
4. AI question: answer Yes for images (and text if Claude wrote it), and name the tools used.
5. Launch Previewer. Read every warning, look at every page and the cover wrap. Fix and re-upload if anything is flagged.
6. Pricing: show the user the printing cost and royalty KDP displays, set the price they choose.
7. STOP. Save as draft and tell the user it is ready; they order a proof copy or press Publish themselves.
Read the labels on the screen, not this list, when the two differ.

## What the real screens did (tested 29 Dec 2026, one book, up to a saved draft; Publish NOT pressed)
- "Save and Continue" on Details fails until publishing rights is chosen. Only the user can state they own the rights: ask before ticking.
- Trim size opens on 6 x 9 in: change it to 8.5 x 11 BEFORE uploading. White paper, no bleed and matte were already selected.
- Files upload before the ISBN, but KDP processes them only after "Assign ISBN" (free; usable on KDP only).
- AI question: for text and for images choose how much, then type the tool names. Translations: None.
- Launch Previewer took about a minute. "Approve" there only accepts the preview; it does not publish.
- 26 pages: printing $2.84, price $9.99 gives 60% = $3.15 a copy on Amazon.com. Other markets are converted automatically and some fall under the 60% line (UK 7.82 is 50%).
- "Publish" is refused while the account information is incomplete (tax, bank, two-step verification). The user completes it.
